# eink-planner

A lightweight, **fully hyperlinked annual planner PDF** generator for e-ink tablets —
Kindle Scribe, reMarkable, Boox, and anything that can open a PDF.

It produces a single self-contained `.pdf` you can drop onto your device and navigate
entirely by tapping: year → month → week → day, plus per-day notes and meeting pages.
Everything is drawn as **pure vector** (no embedded fonts or images), so a full year of
~1,600 pages is only a few MB and stays crisp on e-ink.

| Index | Month | Week |
|---|---|---|
| ![index](assets/index.png) | ![month](assets/month.png) | ![week](assets/week.png) |
| **Day** | **Meeting** | **Week check-in** |
| ![day](assets/day.png) | ![meeting](assets/meeting.png) | ![checkin](assets/checkin.png) |

## Features

- **Week-centric swipe flow** — `Week planner → [Day → Notes → Meeting 1 → Meeting 2] ×7 → Week check-in → next week`.
- **All 12 month calendars up front** as a reference block, Monday-start.
- **Tap-to-navigate everywhere** — month grids link to days & weeks; a 7-day strip jumps
  between days in the current week; a shared tab bar (Week Plan · Day · Notes · Mtg 1 · Mtg 2)
  links the four per-day pages to each other; side month tabs (JAN–DEC) sit on every page.
- **PDF bookmark tree** for the reader's navigation panel.
- **Ruled writing areas**, hourless day "plan" column, focus/task/priority blocks, and a
  reflection-style weekly check-in.
- **Tiny & fast** — vector only, base-14 fonts, deflated. A full 2026 build is ~3.8 MB.

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python build_planner.py
```

This writes `planner-2026.pdf` in the current folder. Transfer it to your device and open it.

### Build a different year

Edit the year at the top of `build_planner.py`:

```python
YEAR = 2027
```

…then run `python build_planner.py` again. Dates, weekday alignment, ISO week numbers,
and all hyperlinks are computed automatically.

## How it's structured

| Section | Pages |
|---|---|
| Index (year-at-a-glance) | 1 |
| Month calendars | 12 |
| Per ISO week | 1 week planner + (4 pages × each day) + 1 check-in |

Page size is US Letter (612×792 pt). Tweak the layout constants near the top of the
script (`MARGIN`, colors, `PAGE_W/PAGE_H`) to restyle, or adjust the per-day page set in
the `order` builder.

## Customizing

The renderers are small, standalone functions — `render_index`, `render_month`,
`render_week`, `render_day`, `render_meeting`, `render_notes`, `render_checkin`. Add,
remove, or reorder page types by editing the `order` list; links resolve by page index
automatically, so you don't have to manage page numbers by hand.

## Disclaimer

This project is an **independent, original implementation** of a common planner layout
(month / week / day / meeting). It is **not affiliated with, endorsed by, or derived from
any commercial planner product or brand**. No third-party planner files are included in
this repository.

## License

[MIT](LICENSE) © 2026 Leandro Oricchio
