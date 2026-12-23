import json, subprocess, sys

def run(*args):
    if subprocess.run([sys.executable, *args]).returncode != 0:
        sys.exit("Stopped at " + args[0] + ". Fix that error before running again.")

def current():
    with open("episodes.json", encoding="utf-8") as f:
        episodes = json.load(f)
    return next((e for e in episodes if e["status"] in ("pending", "made")), None)

ep = current()
if not ep:
    sys.exit("No episodes left. Build the next list.")
if ep["status"] == "pending":
    run("make_video.py")
    ep = current()
run("edit.py", f"ep{ep['episode']:03}.mp4")
run("meta.py")
run("thumb.py")
run("upload.py")
