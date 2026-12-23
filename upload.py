import datetime as dt, json, os, sys
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

with open("episodes.json", encoding="utf-8") as f:
    episodes = json.load(f)
ep = next((e for e in episodes if e["status"] == "made"), None)
if not ep:
    sys.exit("Nothing to upload.")
name = f"ep{ep['episode']:03}"
with open(f"{name}_meta.json", encoding="utf-8") as f:
    meta = json.load(f)
short = ep["format"] == "SHORT"

creds = None
if os.path.exists("token.json"):
    creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    try:
        if not creds.valid:
            creds.refresh(Request())
    except Exception:
        creds = None
if not creds:
    flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
    creds = flow.run_local_server(port=0)
with open("token.json", "w") as f:
    f.write(creds.to_json())

ist = dt.timezone(dt.timedelta(hours=5, minutes=30))
now = dt.datetime.now(ist)
when = now.replace(hour=18 if short else 6, minute=0, second=0, microsecond=0)
if when <= now + dt.timedelta(minutes=15):
    when += dt.timedelta(days=1)

description = meta["description"] + ("\n#Shorts" if short else "")
body = {
    "snippet": {"title": meta["title"][:100], "description": description,
                "tags": meta["tags"], "categoryId": "27",
                "defaultLanguage": "te", "defaultAudioLanguage": "te"},
    "status": {"privacyStatus": "private", "publishAt": when.isoformat(),
               "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True},
}
youtube = build("youtube", "v3", credentials=creds)
video = youtube.videos().insert(
    part="snippet,status", body=body,
    media_body=MediaFileUpload(f"{name}_final.mp4", resumable=True)).execute()

ep["status"] = "uploaded"
ep["video_id"] = video["id"]
with open("episodes.json", "w", encoding="utf-8") as f:
    json.dump(episodes, f, ensure_ascii=False, indent=2)

try:
    youtube.thumbnails().set(videoId=video["id"],
                             media_body=MediaFileUpload(f"{name}_thumb.jpg")).execute()
except Exception as e:
    print("Thumbnail not set:", str(e)[:150])

print("Scheduled for", when.strftime("%d %b %Y, %I:%M %p IST"))
print("https://studio.youtube.com/video/" + video["id"] + "/edit")