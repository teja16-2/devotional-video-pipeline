import json, os, re, subprocess, sys

NB = "46fd7343-ef51-4f12-8351-4af5e10ad6c6"

def nlm(*args):
    r = subprocess.run(["notebooklm", *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace",
                       env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    if r.returncode != 0:
        sys.exit("NotebookLM error:\n" + (r.stdout + r.stderr)[-1500:])
    return r.stdout

def find_id(data):
    if isinstance(data, dict):
        if data.get("id"):
            return data["id"]
        data = list(data.values())
    if isinstance(data, list):
        for item in data:
            found = find_id(item)
            if found:
                return found

with open("episodes.json", encoding="utf-8") as f:
    episodes = json.load(f)
ep = next((e for e in episodes if e["status"] == "pending"), None)
if not ep:
    sys.exit("No pending episodes.")
short = ep["format"] == "SHORT"
print("Making episode", ep["episode"], ep["format"])

saved = {}
if os.path.exists("sources.json"):
    with open("sources.json") as f:
        saved = json.load(f)

nums = [int(n) for n in re.findall(r"\d+", str(ep["adhyaya"]))]
source_args = []
for n in range(nums[0], nums[-1] + 1):
    url = f"https://shlokam.org/te/bhagavatam/canto-{ep['skandha']}-chapter-{n}.htm"
    if url not in saved:
        out = nlm("source", "add", url, "-n", NB, "--json")
        saved[url] = find_id(json.loads(out))
        if not saved[url]:
            sys.exit("Could not read the source ID:\n" + out)
        with open("sources.json", "w") as f:
            json.dump(saved, f, indent=2)
        nlm("source", "wait", saved[url], "-n", NB)
    source_args += ["-s", saved[url]]

limit = "30 SECONDS, MAXIMUM 50 WORDS" if short else "UNDER 5 MINUTES, MAXIMUM 500 WORDS"
prompt = f"""🔴 NARRATION AND ON-SCREEN TEXT: TELUGU ONLY. 🔴
🔴 LENGTH: {limit}. 🔴
Srimad Bhagavatham devotional video. Cover ONLY these events, in this order:
{ep['events']}
Use only the selected sources. Add no events. No long introduction.
🔴 CHECK: TELUGU ONLY, {limit}. 🔴"""
with open("prompt.txt", "w", encoding="utf-8") as f:
    f.write(prompt)

print("Generating. This can take 30 minutes or more...")
out = nlm("generate", "video", "-n", NB, "--prompt-file", "prompt.txt",
          "--format", "short" if short else "explainer", "--language", "te",
          *source_args, "--wait", "--timeout", "3600", "--interval", "30",
          "--retry", "3", "--json")
print(out)
if "completed" not in out.lower():
    sys.exit("Not confirmed as completed. Send me the output above.")

name = f"ep{ep['episode']:03}.mp4"
nlm("download", "video", name, "-n", NB)
ep["status"] = "made"
with open("episodes.json", "w", encoding="utf-8") as f:
    json.dump(episodes, f, ensure_ascii=False, indent=2)
print("Downloaded:", name)