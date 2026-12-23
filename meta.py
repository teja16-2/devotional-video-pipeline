import base64, html, json, os, subprocess, sys, time
import imageio_ffmpeg
from google import genai
from google.genai import types
from playwright.sync_api import sync_playwright

MODELS = ["gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.8-flash"]

with open("episodes.json", encoding="utf-8") as f:
    episodes = json.load(f)
made = [e for e in episodes if e["status"] == "made"]
if not made:
    sys.exit("No made episode found.")
ep = made[-1]
name = f"ep{ep['episode']:03}"
video = f"{name}_final.mp4"
if not os.path.exists(video):
    sys.exit(video + " not found. Run edit.py first.")
short = ep["format"] == "SHORT"

prompt = f"""Telugu Srimad Bhagavatham channel. Episode {ep['episode']}, {ep['format']} video.
Events: {ep['events']}
Write in Telugu, accurate to these events, no false claims.
Return JSON: {{"title": "under 90 characters, include Ep {ep['episode']}",
"description": "3-4 lines plus 3 hashtags", "tags": ["10 tags"],
"thumbnail_text": "2 to 4 Telugu words"}}"""

client = genai.Client()
meta = None
for attempt in range(10):
    for model in MODELS:
        try:
            r = client.models.generate_content(
                model=model, contents=prompt,
                config=types.GenerateContentConfig(response_mime_type="application/json"))
            meta = json.loads(r.text)
            break
        except Exception as e:
            print(model, "failed:", str(e)[:100])
    if meta:
        break
    print("Waiting 2 minutes...")
    time.sleep(120)
if not meta:
    sys.exit("All models failed. Try again later.")

subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-ss", "8",
                "-i", video, "-frames:v", "1", "frame.png"], check=True)
with open("frame.png", "rb") as f:
    frame = base64.b64encode(f.read()).decode()

w, h = (720, 1280) if short else (1280, 720)
page_html = f"""<meta charset="utf-8">
<body style="margin:0;width:{w}px;height:{h}px;background:#000;position:relative">
<img src="data:image/png;base64,{frame}" style="width:100%;height:100%;object-fit:contain">
<div style="position:absolute;top:30px;left:30px;right:30px;text-align:center;
font:bold 90px 'Nirmala UI';color:#ffe14d;-webkit-text-stroke:10px #000;paint-order:stroke fill">
{html.escape(meta['thumbnail_text'])}</div></body>"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": w, "height": h})
    page.set_content(page_html)
    page.screenshot(path=f"{name}_thumb.jpg", type="jpeg", quality=90)
    browser.close()

with open(f"{name}_meta.json", "w", encoding="utf-8") as f:
    json.dump(meta, f, ensure_ascii=False, indent=2)
print("Saved", f"{name}_meta.json", "and", f"{name}_thumb.jpg")