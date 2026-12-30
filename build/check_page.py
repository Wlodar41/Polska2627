"""The last look before the page goes live, and a daily look at the sources behind it (29 Dec 2026).

  python build/check_page.py index.html     # exit 1, with the reason, when the page would be broken
  python build/check_page.py --sources      # exit 1 when a source has not been read for 2 days

The refresh pushes only a page that passes.  The source check runs once a day (see refresh.yml), so a site that changed
shape gives one GitHub email a day instead of nothing: Daily Faceoff was not read from 16 to 29 Dec 2026 and no one knew.
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
SOURCES = {"Daily Faceoff (lines and injury news)": "dfo-injuries.json", "CBS (injuries)": "injuries.json",
           "Frozen Pool (hot and cold)": "frozenpool-hotnot.json"}
TEAMS, FEWEST_PLAYERS = 10, 600
MAX_DAYS = 2


def page_faults(text):
    """What is wrong with the page's own data; an empty list is a page that can go live."""
    found = re.findall(r"/\*MOCK-DATA\*/(.*?)/\*END-MOCK-DATA\*/", text, re.S)
    if len(found) != 1:
        return [f"the data block is there {len(found)} times, not once"]
    try:
        d = json.loads(found[0])
    except ValueError as e:
        return [f"the data block does not read as JSON ({e})"]
    bad = []
    if d.get("live") is not True:
        bad.append("the data is not marked live")
    if len(d.get("teams") or []) != TEAMS:
        bad.append(f"{len(d.get('teams') or [])} pool teams, not {TEAMS}")
    if len(d.get("players") or {}) < FEWEST_PLAYERS:
        bad.append(f"only {len(d.get('players') or {})} players")
    if not text.rstrip().endswith("</html>"):
        bad.append("the page is cut short")
    return bad


def source_faults(folder, now):
    bad = []
    for name, file in SOURCES.items():
        try:
            when = str(json.loads((Path(folder) / file).read_text(encoding="utf-8"))["fetched"])[:10]
            days = (now.date() - dt.date.fromisoformat(when)).days
        except (OSError, ValueError, KeyError, TypeError):
            bad.append(f"{name}: data/{file} cannot be read")
            continue
        if days > MAX_DAYS:
            bad.append(f"{name}: last read {when}, {days} days ago")
    return bad


if __name__ == "__main__":
    if "--sources" in sys.argv:
        faults = source_faults(HERE / "data", dt.datetime.now(dt.timezone.utc))
    else:
        faults = page_faults(Path(sys.argv[1]).read_text(encoding="utf-8"))
    for f in faults:
        print(f"::error::{f}")
    sys.exit(1 if faults else 0)
