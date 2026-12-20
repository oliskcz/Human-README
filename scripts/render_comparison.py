"""Render showcase/compare-readmes to assets/compare-readmes.png with headless Chrome."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "showcase" / "compare-readmes" / "index.html"
OUT = ROOT / "assets" / "compare-readmes.png"

CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
    shutil.which("chromium-browser") or "",
]


def find_browser():
    for candidate in CANDIDATES:
        if candidate and Path(candidate).exists():
            return candidate
    raise SystemExit("No Chrome, Edge, or Chromium found")


def main():
    browser = find_browser()
    OUT.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="compare-render-") as profile:
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--no-first-run",
            "--no-default-browser-check",
            "--force-device-scale-factor=1",
            "--window-size=1600,800",
            f"--user-data-dir={profile}",
            "--virtual-time-budget=12000",
            f"--screenshot={OUT}",
            PAGE.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if res.returncode != 0 or not OUT.exists():
            sys.stderr.write(res.stderr[-3000:])
            raise SystemExit(f"render failed (exit {res.returncode})")
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
