import json, os, subprocess, sys
from google import genai
from google.genai import types

MODELS = ["gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.8-flash"]

if len(sys.argv) < 2:
    sys.exit("Usage: python tracker.py https://www.youtube.com/@yourchannel")
channel = sys.argv[1].rstrip("/")

videos = []
for tab in ("videos", "shorts"):
    r = subprocess.run(
        [sys.executable, "-m", "yt_dlp", "--ignore-errors", "-I", "1:8",
         "--print", "%(.{timestamp,title,description,webpage_url})j",
         f"{channel}/{tab}"],
        capture_output=True, text=True, encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    videos += [json.loads(line) for line in r.stdout.splitlines() if line.startswith("{")]
if not videos:
    sys.exit("No videos found. Check the channel link.\n" + r.stderr[-800:])
videos.sort(key=lambda v: v.get("timestamp") or 0, reverse=True)

prompt = """These are the latest uploads of a Telugu devotional channel, newest first.
Find the newest Srimad Bhagavatham episode and say how far the story has reached.
Do not guess: use null if the titles and descriptions don't show it.
Return JSON: {"last_title": str, "last_url": str, "format": "LONG or SHORT",
"skandha": int or null, "adhyaya": int or null, "last_event": str or null,
"next_event": str or null}
""" + json.dumps(videos, ensure_ascii=False)

client = genai.Client()
for model in MODELS:
    try:
        r = client.models.generate_content(
            model=model, contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json"))
        state = json.loads(r.text)
        break
    except Exception as e:
        print(model, "failed:", str(e)[:100])
else:
    sys.exit("All models failed. Try again later.")

with open("state.json", "w", encoding="utf-8") as f:
    json.dump(state, f, ensure_ascii=False, indent=2)
print("Saved to state.json")