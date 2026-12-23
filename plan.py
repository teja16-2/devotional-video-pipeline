import html, json, re, subprocess, sys, urllib.request
from google import genai
from google.genai import types

MODELS = ["gemini-3.6-flash", "gemini-3.5-flash-lite", "gemini-3.8-flash"]

with open("state.json", encoding="utf-8") as f:
    state = json.load(f)

r = subprocess.run([sys.executable, "-m", "yt_dlp", "--encoding", "utf-8",
                    "--print", "%(.{title,description})j", state["last_url"]],
                   capture_output=True, text=True, encoding="utf-8", errors="ignore")
ep1 = r.stdout.strip() or state["last_title"] + " " + state["last_event"]

source = ""
for n in range(1, 8):
    url = f"https://shlokam.org/te/bhagavatam/canto-1-chapter-{n}.htm"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    page = urllib.request.urlopen(req, timeout=60).read().decode("utf-8")
    page = re.sub(r"(?s)<(script|style).*?</\1>", " ", page)
    text = html.unescape(re.sub(r"<[^>]+>", " ", page)).split("↑")[0]
    source += f"\n\n=== Skandha 1, Adhyaya {n} ===\n" + re.sub(r"\s+", " ", text)
    print("Read adhyaya", n)

prompt = f"""You are the continuity editor of a Telugu Srimad Bhagavatham series.
Using ONLY the source, list every event of Skandha 1, Adhyayas 1-7, in order, grouped into episodes.
Episode 1 is already published: {ep1}
State: {state["last_event"]}
Mark events Episode 1 clearly covered as status "done" (episode 1). Mark anything it skipped or
only mentioned briefly as "pending". Pending episodes start at number 2 and alternate
SHORT (one event, 30 sec), LONG (several events, 5 min). Skip nothing.
Return JSON: [{{"episode": int, "format": "SHORT or LONG", "skandha": 1, "adhyaya": "str",
"events": "Telugu", "status": "done or pending"}}]
SOURCE: {source}"""

client = genai.Client()
for model in MODELS:
    try:
        res = client.models.generate_content(
            model=model, contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json"))
        episodes = json.loads(res.text)
        break
    except Exception as e:
        print(model, "failed:", str(e)[:100])
else:
    sys.exit("All models failed. Try again later.")

with open("episodes.json", "w", encoding="utf-8") as f:
    json.dump(episodes, f, ensure_ascii=False, indent=2)
print("Saved", len(episodes), "episodes to episodes.json")