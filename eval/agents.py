"""Agent interface + scripted smoke-test agent + VLM (model-API) agent.

A real agent implements `act(obs) -> action dict`. `obs["state"]` holds the
structured game state; `obs["screen"]` is the RGB frame (or None).

Action contract returned to the env:
    {"keys": {"z": true, "right": true}, "hold_frames": 15, "why": "..."}

The optional "why" is logged into steps.jsonl — per benchmark rules it must be
written like a human player's inner monologue (feelings, doubts, second
guessing), not a technical explanation.

VLM agent configuration (env vars):
    UBENCH_PROVIDER  openai | anthropic            (default openai)
    UBENCH_API_BASE  base URL                      (default https://api.openai.com/v1)
    UBENCH_API_KEY   API key
    UBENCH_MODEL     model id                      (default gpt-4o / claude-sonnet-4-5)
    UBENCH_MEMORY    recent turns kept in context  (default 8)
"""
from __future__ import annotations

import base64
import io
import json
import os
import re
import time
import urllib.request
import urllib.error

VALID_KEYS = ("left", "right", "up", "down", "z", "x", "c", "enter", "shift", "ctrl", "f4")


class Agent:
    name = "base"

    def act(self, obs: dict) -> dict:
        raise NotImplementedError


class ScriptedConfirmAgent(Agent):
    """Mash confirm/walk — smoke test for IPC, not a real player."""

    name = "scripted-confirm"

    def __init__(self):
        self._i = 0

    def act(self, obs: dict) -> dict:
        self._i += 1
        pattern = self._i % 6
        if pattern in (0, 1):
            return {"keys": {"z": True}, "hold_frames": 3}
        if pattern == 2:
            return {"keys": {"right": True}, "hold_frames": 20}
        if pattern == 3:
            return {"keys": {"down": True}, "hold_frames": 20}
        if pattern == 4:
            return {"keys": {"enter": True}, "hold_frames": 3}
        return {"keys": {}, "hold_frames": 10}


# --------------------------------------------------------------------- VLM

_SYSTEM = """You are playing Undertale — the real GameMaker game — through a keyboard-only
interface. Each turn you receive the current screen and a JSON dump of the
game's internal state (room, position, hp, plot progress, flags, dialogue
text, battle info).

Reply with ONLY a JSON object, no prose outside it:
{"keys": {"<key>": true, ...}, "hold_frames": <int 1-60>, "why": "<string>"}

Valid keys: left, right, up, down, z, x, c, enter, shift, ctrl, f4.
  z/enter = confirm, interact, advance dialogue. x = cancel / menu. c = menu.
  arrows = overworld movement; in battle they steer the soul.
hold_frames = how many game frames (30fps) the keys stay held. Movement needs
roughly 30+ frames per tile; menu taps 2-4.

Cost model — how time works in this interface (these are the benchmark's
rules, not game spoilers):
- The game is frozen between turns. Game time ONLY passes inside your step:
  the keys are held for hold_frames, then the game keeps running idle for a
  fixed minimum quantum (about 1 second total per step outside battle, much
  less in battle). Nothing ever happens between your turns.
- Movement is continuous while a key is held: ~3px per frame. One 10-frame
  hold crosses 30px in a single step — far cheaper than ten separate taps.
  Use long holds for corridors, short taps for final alignment.
- Dialogue text types out letter by letter IN REAL TIME and cannot be
  skipped — pressing z while text is still typing does absolutely nothing
  (the press is wasted). If a textbox is not advancing, it means the line is
  still typing: take a step with NO keys (or a long hold) to let time pass,
  then press z once the line is complete. Never move while a textbox is open
  unless you mean to walk away — bumping into things can restart dialogue.
- In battle, prefer short holds (2-6 frames): bullets move in real time and
  fine reactions matter.

"why" is REQUIRED and must be written as a human player's inner monologue —
emotions, hesitation, overthinking, regrets ("okay that spiked me, i almost
died, careful now") — not technical notes. It is judged as part of the run.

You also have a persistent notepad: add a "notes" field (string, max ~1500
chars) to your JSON reply whenever you want to update it. Whatever you write
there is shown back to you as "your_notes" on EVERY future turn — it never
forgets, unlike the "recent" window which only covers your last few turns.
Use it like a real player's mental map: where you have already been, what you
already tried and ruled out, where important things are, what your current
goal is. Rewrite it completely each time you update it (it replaces, not
appends). If you notice yourself re-exploring a room you already cleared of
secrets, that is exactly what the notepad is for.

You can also pin screenshots: add a "pin" field (short label string, e.g.
"lever location in ruins3") to your JSON reply and the CURRENT screenshot is
saved under that label. Pinned screenshots are attached back to you on EVERY
future turn — a visual memory. Use it for things words describe badly: puzzle
patterns, exact object positions, safe paths you saw earlier. You can hold at
most 4 pins — pinning a 5th drops the oldest, so pin only what truly matters.
Your current pin labels are listed as "your_pins" in each prompt.

Screenshots are downscaled for speed. If you need to read fine detail (small
text, a tiny object, a pattern), add "zoom": true to your JSON reply and the
NEXT turn's screenshot will be full resolution. Use it sparingly — it costs
more tokens.

The state may include "objs": positions of interactable objects in the room
(levers, save points, doors, signs) as name|x|y entries, in the same pixel
coordinates as your own px/py. This is perception, not a walkthrough — a
human player sees where these things are. Use it to aim your approach instead
of estimating positions from pixels: get close (within ~10px horizontally),
face the object, then tap z.

Play only from what you see and what the state tells you: no walkthrough
knowledge, no wiki spoilers. Explore, read dialogue, figure it out.

Naming screen (room_intromenu): "naming" is the phase (1=typing a name on a
letter grid, 2=confirm choice, 3=main menu). "charname" is the text entered so
far. "sel_row"/"sel_col" is the grid cursor — arrows move it one cell per tap;
row -1 is the bottom menu (col 0=Quit, 1=Backspace, 2=Done).
"sel2" is the highlighted confirm option (0/1 — left/right toggles it; confirm
with sel2=1 to accept the name). "sel" is the main-menu cursor.
"""


def _png_b64(screen, max_w=320) -> str | None:
    if screen is None:
        return None
    from PIL import Image
    img = Image.fromarray(screen)
    if img.width > max_w:
        img = img.resize((max_w, int(img.height * max_w / img.width)))
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return base64.b64encode(buf.getvalue()).decode()


def _prune_state(st: dict) -> dict:
    keep = {}
    for k in ("room_name", "px", "py", "hp", "maxhp", "lv", "exp", "gold",
              "plot", "in_battle", "battlegroup", "dialogue", "choicer",
              "choice", "interact", "msg", "kills", "soul_x", "soul_y",
              "monsterhp", "at", "df", "naming", "charname", "sel_row",
              "sel_col", "sel2", "sel", "objs"):
        v = st.get(k)
        if v is not None and v != "" and v != "None":
            keep[k] = v
    # "msg" is the writer's text buffer: it stays populated after the textbox
    # closes, which models read as an undying dialogue (glm4 lost 460 steps
    # fighting this phantom). Only surface it while a textbox is actually open.
    if "msg" in keep and not keep.get("dialogue") and not keep.get("in_battle"):
        del keep["msg"]
    flags = st.get("flags_csv")
    if flags:
        nz = {i: v for i, v in enumerate(str(flags).split(",")) if v not in ("0", "")}
        if nz:
            keep["flags"] = nz
    items = st.get("items_csv")
    if items:
        keep["items"] = items
    return keep


def _extract_json(text: str) -> dict | None:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.S)
    start = text.find("{")
    if start < 0:
        return None
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(text[start:i + 1])
                except json.JSONDecodeError:
                    return None
    return None


def _sanitize_action(raw: dict | None) -> dict:
    if not isinstance(raw, dict):
        return {"keys": {}, "hold_frames": 10, "why": "(unparseable reply)"}
    raw_keys = raw.get("keys")
    if isinstance(raw_keys, list):  # models sometimes answer ["z"] instead of {"z": true}
        raw_keys = {k: True for k in raw_keys}
    keys = {k: True for k, v in (raw_keys or {}).items()
            if k in VALID_KEYS and v}
    hold = raw.get("hold_frames", 10)
    try:
        hold = max(1, min(60, int(hold)))
    except (TypeError, ValueError):
        hold = 10
    out = {"keys": keys, "hold_frames": hold,
           "why": str(raw.get("why") or "(no justification)")[:500]}
    if raw.get("notes") is not None:
        out["notes"] = str(raw.get("notes"))[:1500]
    if raw.get("pin"):
        out["pin"] = str(raw.get("pin"))[:80]
    if raw.get("zoom"):
        out["zoom"] = True
    return out


class VLMAgent(Agent):
    """Sends obs (screen + pruned state) to a chat-completions model and
    injects the returned keys. Works with OpenAI-compatible and Anthropic APIs."""

    def __init__(self):
        self.provider = os.environ.get("UBENCH_PROVIDER", "openai").lower()
        self.api_base = os.environ.get(
            "UBENCH_API_BASE",
            "https://api.openai.com/v1" if self.provider == "openai"
            else "https://api.anthropic.com").rstrip("/")
        self.api_key = os.environ.get("UBENCH_API_KEY", "")
        if not self.api_key:
            raise SystemExit("VLMAgent needs UBENCH_API_KEY")
        self.model = os.environ.get(
            "UBENCH_MODEL",
            "gpt-4o" if self.provider == "openai" else "claude-sonnet-4-5-20250929")
        self.memory: list[dict] = []
        self.memory_n = int(os.environ.get("UBENCH_MEMORY", "8"))
        self.notes = ""
        self.pins: list[dict] = []
        self.max_pins = int(os.environ.get("UBENCH_MAX_PINS", "4"))
        self.usage: dict = {}
        self._last_usage: dict | None = None
        self._zoom_next = False
        self.name = f"vlm-{self.model}"

    # -------------------------------------------------------------- http
    def _post(self, url: str, headers: dict, payload: dict, timeout=120) -> dict:
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json",
                     "User-Agent": "benchtale/1.0", **headers})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            body = e.read()[:500]
            raise RuntimeError(f"api {e.code}: {body}") from e

    def _call(self, user_content: list[dict]) -> str:
        if self.provider == "anthropic":
            resp = self._post(
                f"{self.api_base}/v1/messages",
                {"x-api-key": self.api_key, "anthropic-version": "2023-06-01"},
                {"model": self.model, "max_tokens": 400,
                 "system": _SYSTEM,
                 "messages": [{"role": "user", "content": user_content}]})
            return "".join(b.get("text", "") for b in resp.get("content", []))
        # openai-compatible
        payload = {"model": self.model, "max_tokens": 1600,
                   "messages": [{"role": "system", "content": _SYSTEM},
                                {"role": "user", "content": user_content}]}
        effort = os.environ.get("UBENCH_REASONING_EFFORT")
        if effort:
            payload["reasoning_effort"] = effort
        resp = self._post(
            f"{self.api_base}/chat/completions",
            {"Authorization": f"Bearer {self.api_key}"},
            payload)
        u = resp.get("usage") or {}
        self._last_usage = {
            "prompt": u.get("prompt_tokens"), "completion": u.get("completion_tokens"),
            "reasoning": (u.get("completion_tokens_details") or {}).get("reasoning_tokens")}
        for k, v in self._last_usage.items():
            if v:
                self.usage[k] = self.usage.get(k, 0) + v
        return resp["choices"][0]["message"]["content"]

    # -------------------------------------------------------------- agent
    def act(self, obs: dict) -> dict:
        content: list[dict] = []
        b64 = _png_b64(obs.get("screen"))
        if b64 and self.provider == "openai":
            content.append({"type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{b64}"}})
        # full-res screenshot next turn if the model asked for a zoom
        if getattr(self, "_zoom_next", False):
            zb64 = _png_b64(obs.get("screen"), max_w=9999)
            if zb64 and self.provider == "openai" and len(content) >= 1:
                content[0] = {"type": "image_url",
                              "image_url": {"url": f"data:image/png;base64,{zb64}"}}
            self._zoom_next = False
        elif b64:
            content.append({"type": "image",
                            "source": {"type": "base64", "media_type": "image/png",
                                       "data": b64}})
        prompt = {"state": _prune_state(obs.get("state") or {}),
                  "recent": self.memory[-self.memory_n:]}
        if getattr(self, "notes", ""):
            prompt["your_notes"] = self.notes
        if self.pins:
            prompt["your_pins"] = [p["label"] for p in self.pins]
        content.append({"type": "text", "text": json.dumps(prompt)})
        if self.provider == "openai":
            for p in self.pins:
                content.append({"type": "text",
                                "text": f'pinned screenshot "{p["label"]}":'})
                content.append({"type": "image_url",
                                "image_url": {"url": f"data:image/png;base64,{p['b64']}"}})

        raw = None
        last_err = None
        for attempt in range(3):  # reasoning models sometimes return null content; retries+backoff recover most
            try:
                raw = _extract_json(self._call(content))
                break
            except Exception as e:
                last_err = e
                if attempt < 2:
                    time.sleep(2 + attempt * 4)  # brief backoff: CC degrades in bursts, burning a step per error is unfair
        if raw is None:  # API outage must not crash a scored run
            e = last_err
            action = {"keys": {}, "hold_frames": 15,
                      "why": f"(api error: {e!r:.120} — freezing a beat)"}
            self.memory.append(action)
            return action

        action = _sanitize_action(raw)
        if "notes" in action:  # persistent scratchpad: full rewrite each time, survives the memory window
            self.notes = action["notes"]
        if "pin" in action and b64:  # visual memory: current screenshot saved under the label
            self.pins = [p for p in self.pins if p["label"] != action["pin"]]
            self.pins.append({"label": action["pin"], "b64": b64})
            self.pins = self.pins[-self.max_pins:]
        if action.get("zoom"):
            self._zoom_next = True
        if self._last_usage:  # per-step token usage lands in the jsonl row for cost analysis
            action["usage"] = self._last_usage
        self.memory.append({"keys": sorted(action["keys"]),
                            "hold_frames": action["hold_frames"],
                            "why": action["why"]})
        return action


# ---------------------------------------------------------- Command Code CLI

class CmdCLiAgent(Agent):
    """Uses the Command Code `cmd` CLI (headless `cmd -p`) as the decision
    engine — e.g. deepseek-v4.1-flash through a Command Code subscription.
    Text-only input, so run with --obs-mode state.

    Env: COMMAND_CODE_API_KEY (user_... key), UBENCH_CC_MODEL (default
    deepseek/deepseek-v4.1-flash), UBENCH_MEMORY."""

    def __init__(self):
        if not os.environ.get("COMMAND_CODE_API_KEY"):
            raise SystemExit("CmdCLiAgent needs COMMAND_CODE_API_KEY")
        self.model = os.environ.get("UBENCH_CC_MODEL", "deepseek/deepseek-v4.1-flash")
        self.memory: list[dict] = []
        self.memory_n = int(os.environ.get("UBENCH_MEMORY", "8"))
        self.name = f"cmdcli-{self.model.split('/')[-1]}"
        import shutil
        self._node = shutil.which("node") or "node"
        # npm shim is `cmd.cmd`; calling it bare collides with cmd.exe —
        # invoke the real node entry point instead.
        pkg = os.environ.get(
            "UBENCH_CC_ENTRY",
            "C:/hostedtoolcache/node/24.22.2/x64/node_modules/"
            "command-code/dist/index.mjs")
        self._entry = pkg

    def act(self, obs: dict) -> dict:
        import subprocess
        prompt = {
            "state": _prune_state(obs.get("state") or {}),
            "recent": self.memory[-self.memory_n:],
        }
        q = (_SYSTEM + "\n\nCURRENT TURN\n" + json.dumps(prompt) +
             "\n\nRespond with ONLY the JSON action object.")
        argv = [self._node, self._entry, "-p", q, "-m", self.model,
                "--max-turns", "2", "--skip-onboarding", "--no-auto-update"]
        effort = os.environ.get("UBENCH_CC_EFFORT")
        if effort:
            argv += ["--effort", effort]
        try:
            r = subprocess.run(argv, capture_output=True, text=True, timeout=180)
            text = r.stdout.strip()
            if r.returncode != 0:
                raise RuntimeError(f"cmd rc={r.returncode}: {r.stderr[:200]}")
        except Exception as e:
            action = {"keys": {}, "hold_frames": 15,
                      "why": f"(cli error: {e!r:.120} — holding still)"}
            self.memory.append(action)
            return action
        action = _sanitize_action(_extract_json(text))
        self.memory.append({"keys": sorted(action["keys"]),
                            "hold_frames": action["hold_frames"],
                            "why": action["why"]})
        return action


# ---------------------------------------------------------- typesafe/jev

_JEV_KEY_CRITERIA = {
    "z": "confirm, interact, advance dialogue — the main action button",
    "x": "cancel, close menu",
    "c": "open the menu",
    "up": "walk up when free in a room, or move the menu cursor up when a menu or grid is open",
    "down": "walk down when free in a room, or move the menu cursor down when a menu or grid is open",
    "left": "walk left when free in a room, or move the menu cursor left when a menu or grid is open",
    "right": "walk right when free in a room, or move the menu cursor right when a menu or grid is open",
    "wait": "press nothing — let a cutscene or timer play out",
}

# "Manual tier": documents the controls and what is visually on screen —
# parity with a human player, who sees the UI. No strategy or walkthrough.
_JEV_MANUAL = (
    "Controls: z confirms / interacts / advances dialogue. x cancels and closes "
    "menus. c opens the menu. Arrow keys walk around rooms and move the cursor "
    "in menus. Menus and grids are navigated with arrows and confirmed with z.\n"
    "The naming screen shows a grid of letters; below it a bottom row with the "
    "options Quit, Backspace, Done. Names accept at most 6 letters. Typing is "
    "finished by moving the cursor to Done and confirming. After that a confirm "
    "screen asks yes/no; move the cursor onto yes and confirm to start the game."
)

_JEV_HOLD_CRITERIA = {
    "tap": "a quick tap (~4 frames) — for menus and precise cursor moves",
    "short": "a short press (~12 frames) — small steps",
    "hold": "a long hold (~30 frames) — walking across rooms",
}


class JevAgent(Agent):
    """typesafe/jev decision model via the Command Code Provider API
    (POST /provider/v1/systemone — direct HTTP, no CLI spawn). jev is not
    a chat model: it takes typed questions and answers with probabilities.
    Each step asks one `choice` question over the key set plus one over
    hold duration, batched in a single request (they share one state).
    Text-only, so run with --obs-mode state.

    jev is deterministic — same input, same answer — so the state carries
    anti-loop signals (step number, stuck_steps counting frames without
    state change); identical states would otherwise loop forever.

    Note: jev cannot write a natural-language inner monologue — the `why`
    field records the decision trace (chosen key + probability spread)
    instead. steps count as justified but read differently from VLM runs.

    Env: COMMAND_CODE_API_KEY, UBENCH_MEMORY, UBENCH_JEV_MODEL."""

    ENDPOINT = "https://api.commandcode.ai/provider/v1/systemone"

    def __init__(self):
        self.key = os.environ.get("COMMAND_CODE_API_KEY")
        if not self.key:
            raise SystemExit("JevAgent needs COMMAND_CODE_API_KEY")
        self.model = os.environ.get("UBENCH_JEV_MODEL", "typesafe/jev-1.14.0")
        self.endpoint = os.environ.get("UBENCH_JEV_ENDPOINT", self.ENDPOINT)
        self.memory: list[dict] = []
        self.memory_n = int(os.environ.get("UBENCH_MEMORY", "8"))
        self.name = f"jev-{self.model.split('/')[-1]}"
        self.step_count = 0
        self._stuck = 0
        self._last_sig = None
        self.seq_len = int(os.environ.get("UBENCH_JEV_SEQ", "1"))
        self._queue: list[dict] = []

    def _payload_state_extra(self) -> dict:
        return {}

    def _signature(self, st: dict):
        return (st.get("room_name"), st.get("px"), st.get("py"),
                st.get("dialogue"), st.get("choicer"), st.get("naming"),
                st.get("charname"), st.get("sel_row"), st.get("sel_col"),
                st.get("sel2"), st.get("plot"), st.get("in_battle"))

    def _post(self, payload: dict) -> dict:
        import urllib.request
        headers = {"Authorization": f"Bearer {self.key}",
                   "Content-Type": "application/json",
                   "User-Agent": "benchtale/1.0"}
        if payload.get("assets"):
            headers["TypeSafe-Danger-Zone-Images"] = "true"
        req = urllib.request.Request(
            self.endpoint, data=json.dumps(payload).encode(),
            headers=headers)
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode())

    def act(self, obs: dict) -> dict:
        st = _prune_state(obs.get("state") or {})
        self.step_count += 1
        sig = self._signature(st)
        self._stuck = self._stuck + 1 if sig == self._last_sig else 0
        self._last_sig = sig

        if self._queue:
            item = self._queue.pop(0)
            key = item["key"]
            keys = {} if key == "wait" else {key: True}
            action = {"keys": keys, "hold_frames": item["frames"],
                      "why": f"seq {item['i']}/{item['n']}: {key} (planned, conf {item['conf']:.2f})"}
            self.memory.append({"key": key, "seq": True})
            return action

        state = {
            "game": "Undertale — you are playing it. Goal: progress through the game, starting by naming the fallen human and entering the Ruins.",
            "manual": _JEV_MANUAL,
            "current": st,
            "recent_actions": self.memory[-self.memory_n:],
            "step": self.step_count,
            "stuck_steps": self._stuck,
        }
        state.update(self._payload_state_extra())
        assets = {}
        b64 = _png_b64(obs.get("screen"))
        if b64:
            ref = f"screen-img-{self.step_count}"
            state["screen"] = ref
            assets[ref] = {"type": "image", "format": "png", "data_base64": b64}
        key_instructions = ("Which single key should the player press next to make progress in the game? "
                            "If stuck_steps is high, the current approach is failing — prefer a key that "
                            "differs from the dominant ones in recent_actions.")
        if b64:
            key_instructions += " The image in `screen` shows exactly what the player sees right now — use it."
        questions = {}
        if self.seq_len > 1:
            for i in range(1, self.seq_len + 1):
                questions[f"key{i}"] = {
                    "type": "choice",
                    "instructions": (key_instructions.replace(
                        "Which single key should the player press next",
                        f"In the next sequence of {self.seq_len} presses, which key should be pressed "
                        f"{'first' if i == 1 else 'second' if i == 2 else 'third' if i == 3 else str(i)+'th'}")),
                    "criteria": _JEV_KEY_CRITERIA,
                }
        else:
            questions["key"] = {"type": "choice", "instructions": key_instructions,
                                "criteria": _JEV_KEY_CRITERIA}
        questions["hold"] = {"type": "choice",
                             "instructions": "How long should that key be held down?",
                             "criteria": _JEV_HOLD_CRITERIA}
        payload = {
            "model": self.model,
            "state": state,
            "questions": questions,
        }
        if assets:
            payload["assets"] = assets
        try:
            out = self._post(payload)
            answers = out["answers"]
        except Exception as e:
            action = {"keys": {}, "hold_frames": 15,
                      "why": f"(jev error: {e!r:.120} — holding still)"}
            self.memory.append({"key": "wait", "err": True})
            return action

        key_a = answers.get("key") or answers.get("key1") or {}
        hold_a = answers.get("hold", {})
        key = key_a.get("choice", "wait")
        if key not in _JEV_KEY_CRITERIA:
            key = "wait"
        hold = hold_a.get("choice", "short")
        frames = {"tap": 4, "short": 12, "hold": 30}.get(hold, 12)

        if self.seq_len > 1:
            confs = []
            for i in range(2, self.seq_len + 1):
                ka = answers.get(f"key{i}", {})
                k = ka.get("choice", "wait")
                if k not in _JEV_KEY_CRITERIA:
                    k = "wait"
                self._queue.append({"key": k, "frames": frames, "i": i,
                                    "n": self.seq_len,
                                    "conf": ka.get("confidence") or 0.0})
                if i < self.seq_len:
                    self._queue.append({"key": "wait", "frames": 15, "i": i,
                                        "n": self.seq_len,
                                        "conf": 0.0})
                confs.append(k)

        probs = key_a.get("probabilities") or {}
        spread = ", ".join(f"{k}:{v:.2f}" for k, v in
                           sorted(probs.items(), key=lambda kv: -kv[1])[:3])
        conf = key_a.get("confidence")
        why = (f"chose {key} (conf {conf:.2f}) — {spread}" if conf is not None
               else f"chose {key} — {spread}")

        keys = {} if key == "wait" else {key: True}
        if key == "wait":
            frames = min(frames, 15)
        if self.seq_len > 1 and self._queue:
            self._queue.insert(0, {"key": "wait", "frames": 15, "i": 1,
                                   "n": self.seq_len, "conf": 0.0})
            why += " | planned: " + ",".join([key] + confs)
        action = {"keys": keys, "hold_frames": frames, "why": why}
        self.memory.append({"key": key, "hold": hold,
                            "conf": round(conf or 0.0, 2)})
        return action


class LeaderJevAgent(JevAgent):
    """Hybrid leader+decision-model agent: a chat LLM (deepseek-flash via the
    Provider API) reads the pruned state every N steps — or when jev gets
    stuck — and emits one short micro-objective ("move the cursor onto Done
    and confirm"). jev then executes key-by-key with that objective in its
    state. This is the canonical decision-model architecture: planning in
    the leader, reflexes in jev.

    The leader output is logged inside each step's `why`. Env:
    UBENCH_LEADER_MODEL, UBENCH_LEADER_EVERY (default 12)."""

    CHAT_ENDPOINT = "https://api.commandcode.ai/provider/v1/chat/completions"

    def __init__(self):
        super().__init__()
        self.leader_model = os.environ.get("UBENCH_LEADER_MODEL",
                                           "deepseek/deepseek-v4.1-flash")
        self.leader_every = int(os.environ.get("UBENCH_LEADER_EVERY", "8"))
        self.objective = ""
        self.objective_age = 0
        self.name = f"leaderjev-{self.leader_model.split('/')[-1]}+{self.model.split('/')[-1]}"

    def _post_chat(self, payload: dict) -> dict:
        import urllib.request
        req = urllib.request.Request(
            self.CHAT_ENDPOINT, data=json.dumps(payload).encode(),
            headers={"Authorization": f"Bearer {self.key}",
                     "Content-Type": "application/json",
                     "User-Agent": "benchtale/1.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())

    def _consult_leader(self, st: dict, screen=None) -> str:
        prompt = (
            "You are the strategy planner for an agent playing Undertale. You see the game screen, the game "
            "state as JSON, and the recent key presses. Give ONE short micro-objective for the next few steps "
            "— a concrete cursor/movement instruction executable with z/x/c and arrow keys only (e.g. 'move "
            "the cursor down to the bottom row, then right onto Done, then press z'). One sentence, no "
            "explanation, no strategy beyond what the screen and state show. Never reference guides or "
            "outside knowledge.\n"
            f"manual: {_JEV_MANUAL}\n"
            f"state: {json.dumps(st)}\n"
            f"recent_actions: {json.dumps(self.memory[-self.memory_n:])}\n"
            f"stuck_steps: {self._stuck}\n"
            f"previous_objective: {self.objective or '(none)'}\n"
            "micro-objective:")
        b64 = _png_b64(screen, max_w=640)
        if b64:
            content = [{"type": "text", "text": prompt},
                       {"type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{b64}"}}]
        else:
            content = prompt
        try:
            out = self._post_chat({
                "model": self.leader_model,
                "messages": [{"role": "user", "content": content}],
                "max_tokens": 900,
                "reasoning_effort": os.environ.get("UBENCH_LEADER_EFFORT", "low"),
            })
            txt = (out["choices"][0]["message"].get("content") or "").strip()
            return txt.splitlines()[0][:240] if txt else ""
        except Exception as e:
            return f"(leader error: {e!r:.80})"

    def act(self, obs: dict) -> dict:
        st = _prune_state(obs.get("state") or {})
        need = (not self._queue
                and (not self.objective or self.objective.startswith("(")
                     or self.step_count % self.leader_every == 0
                     or self._stuck >= 6))
        if need:
            self.objective = self._consult_leader(st, obs.get("screen"))
            self.objective_age = 0
        else:
            self.objective_age += 1

        action = super().act(obs)
        if not action["why"].startswith("(jev error"):
            action["why"] = f"[obj: {self.objective}] " + action["why"]
        return action

    def _payload_state_extra(self) -> dict:
        return {"objective": self.objective}


AGENTS = {"scripted": ScriptedConfirmAgent, "vlm": VLMAgent, "cmd": CmdCLiAgent,
          "jev": JevAgent, "leaderjev": LeaderJevAgent}


def make_agent(name: str) -> Agent:
    if name not in AGENTS:
        raise SystemExit(f"unknown agent {name!r}; available: {sorted(AGENTS)}")
    return AGENTS[name]()
