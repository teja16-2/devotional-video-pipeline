import json, os, subprocess, sys
from PIL import Image, ImageOps

NB = "46fd7343-ef51-4f12-8351-4af5e10ad6c6"

def nlm(*args):
    r = subprocess.run(["notebooklm", *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace",
                       env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    if r.returncode != 0:
        sys.exit("NotebookLM error:\n" + (r.stdout + r.stderr)[-1500:])
    return r.stdout

with open("episodes.json", encoding="utf-8") as f:
    episodes = json.load(f)
if len(sys.argv) > 1:
    ep = next((e for e in episodes if e["episode"] == int(sys.argv[1])), None)
else:
    ep = next((e for e in episodes if e["status"] == "made"), None)
if not ep:
    sys.exit("Episode not found.")
name = f"ep{ep['episode']:03}"
with open(f"{name}_meta.json", encoding="utf-8") as f:
    meta = json.load(f)
short = ep["format"] == "SHORT"

sources = []
if os.path.exists("sources.json"):
    with open("sources.json") as f:
        for url, sid in json.load(f).items():
            if f"canto-{ep['skandha']}-chapter-{str(ep['adhyaya']).split('-')[0]}." in url:
                sources += ["-s", sid]

prompt = f"""A YouTube THUMBNAIL, not an infographic. One single cinematic painting
in reverent Indian Puranic art style, showing this scene: {ep['events']}
Large expressive characters, one clear focal point, warm golden light, rich colors.
The only text: "{meta['thumbnail_text']}" in very large bold Telugu letters.
No charts, boxes, arrows, bullet points or paragraphs."""

print("Creating thumbnail image...")
nlm("generate", "infographic", prompt, "-n", NB, *sources,
    "--orientation", "portrait" if short else "landscape",
    "--language", "te", "--wait", "--retry", "3")
raw = f"{name}_art.png"
if os.path.exists(raw):
    os.remove(raw)
nlm("download", "infographic", raw, "-n", NB)

size = (720, 1280) if short else (1280, 720)
img = ImageOps.pad(Image.open(raw).convert("RGB"), size, color=(0, 0, 0))
img.save(f"{name}_thumb.jpg", quality=88)
print("Saved", f"{name}_thumb.jpg")

if ep.get("video_id"):
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    creds = Credentials.from_authorized_user_file("token.json")
    build("youtube", "v3", credentials=creds).thumbnails().set(
        videoId=ep["video_id"],
        media_body=MediaFileUpload(f"{name}_thumb.jpg")).execute()
    print("Thumbnail sent to YouTube")