"""Copy each course's xeus-lite schedule table into docs/_shared/calendars/.

Run after a xeus-lite site's schedule changes:

    python scripts/sync_calendars.py
"""

import importlib.util
import re
import ssl
import sys
import urllib.request
from pathlib import Path

try:
    import certifi

    CONTEXT = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    CONTEXT = None

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "_shared" / "calendars"
TABLE = re.compile(r'<table class="schedule".*?</table>', re.S)
COMMENT = re.compile(r"<!--.*?-->", re.S)
HREF = re.compile(r'href="(?!https?:|mailto:|#)\.?/?([^"]*)"')
ANCHOR = re.compile(r"<a (?![^>]*\btarget=)")


def load_courses():
    spec = importlib.util.spec_from_file_location("site_main", ROOT / "main.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.COURSES


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "calendar-sync"})
    with urllib.request.urlopen(request, timeout=30, context=CONTEXT) as response:
        return response.read().decode("utf-8")


def clean(table, base):
    table = COMMENT.sub("", table)
    table = HREF.sub(lambda m: f'href="{base}{m.group(1)}"', table)
    table = ANCHOR.sub('<a target="_blank" rel="noopener" ', table)
    table = table.replace('class="schedule"', 'class="schedule course-calendar"', 1)
    lines = [line.strip() for line in table.splitlines()]
    return "\n".join(line for line in lines if line) + "\n"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for key, course in load_courses().items():
        url = course.get("xeus_lite")
        if not url:
            continue
        base = url if url.endswith("/") else url + "/"
        match = TABLE.search(fetch(base))
        if not match:
            print(f"{key}: no schedule table at {base}", file=sys.stderr)
            continue
        (OUT / f"{key}.html").write_text(clean(match.group(0), base), encoding="utf-8")
        print(f"{key}: {base}")


if __name__ == "__main__":
    main()
