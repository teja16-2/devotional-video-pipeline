\# Devotional Video Pipeline



Creates Telugu Srimad Bhagavatham videos and schedules them on YouTube.



\## Flow

1\. make\_video.py: NotebookLM generates the video

2\. edit.py: Gemini finds the end logo reveal; the script trims it and adds a Subscribe button

3\. meta.py: Gemini writes title, description and tags

4\. thumb.py: NotebookLM creates the thumbnail

5\. upload.py: YouTube Data API uploads and schedules



daily.py runs all five. Windows Task Scheduler runs auto.bat.



\## Setup (Windows)

&#x20;   python -m venv .venv

&#x20;   .venv\\Scripts\\activate

&#x20;   pip install -r requirements.txt

&#x20;   python -m playwright install chromium

&#x20;   notebooklm login



Set GEMINI\_API\_KEY, add your own client\_secret.json, and replace the

notebook ID (NB) in make\_video.py and thumb.py.

Run tracker.py with your channel URL, then plan.py, before daily.py.



\## Limitations

\- Uses notebooklm-py, an unofficial library that can break

\- No automatic accuracy check, so review every video

\- plan.py covers only Skandha 1, Adhyayas 1-7

