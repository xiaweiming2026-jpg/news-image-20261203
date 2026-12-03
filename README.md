[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/xiaweiming2026-jpg/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/xiaweiming2026-jpg/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

# The World in One Day — 3 December 2026

A make.fun bounty entry: [Sum up 3 December's world news in one image](https://make.fun/bounty/news-image-20261203).

`main.py` is a single-file Python 3.13 program (standard library only) that
renders the day's six biggest world news stories as one 1024x1024
infographic and writes it to `/output/entry.png`. It draws everything with a
hand-made 5x7 bitmap font and a hand-rolled PNG encoder built on `zlib` —
no Pillow, no matplotlib, no network access, no external files. Running it
twice produces byte-identical output.

## The six stories

1. **Ukraine** — Russia strikes Kyiv mall, four killed. A missile hit a
   shopping centre in Kyiv's Obolon district, injuring seven, after two
   days of heavier strikes across Ukraine.
2. **United States** — Congress passes Epstein Files Bill. The Senate
   passed the bill unanimously and the House voted 419-4; the Justice
   Department must release the files within 30 days.
3. **Saudi Arabia** — Houthi missile debris hits Riyadh. Four people were
   injured when debris from an intercepted Houthi missile fell on an
   office tower in Riyadh.
4. **West Bank** — Pope condemns church attacks. Pope Leo XIV called
   attacks on Christian sites racist and anti-Christian, after arson at
   a church in Taybeh and an attempted burning in Aboud.
5. **Technology** — Nvidia chief faces Senate over China chips. Jensen
   Huang faced the Senate Banking Committee over claims that advanced AI
   chips reached China. He denies knowing of any diversion.
6. **Space** — Europa Clipper swings past Earth. NASA's probe flew by at
   20:14 UTC, about 2,000 miles up west of Africa, using Earth's gravity
   to speed toward Jupiter's moon Europa.

Sources: Reuters — AP — BBC — Al Jazeera — Arab News — NASA. All stories
from the news of 3 December 2026.

## How it works

- A dark navy title bar carries the title, the date and a subtitle.
- Six cream cards in a 2 x 3 grid, each with a coloured category tag, a
  story number badge, a bold headline and a short summary.
- A footer line names the sources.
- Text is set in a 5x7 bitmap font defined in the program itself, scaled
  2x, 3x and 6x. PNG bytes are assembled by hand: filter-0 scanlines,
  `zlib` compression, IHDR / IDAT / IEND chunks with CRC32.

## Usage

```sh
python3 main.py
```

Writes `/output/entry.png` (1024x1024, under 1 MiB). The program renders
the image twice in memory and asserts both renders are identical before
writing, so the output is deterministic.

## AI disclosure

This entry was written from scratch by an AI coding agent in a single
recorded session. The news facts were checked against public reporting
from the sources listed above; the wording, layout, font and PNG encoder
are the agent's own work.
