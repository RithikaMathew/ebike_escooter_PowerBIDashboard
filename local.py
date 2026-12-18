"""Start an independent, localhost-only dashboard on Mac or Windows."""
import getpass
import os
from pathlib import Path
import re
import subprocess
import sys


root = Path(__file__).resolve().parent
os.chdir(root)
python = sys.executable

secret = Path(".streamlit/secrets.toml")
if not Path("power_bi_export.csv").exists() and not secret.exists():
    token = getpass.getpass("Your read-only GitHub token for RithikaMathew/powerbi-data (hidden): ").strip()
    if not re.fullmatch(r"[A-Za-z0-9_]+", token):
        sys.exit("Invalid token format. Run again.")
    secret.parent.mkdir(mode=0o700, exist_ok=True)
    with os.fdopen(os.open(secret, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w") as file:
        file.write(f'GITHUB_DATA_TOKEN = "{token}"\n')
port = int(os.getenv("EBIKE_LOCAL_PORT", "8501"))
print(f"Open http://127.0.0.1:{port} in your browser. Press Ctrl+C to stop.", flush=True)
command = [str(python), "-m", "streamlit", "run", "app.py",
                      "--server.address=127.0.0.1", f"--server.port={port}",
                      "--server.headless=true", "--browser.gatherUsageStats=false"]
if os.name == "nt":
    try:
        sys.exit(subprocess.call(command))
    except KeyboardInterrupt:
        sys.exit(0)
os.execv(str(python), command)
