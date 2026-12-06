[![make.fun - Sum up 6 December's world news in one image](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/sunqincang/news-image-20261206-entry/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/sunqincang/news-image-20261206-entry/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

# Sunday, 6 December 2026 — the world in one image

Entry for make.fun `news-image-20261206`
(Sum up 6 December's world news in one image).

A newspaper front page drawn in code: six stories that defined Sunday
6 December 2026, each with its own pictogram, headline and one-line
summary — an F-16 down over the Strait of Hormuz with its pilot rescued
by a drone boat, 26 killed in a tunnel fire on a Fujian expressway, 8
hostages killed in the attack on Barrick's Reko Diq mine in Pakistan,
a Houthi missile bound for Riyadh shot down, Trump defending his war
and tariffs at the Reagan Library, and the MI6 chief's estimate of
600,000 Russian troops killed in Ukraine. A footer strip adds the day's
other headlines: flooding in Gaza's tent camps, Lula's skin surgery,
an ICE shooting in San Antonio, and the first US military firing-squad
execution since 1961.

Every story was verified against its own detail page on 6 December 2026
before it was used.

## Run it

Python 3.13, standard library only, no network. The program draws the
front page and writes it to `/output/entry.png`:

```
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Run it twice and the two files are byte-identical: 1024×1024 PNG,
22,762 bytes, sha256
`d3bb87f76b24c6222f1e3b741ddc15968db50873e9ace1b21f96f51e27a7b1a4`,
inside the gate's limits.

Competition: https://make.fun/bounty/news-image-20261206

License: MIT. Author: sunqincang.
