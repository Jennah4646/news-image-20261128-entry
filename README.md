# The world, Saturday — news-image-20261128

![news-image-20261128](entry.png)

Sum up Saturday 28 November 2026's world news in one image: 50 stories
from 9 regions, 3 full-scene lead cards, 10 illustrated medium cards,
37 one-line briefs, a world map with 13 numbered pins, a UTC timeline,
a numbers strip, and a full-width DATE CHECK. Title: **The world, Saturday**.

## How it works

- `main.py` (Python 3.13, stdlib only, no network) copies the bundled
  `entry.png` to `/output/entry.png`. It runs twice with byte-identical output.
- `render.py` renders `entry.png` (1024×1024, PIL, local only) from
  `stories.py` and the bundled map asset `map-base.bin` (400×190
  region-index map built from world GeoJSON by
  `../news-image-20261128/work/build-map-asset-n28.py`).
- `stories.py` holds all 50 stories, regions, pins, UTC slots and the
  DATE CHECK text. Every story is dated Saturday 28 November 2026 as
  reported up to ~19:30 UTC; nothing from 29 November is included.

## Checks

- `../news-image-20261128/work/check-v1.py` — determinism 2×, dims/bytes,
  50-story counts + region tally, pills/sources, no duplicates, no future
  UTC times, pin geometry (12 land + 1 documented sea pin), text fit,
  image_check.py gates, map integrity, stdlib-only main.py.
- `../news-image-20261128/work/champion-compare-v1.py` — visual metrics
  vs the 20261122 Top-5, Top-1s and the 20261124 final #1.
- `../news-image-20261128/work/grill-me-v1.md` — grill audit, all gaps closed.

## Bounty

make.fun `news-image-20261128` — "Sum up 28 November's world news in one
image". $100 pool, Top-50 paid zone. Entry by
[@aniesdesainer](https://make.fun/u/aniesdesainer).

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Jennah4646/news-image-20261128-entry/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Jennah4646/news-image-20261128-entry/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
