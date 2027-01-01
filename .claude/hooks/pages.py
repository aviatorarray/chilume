"""Before an edit: stop hand edits to built pages. After an edit to their sources: build again."""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
event = json.load(sys.stdin)
try:
    path = Path(event["tool_input"]["file_path"]).resolve().relative_to(ROOT).as_posix()
except (KeyError, ValueError):
    sys.exit(0)

if event["hook_event_name"] == "PreToolUse":
    if path in ("index.html", "sitemap.xml") or path.startswith(("songs/", "shorts/", "sahitya/", "about/", "en/", "shlokas/", "stories/", "occasions/", "books/")):
        print(f"{path} is built by tools/build.py. Change data/, lyrics/ or tools/build.py instead.", file=sys.stderr)
        sys.exit(2)
elif path.startswith(("data/", "lyrics/")) or path in ("tools/build.py", "tools/names.py"):
    r = subprocess.run([sys.executable, str(ROOT / "tools/build.py")], capture_output=True, text=True, encoding="utf-8", timeout=50)
    if r.returncode:
        print("The site did not build: " + r.stderr[-600:], file=sys.stderr)
        sys.exit(2)
