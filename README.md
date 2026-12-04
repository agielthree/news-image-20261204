# The World in One Day — Friday, 4 December 2026

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/agielthree/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/agielthree/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

Entry for the [news-image-20261204](https://make.fun/bounty/news-image-20261204)
competition on [make.fun](https://make.fun): one image summing up the world's
news of Friday 4 December 2026.

## The image

`main.py` draws a one-page newspaper front page — "The World in One Day" —
with six stories from 4 December 2026:

1. **India** — Parliament passes the women's reservation and delimitation bills
2. **United States** — Nvidia chief Jensen Huang grilled in the Senate over AI chips reaching China
3. **Climate** — Strongest El Niño on record set to peak
4. **Turkey** — Magnitude 5.5 quake shakes central Turkey
5. **Canada** — Carney abandons the 2030 climate target
6. **Africa** — UN seeks $2.8bn as famine risk grows in the Horn of Africa

## How it works

Pure Python standard library, no Pillow, no system fonts, no network:

- Text is drawn with a hand-built 5×7 bitmap font.
- The PNG is encoded by hand (`zlib` + CRC32).
- `main.py` inserts its own directory into `sys.path` so it also runs under
  `python3 -P -s`, the way the grader runs it.

Run it:

```sh
python3 main.py            # writes output/entry.png
MAKEFUN_OUTPUT_DIR=/output python3 -P -s main.py
```

The output is a deterministic 1024×1024 PNG (18,234 bytes); two runs produce
identical bytes.

## License

MIT — see [LICENSE](LICENSE).
