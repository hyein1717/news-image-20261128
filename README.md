# THE WORLD TODAY — Sat 28 Nov 2026

[![news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/c/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/hyein1717/news-image-20261128/rank.svg)](https://make.fun/c/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/hyein1717/news-image-20261128/reward.svg)](https://make.fun/c/news-image-20261128)

A one-page newspaper front page summing up the world's news of
**Saturday 28 November 2026**: 48 verified stories across 6 continents,
a UTC timeline of the day, and a date check — drawn by `render.py`
(build time only) and copied to `/output/entry.png` by `main.py`.

- **Masthead:** THE WORLD TODAY — SATURDAY 28 NOVEMBER 2026
- **Lead stories:** the Kunar school blast, Taiwan's local elections,
  and the US disabling a ship in the Gulf of Oman.
- **Sections:** Europe, Americas, Asia–Pacific, Africa & Middle East,
  Markets · Tech · Sport — every headline checked against reports
  first published on 28 November 2026 (Reuters, AP, BBC, Al Jazeera,
  The Guardian, CNBC, France 24, Yonhap, and others; see the footer
  of the image for the full source list).

## Run

```sh
python3 render.py        # build-time: renders entry.png (1024x1024, <1 MiB)
MAKEFUN_OUTPUT_DIR=out python3 main.py   # entrypoint: copies entry.png to out/
```

`main.py` is standard library only and writes only to
`MAKEFUN_OUTPUT_DIR` (default `/output`). It runs twice with
byte-identical output.
