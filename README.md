[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/stfu-onad/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/rank.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/stfu-onad/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/reward.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)

# The World Today — Monday 7 December 2026

A deterministic Python program that draws one newspaper front page
(1024×1024 PNG) summing up Monday 7 December 2026's world news:
a lead story, four regional stories, and a sport + science strip —
each with a short headline, a sentence or two of sourced fact, and a
small drawn scene. Early edition (v1), built from news reported on
the morning of 7 December 2026 in Asia.

## Stories on the page

- **Lead — Hamas military chief killed in Gaza strike** (BBC News)
- **Eight hostages killed at Pakistan mine** — Reko Diq, Balochistan (BBC News)
- **Fort Hood shooter executed by firing squad** (BBC News)
- **Schumer to retire in 2028 after 50 years** (The New York Times)
- **Five tankers on fire in Strait of Hormuz** (Iran Revolutionary Guards)
- **Hadjar takes maiden F1 pole** (Reuters)
- **Gaia maps two billion stars** (ESA)

## Run it

```sh
python3 main.py   # writes /output/entry.png (1024x1024, < 1 MiB)
```

Deterministic: two runs produce byte-identical PNGs. Needs only
Python 3 standard library — no Pillow, no fonts from disk, no
network, no clock. The PNG encoder, canvas, drawing primitives and
the 5x7 bitmap font are all implemented in `main.py` (v2 rewrite:
the v1 used Pillow, which the grader sandbox does not have).
