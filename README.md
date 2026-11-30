# Sunday 29 November 2026 — The World in One Day

[![make.fun](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/akbare12/news-29-b14/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/akbare12/news-29-b14/reward.svg)](https://make.fun/bounty/news-image-20261129)

One image summing up the world news of Sunday 29 November 2026: 43 stories
across 12 regions, 13 drawn scenes, a vertical UTC timeline rail down the
left edge, and a map of where it happened.

Spain's right wins 186 of 350 seats and Sánchez concedes; Iran claims 3
tankers hit mines in Hormuz (unverified); Zelensky offers a ceasefire on
the current front line. Also inside: Shenzhou-23 lands, the Swiss arms
referendum, the Gaza stabilisation force, 2,027 arrivals in Crete, Italy's
4th straight Davis Cup, and 30 more stories, each with its source.

`draw.py` (Pillow, build time only) renders `entry.png` at 1024×1024.
`main.py` is standard library only: it copies `entry.png` to
`$MAKEFUN_OUTPUT_DIR/entry.png`, so the grader runs it with no network
and no installed packages. Run the build with `python3 draw.py`, then
`MAKEFUN_OUTPUT_DIR=out python3 main.py` to check the copy.
