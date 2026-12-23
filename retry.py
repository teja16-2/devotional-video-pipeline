import subprocess, sys, time

for attempt in range(1, 11):
    print("Attempt", attempt)
    if subprocess.run([sys.executable, *sys.argv[1:]]).returncode == 0:
        break
    print("Waiting 2 minutes...")
    time.sleep(120)
else:
    print("Still failing. Try again after an hour.")