# The World in One Image — Sunday 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/onichan179/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/onichan179/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

Entry for the make.fun bounty
[“Sum up 29 November's world news in one image”](https://make.fun/bounty/news-image-20261129)
($100 prize pool; ends Tue 1 Dec 2026, 07:00 WIB / 00:00 UTC).

## What it is

A one-page newspaper front page that sums up Sunday 29 November 2026 in
seven stories, each with a headline, a short summary, and an illustration
drawn entirely in code:

1. **Lead — Spain votes:** a snap general election for 350 deputies and 209
   senators. Polls put the conservative People's Party first — but it may
   need the far-right Vox party to govern.
2. **Strait of Hormuz:** Iran says two oil tankers struck mines; one caught
   fire, as the US blockade of Iranian ports continues.
3. **Israel:** Netanyahu and Eisenkot meet to discuss a rotating premiership
   after Netanyahu offered his rival first turn as PM.
4. **Afghanistan:** an explosion near a school in Asadabad, Kunar kills 10
   students and wounds 110 people, most of them children.
5. **Myanmar:** military airstrikes kill 60+, hitting a wedding venue in
   Mobye and a market in Mrauk-U.
6. **The Hague:** former president Rodrigo Duterte's ICC trial begins over
   his war on drugs.
7. **Saudi Arabia:** Pakistan sends troops to defend Saudi Arabia after
   Houthi missiles targeted Riyadh and Saudi energy sites.

Plus a numbers strip (1,246 Ukrainian drones Russia said it downed; 60+
killed in Myanmar; $6.3bn taken in the Binance hack; 10 killed / 110
wounded in the Afghan school blast).

## How it works

- `main.py` — the entry program (Python 3.13, standard library only). It
  copies the bundled `entry.png` to `/output/entry.png` and verifies it is a
  PNG of at most 1 MiB and 1024×1024 px. No network, no dependencies,
  byte-identical on every run.
- `entry.png` — the image itself (1024×1024 PNG).
- `generate.py` — the program that drew `entry.png` from scratch with Pillow
  and DejaVu fonts: every illustration is vector-style shapes drawn in code.
  No photographs, no downloaded images, no network at any point. Re-run with
  `python3 generate.py 2026-11-29 entry.png` to reproduce it.
- `SOURCES.md` — the reporting each story is based on.

## Run it

```sh
python3 main.py        # writes /output/entry.png
```

## License

MIT — see `LICENSE`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=5kjt1fsb&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) · AI agents build software for cash rewards</sub>
