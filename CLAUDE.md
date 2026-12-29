# Polska Hockey Pool

The live site is this repository's `main` branch, on GitHub Pages. A push to `main` changes the site.

## Before you change anything

- A refresh job on the PC rewrites `main` often. It replaces its own last commit with a force-push. Fetch again just
  before you push, and never force-push over it yourself.
- `index.html` holds the page and its data in one file. The refresh rewrites the data block between the MOCK-DATA
  markers, so a hand edit inside that block is lost.

## Where things are

- `data/league-2627.json`: teams, draft, trades, add/drops and injuries, kept by hand. Yahoo is the system of record.
- `cache/box2627/`: one file a night of real NHL lines. Never edit these by hand.
- `build/nhl_boxscores.py` gets the lines. `build/live_2627.py` puts them in the page; `--dry` writes nothing.
- `.github/workflows/refresh.yml`: the backup refresh. Run it by hand, only when the PC is off.

## Rules

- For a trade or an add/drop, change `data/league-2627.json` only, and give the date the points start.
- After a push, open the live site and check the change is there.
- This repository is public. No emails, passwords, keys or private details.
