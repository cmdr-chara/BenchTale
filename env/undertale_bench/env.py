"""Gymnasium environment wrapping the patched Undertale process.

Observation: {"screen": HxWx3 uint8, "state": dict from the in-game bridge}
Action:      {"keys": {name: bool}, "hold_frames": int}

Modes:
  real-time — game runs freely; step() waits `hold_frames` game frames.
  lite      — process suspended between steps so a slow agent can think.
"""
from __future__ import annotations

import os
import time

import numpy as np

try:
    import gymnasium as gym
    from gymnasium import spaces
except ImportError:  # allow use without gymnasium installed
    class _Fallback:
        class Env: ...
        spaces = None
    gym = _Fallback()
    spaces = None

from .ipc import BridgeIPC
from .keys import KEY_NAMES, NO_KEYS
from . import suspend as _suspend
from . import window as _window


class UndertaleEnv(gym.Env):
    metadata = {"name": "undertale-bench", "fps": 30}

    def __init__(self, mode: str = "lite", obs_screen: bool = True, fullscreen: bool = True,
                 step_frames: int = 1, battle_step_frames: int | None = None):
        assert mode in ("lite", "real-time")
        self.mode = mode
        self.obs_screen = obs_screen
        self.fullscreen = fullscreen
        # Minimum game frames per step. In lite mode game time only passes
        # while input is applied, so frame-driven events (typewriter text,
        # bullet phases, cutscene timers) otherwise cost steps proportional
        # to their real-time length — a tax no human player pays. Input timing
        # is unchanged: keys are still held for exactly `hold_frames`; any
        # remaining frames are passive game time after release.
        self.step_frames = int(step_frames)
        # Battles need reflex-granularity steps: dodging with a 30-frame
        # quantum is impossible. When set, the quantum drops to this value
        # whenever the current state is in_battle (hybrid floor).
        self.battle_step_frames = None if battle_step_frames is None else int(battle_step_frames)
        self.ipc = BridgeIPC()
        self._hwnd = None
        self._pid = None
        self._paused = False

        if spaces is not None:
            self.action_space = spaces.Dict({
                "keys": spaces.Dict({k: spaces.Discrete(2) for k in KEY_NAMES}),
                "hold_frames": spaces.Discrete(600),
            })
            self.observation_space = spaces.Dict({
                "screen": spaces.Box(0, 255, (480, 640, 3), np.uint8),
                "state": spaces.Dict({}),
            })

    # ------------------------------------------------------------- plumbing
    def _attach(self) -> None:
        found = _window.find_window()
        if found is None:
            raise RuntimeError("UNDERTALE window not found — start the patched game first")
        self._hwnd, self._rect = found
        self._pid = _window.window_pid(self._hwnd)

    def pause(self) -> None:
        if self.mode == "lite" and self._pid and not self._paused:
            _suspend.suspend(self._pid)
            self._paused = True

    def resume(self) -> None:
        if self._pid and self._paused:
            _suspend.resume(self._pid)
            self._paused = False

    # --------------------------------------------------------------- gym API
    def _is_fullscreen(self) -> bool:
        import ctypes
        sw = ctypes.windll.user32.GetSystemMetrics(0)
        sh = ctypes.windll.user32.GetSystemMetrics(1)
        return self._rect["width"] >= sw * 0.95 and self._rect["height"] >= sh * 0.9

    def ensure_fullscreen(self) -> None:
        """Undertale toggles fullscreen with F4; press it if the window is not covering the screen.
        Uses a real OS key event: the bridge's injected keys never reach the
        input channel the F4 handler reads."""
        if not self.fullscreen or not self._hwnd:
            return
        self._attach()
        if self._is_fullscreen():
            return
        from .ipc import _focus_game, _os_key
        self.resume()
        _focus_game()
        _os_key("f4", True)
        time.sleep(0.1)
        _os_key("f4", False)
        time.sleep(1.0)
        self._attach()
        if not self._is_fullscreen():  # one retry — focus stealing can miss
            _focus_game()
            _os_key("f4", True)
            time.sleep(0.1)
            _os_key("f4", False)
            time.sleep(1.0)
            self._attach()

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self._attach()
        self.ipc.clear()
        # force-resume regardless of our own _paused flag: a previous driver
        # process may have died while holding the game suspended, and in that
        # case _paused here is False but the OS-level suspend is still active.
        if self._pid:
            _suspend.resume(self._pid)
            self._paused = False
        self.resume()
        self.ensure_fullscreen()
        state = self.ipc.wait_state()
        # Wall-clock compression: everything in the game is frame-driven
        # (input holds, typewriter, bullet patterns), so raising room_speed
        # shrinks real time per step without changing game-frame economics.
        speed = int(os.environ.get("UBENCH_GAME_SPEED", "0") or 0)
        if speed and speed != 30:
            self.ipc.send_cmd(f"speed {speed}")
            state = self.ipc.wait_state()
        self.pause()
        return self._obs(state), {"state": state}

    def step(self, action):
        keys = dict(NO_KEYS)
        keys.update({k: bool(v) for k, v in action.get("keys", {}).items() if k in keys})
        hold = int(action.get("hold_frames", 1))

        self.resume()  # resume first: a suspended game may hold bench_cmd.txt open
        time.sleep(0.02)
        seq = self.ipc.send_keys(keys)
        frame0 = self.ipc.wait_ack(seq)
        self.ipc.wait_frames(hold)
        # Release all keys before pausing and let the game run 3 frames on the
        # release, so the up-state baseline is processed and the next step's
        # presses are fresh keyboard_check_pressed edges.
        rel = self.ipc.send_keys(dict(NO_KEYS))
        self.ipc.wait_ack(rel)
        state = self.ipc.wait_frames(3)
        # top up passive game time to the step quantum (input already released)
        quantum = self.step_frames
        if self.battle_step_frames is not None and state.get("in_battle") in (1, True, "1"):
            # Reflex granularity only when something needs dodging: bullet-hell
            # phase (myfight=1) or live projectiles on screen. Menu/ACT/dialogue
            # phases of battle get the cheap overworld quantum — a 30-frame step
            # there is just as safe and 5x faster.
            mf = state.get("myfight")
            blt = state.get("blt")
            dodging = mf in (1, "1") or (blt not in (None, "", "[]", []))
            if dodging or mf is None:
                quantum = self.battle_step_frames
        elapsed = state["frame"] - frame0
        if elapsed < quantum:
            state = self.ipc.wait_frames(quantum - elapsed)
        self.pause()

        obs = self._obs(state)
        reward = 0.0          # scoring is milestone-based, see eval/milestones.py
        terminated = False    # decided by the evaluator, not the env
        return obs, reward, terminated, False, {"state": state}

    def press(self, key: str, frames: int = 3) -> dict:
        """Convenience: tap a single key, release, wait `frames` game frames."""
        obs, *_ = self.step({"keys": {key: True}, "hold_frames": 2})
        obs, *_ = self.step({"keys": NO_KEYS, "hold_frames": frames})
        return obs

    # ----------------------------------------------------------------- misc
    def _obs(self, state: dict):
        screen = None
        if self.obs_screen and self._hwnd:
            was_paused = self._paused
            self.resume()
            time.sleep(0.05)  # let the renderer present one frame
            screen = _window.grab(self._rect)
            if was_paused:
                self.pause()
        return {"screen": screen, "state": state}

    def close(self):
        self.resume()
        self.ipc.send_keys(dict(NO_KEYS))
