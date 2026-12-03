"""Snapshot/restore Undertale save files as named checkpoints.

Save points are the game's own checkpoint system: file0 (main save),
file9 (meta), undertale.ini (cross-run). Snapshot copies them out of the
game's AppData dir; restore kills the game, copies them back, relaunches,
and the title menu offers CONTINUE at the saved room.

Usage:
  python tools/checkpoint.py save <name>     # capture current save state
  python tools/checkpoint.py load <name>     # kill game, restore, relaunch
  python tools/checkpoint.py list            # show checkpoints

NOTE for benchmark integrity: a run booted from a checkpoint is NOT
comparable to a full-boot run — checkpoints are for section testing and
failure analysis, not scored leaderboard entries (unless declared).
"""
import shutil, subprocess, sys, time
from pathlib import Path

APPDATA = Path.home() / "AppData/Local/UNDERTALE"
CKPT_DIR = Path(__file__).resolve().parent.parent / "runs" / "checkpoints"
GAME_DIR = Path(r"C:/Program Files (x86)/Steam/steamapps/common/Undertale")
FILES = ["file0", "file9", "undertale.ini"]


def save(name: str):
    dest = CKPT_DIR / name
    dest.mkdir(parents=True, exist_ok=True)
    copied = []
    for f in FILES:
        src = APPDATA / f
        if src.exists():
            shutil.copy2(src, dest / f)
            copied.append(f)
    if "file0" not in copied:
        print(f"WARNING: no file0 in AppData — checkpoint '{name}' has no real save")
    else:
        head = (dest / "file0").read_text(errors="replace").splitlines()[:6]
        print(f"checkpoint '{name}' saved ({', '.join(copied)})")
        print(f"  file0 head: {head}")


def load(name: str):
    src = CKPT_DIR / name
    if not (src / "file0").exists():
        raise SystemExit(f"checkpoint '{name}' not found or empty")
    subprocess.run(["taskkill", "//IM", "UNDERTALE.exe", "//F"], capture_output=True)
    time.sleep(2)
    for f in FILES:
        s = src / f
        if s.exists():
            shutil.copy2(s, APPDATA / f)
    subprocess.Popen(["./UNDERTALE.exe", "-game", "data_bench.win"], cwd=str(GAME_DIR))
    print(f"checkpoint '{name}' restored, game relaunching — title menu will offer CONTINUE")
    print("wait ~12s before driving input")


def lst():
    if not CKPT_DIR.exists():
        print("(no checkpoints)")
        return
    for d in sorted(CKPT_DIR.iterdir()):
        if d.is_dir():
            has = "file0" if (d / "file0").exists() else "EMPTY"
            print(f"{d.name}: {has}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
    elif sys.argv[1] == "save":
        save(sys.argv[2])
    elif sys.argv[1] == "load":
        load(sys.argv[2])
    elif sys.argv[1] == "list":
        lst()
