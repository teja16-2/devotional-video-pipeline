import json, os, re, subprocess, sys, tempfile, time
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont
from google import genai
from google.genai import types

FF = imageio_ffmpeg.get_ffmpeg_exe()
MODELS = ["gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.8-flash"]

def info(path):
    log = subprocess.run([FF, "-i", path], capture_output=True, text=True, errors="ignore").stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", log).groups()
    w, ht = re.search(r"Video:.*?, (\d{3,5})x(\d{3,5})", log).groups()
    return int(h) * 3600 + int(m) * 60 + float(s), int(w), int(ht)

def find_logo(path, length, tmp):
    parts = ["These are frames from the end of a video, each labelled with its time. "
             "Find where the closing NotebookLM / Gemini Notebook logo reveal begins, "
             "including its transition. A small corner watermark is NOT the logo reveal. "
             'Return JSON {"logo_start": seconds} or {"logo_start": null}.']
    t = max(0, length - 15)
    while t < length - 0.1:
        jpg = os.path.join(tmp, f"{t:.1f}.jpg")
        subprocess.run([FF, "-y", "-loglevel", "error", "-ss", str(t), "-i", path,
                        "-frames:v", "1", "-vf", "scale=640:-2", jpg], check=True)
        if os.path.exists(jpg):
            with open(jpg, "rb") as f:
                parts += [f"time={t:.1f}", types.Part.from_bytes(data=f.read(), mime_type="image/jpeg")]
        t += 0.5
    client = genai.Client()
    for attempt in range(10):
        for model in MODELS:
            try:
                r = client.models.generate_content(
                    model=model, contents=parts,
                    config=types.GenerateContentConfig(response_mime_type="application/json"))
                return json.loads(r.text)["logo_start"]
            except Exception as e:
                print(model, "failed:", str(e)[:100])
        print("Waiting 2 minutes...")
        time.sleep(120)
    sys.exit("AI check failed. Try again later.")

def button(path, width):
    img = Image.new("RGBA", (600, 160), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, 599, 159), 40, fill=(220, 0, 0, 255))
    font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 80)
    d.text((300, 80), "SUBSCRIBE", font=font, fill="white", anchor="mm")
    img.resize((width, width * 160 // 600)).save(path)

if len(sys.argv) < 2:
    sys.exit("Usage: python edit.py ep002.mp4")
src = sys.argv[1]
out = os.path.splitext(src)[0] + "_final.mp4"
length, w, h = info(src)

with tempfile.TemporaryDirectory() as tmp:
    logo = find_logo(src, length, tmp)
    if logo is not None and length - 15 <= float(logo) <= length:
        end = float(logo)
    else:
        end = length
        print("WARNING: no logo reveal found, so nothing was cut. Check the ending.")
    png = os.path.join(tmp, "sub.png")
    button(png, int(min(w, h) * 0.32))
    start = max(0, end - 5)
    overlay = (f"overlay=x='min(-w+(t-{start})*w*2,W*0.04)':y='H-h-H*0.08':"
               f"enable='gte(t,{start})'")
    subprocess.run([FF, "-y", "-loglevel", "error", "-i", src, "-loop", "1", "-i", png,
                    "-filter_complex", overlay, "-t", str(end), "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", out], check=True)
print(f"Done: {out} (kept {end:.1f}s of {length:.1f}s)")