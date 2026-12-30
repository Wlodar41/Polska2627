# Polska Hockey Pool

The live site is this repository's `main` branch, on GitHub Pages. A push to `main` changes the site.

## Before you change anything

- The refresh (`.github/workflows/refresh.yml`) rewrites `main` every 5 minutes, day and night. It replaces its own last
  commit with a force-push. Fetch again just before you push, and never force-push over it yourself.
- Because of that, a branch cut from the refresh's own commit soon has no common history with `main`. Put a change on
  the newest `main` with `git cherry-pick`, run the tests, and push it straight away.
- `index.html` holds the page and its data in one file. The refresh rewrites the data block between the MOCK-DATA
  markers, so a hand edit inside that block is lost.

## Where things are

- `data/league-2627.json`: teams, draft, trades, add/drops and injuries, kept by hand. Yahoo is the system of record.
- `cache/box2627/`: one file a night of real NHL lines. Never edit these by hand.
- `build/nhl_boxscores.py` gets the lines. `build/live_2627.py` puts them in the page; `--dry` writes nothing.
- `.github/workflows/refresh.yml`: the refresh that keeps the site live. Something outside GitHub starts it with the
  "polska cron" token. Deleting that token stops the site's updates.
- `build/check_page.py`: the check a page passes before it goes live, and the daily check that each source is still read.
- `cache/last-season-2526.json`: who played last season. It is settled, so nothing refetches it.

## Rules

- Run `python -m unittest discover tests` after a change in `build/`. It needs no packages and no network.
- For a trade or an add/drop, change `data/league-2627.json` only, and give the date the points start.
- After a push, open the live site and check the change is there.
- This repository is public. No emails, passwords, keys or private details.
