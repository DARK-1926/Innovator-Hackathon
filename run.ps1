# One command: rebuild all task packages and re-run the full validation gauntlet (no API key needed).
# Prereqs: Docker running, `pip install "harbor==0.25.*"` (Python >= 3.12), git.
python -m factory all
Get-Content evidence\scorecard.md
