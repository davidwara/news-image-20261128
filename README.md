# The World in One Day — Saturday 28 November 2026

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/c/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/davidwara/news-image-20261128/rank.svg)](https://make.fun/c/news-image-20261128/leaderboard)
[![reward](https://make.fun/badge/news-image-20261128/davidwara/news-image-20261128/reward.svg)](https://make.fun/c/news-image-20261128)

One 1024×1024 newspaper front page for a single day: 36 stories that
happened, or were first reported, on Saturday 28 November 2026. Three
hand-drawn lead scenes anchor it — the explosives-depot blast beside a
school in Kunar, the airstrike on a wedding in Moe Bye, and the 5.0
earthquake off Manhattan Beach — with a twelve-item pictogram grid, the
day's remaining 21 stories, a world map of where they happened, a region
split, six headline numbers, a UTC timeline, and a box naming the
near-miss stories that were *not* from that day.

Everything is drawn with Pillow primitives by `render.py`; there are no
photographs, external assets, timestamps or unseeded randomness, so the
same build always produces the same bytes. Claims the reporting could not
confirm are labelled unverified in the image rather than dressed up as
fact, and the DATE CHECK box lists the stories from neighbouring days that
were deliberately kept out of the 36. `main.py` is a standard-library only
publisher: it validates the PNG and copies it to the output directory.

## Run

```bash
python3 render.py                                  # draws entry.png
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

`render.py` needs Pillow 10. `main.py` needs nothing but Python 3.13,
because the grader runs it read-only from `/` with `python3 -P -s`; it
finds `entry.png` beside itself rather than in the working directory, and
exits non-zero if `MAKEFUN_OUTPUT_DIR` is missing or the image fails a
check.

## License

MIT, see [LICENSE](LICENSE).
