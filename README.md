# eink-planner

🇺🇸 **English** · 🇧🇷 [Português](README.pt-BR.md) · 🇪🇸 [Español](README.es.md)

A generator for lightweight, **fully hyperlinked annual planner PDFs**. It works on e-ink readers
(reMarkable, Kindle Scribe, Boox, Supernote) and on tablets (iPad with GoodNotes, Notability or
Noteshelf; Android tablets with Samsung Notes, Xodo, …). It also works anywhere else that can
open a PDF.

It produces a single self-contained `.pdf` that you navigate entirely by tapping:
year → month → week → day, plus per-day notes and meeting pages. Everything is drawn as
**pure vector** with the built-in PDF fonts, so a full year (~1,600 pages) is only a few MB
and stays crisp at any zoom.

| Index | Month | Week | Day |
|---|---|---|---|
| ![index](assets/index.png) | ![month](assets/month.png) | ![week](assets/week.png) | ![day](assets/day.png) |
| **Notes** | **Meeting** | **Week check-in** | **Variants** |
| ![notes](assets/notes.png) | ![meeting](assets/meeting.png) | ![checkin](assets/checkin.png) | ![pt](assets/variant-pt-month-holidays.png) ![es](assets/variant-es-ipad-dots-hours.png) |

## Features

- **Interface or command line**: `./run.sh ui` opens a form in your browser; `eink-planner` does the same from the terminal. Both set up their own venv.
- **3 languages**: English, Portuguese and Spanish (`--lang en|pt|es`). Month and weekday names,
  every label, date formats and bookmarks are translated.
- **Public holidays** for ~150 countries and their states/provinces (`--holidays BR`, `BR-SP`,
  `PT`, `ES-MD`, `US-CA`, …). They are marked on the index, month, week and day pages, in the
  planner's language.
- **Layouts**: page sizes for e-ink and tablets, Monday or Sunday week start, how many pages per
  day, ruled / dot grid / grid writing areas, an optional hourly schedule, and a left-handed mode.
- **Focus edition** (`--edition focus`): for people who tend to drop planners, ADHD included.
  It has a Top-3 day page, a restart page and a blame-free weekly review, based on research. See [below](#focus-edition).
- **Week-centric swipe flow**: `Week planner → [Day → Notes → Meeting 1 → Meeting 2] ×7 → Week check-in → next week`.
- **Tap-to-navigate everywhere**:
  - Month grids link to days and weeks.
  - A 7-day strip jumps between days of the current week.
  - A tab bar links each day's pages.
  - Month tabs (JAN–DEC) and a ☰ home button sit on every page.
- **PDF bookmark tree** for the reader's navigation panel.
- **Small and fast**: about 1 minute and about 4 MB for a full year with every page type.

## Focus edition

Many people start a planner with enthusiasm and drop it within weeks, especially people with
ADHD. The Focus edition is designed for the person **coming back after days away**:

- **How I'll use this planner:** a page you fill in once. It sets the habit after which you open
  the planner, a phone alarm, and what you'll do when you stop.
- **Restart:** linked from every page (the circular arrow at the top). It says don't fill in the
  past, go to today, and write one thing.
- **A day page with fewer tasks:**
  - Top 3, with line 1 marked "if the day is hard, just this one";
  - a first tiny step, and when/where to start;
  - an hourly schedule;
  - estimated vs. real minutes;
  - a parking lot for distractions.
- **Weekly review:** "I used the planner on __ of 7 days (any number counts)", with no streaks.
  It also has a plan for the week's obstacle and one thing to drop.

```bash
./run.sh --edition focus --holidays US
```

| How I'll use it | Restart | Day | Check-in |
|---|---|---|---|
| ![setup](assets/focus-setup.png) | ![restart](assets/focus-restart.png) | ![day](assets/focus-day.png) | ![check-in](assets/focus-checkin.png) |

**Each element is mapped to its source,** from CBT trials for adults with ADHD to research on
habits and fresh starts; a few are marked as design choices. The sources, the evidence level of
each element and the limitations are in [docs/focus.md](docs/focus.md). The edition is *informed by* research: it has not been tested as a
planner and it is **not a treatment**.

## Quick start

You need [Python](https://www.python.org/downloads/) 3.10 or newer. Download or clone this
repository, open a terminal in its folder and pick one of the options below. The first run
creates a private Python environment (`.venv`) and installs everything there, which takes
about a minute. Your system Python is left untouched.

### Option 1: the interface (easiest)

```bash
./run.sh ui          # Windows: run.bat ui
```

Your browser opens a form where you choose the year, language, device, layout and holidays.
A **live preview** next to it redraws the page you're looking at (index, month, week, day…) as
you change options, without building the whole PDF. Click it to enlarge it, and pick a date to
see a specific day. When it looks right, click **Generate PDF** and download the file. The form also shows the equivalent command line.
It runs only on your computer; press `Ctrl+C` in the terminal to stop it.

![interface](assets/ui.png)

### Option 2: the command line

```bash
./run.sh --year 2027 --lang pt --holidays BR     # Windows: run.bat --year 2027 --lang pt --holidays BR
./run.sh --help                                  # every option
```

### Option 3: manage the venv yourself

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .
eink-planner --year 2027          # command line
eink-planner-ui                   # interface
```

`eink-planner …` and `python -m planner …` also still work inside the venv.

The command writes `planner-2027-en.pdf` (or the name you give with `-o`). Copy it to your device:
- **reMarkable**: use the desktop app or my.remarkable.com.
- **Kindle Scribe**: use Send to Kindle, and keep the PDF as is (do not convert it).
- **Boox**: use the Boox app or a USB cable.
- **iPad**: open it in GoodNotes, Notability or Noteshelf and import it as a PDF. Links work there.
- **Android**: open it with any PDF annotation app.

If you leave out `--year`, it builds the current year, or the next year from October onward.

## Examples

Inside the venv use `eink-planner`; without activating it, use `./run.sh` (or `run.bat`) instead.

```bash
# Portuguese, Brazilian national holidays
eink-planner --year 2027 --lang pt --holidays BR

# Spanish, Madrid holidays, sized for an iPad, Sunday start
eink-planner --year 2027 --lang es --holidays ES-MD --size ipad --week-start sun

# reMarkable / Kindle Scribe, only Day + Notes pages, dot grid, hourly schedule 7am–9pm
eink-planner --size eink --day-pages standard --style dots --hours 7-21

# Left-handed, US holidays (federal + California), custom file name
eink-planner --holidays US-CA --left-handed -o my-planner.pdf

# Daily Bible devotional (verse on day page + guided weekly study page)
eink-planner --lang pt --reading bible-devotional --reading-style guided

# Continuous Bible reading (NT + Psalms + Proverbs) with a dedicated daily page
eink-planner --reading bible-continuous --reading-mode page

# Daily & weekly Stoic meditations (Marcus Aurelius, Seneca, Epictetus)
eink-planner --reading stoic --reading-style guided

# Quick look without building the PDF: PNGs of some page types (about 1 second)
eink-planner --lang pt --holidays BR --size ipad --preview day,month,week -o preview/
```

## Options

| Option | Values | Default |
|---|---|---|
| `--year` | e.g. `2027` | current year (next year from October) |
| `--lang` | `en`, `pt`, `es` | `en` |
| `--edition` | `classic`, `focus` (see [Focus edition](#focus-edition)) | `classic` |
| `--holidays` | country codes, optional `-SUBDIVISION`, comma-separated: `BR`, `BR-SP`, `PT`, `ES-MD`, `US-CA`, `BR,US` | none |
| `--holiday-categories` | e.g. `public`, `public,optional` | `public` |
| `--size` | `letter`, `a4`, `eink`, `ipad`, `ipad-mini`, `android`, or `WIDTHxHEIGHT` in points | `letter` |
| `--week-start` | `mon` (ISO week numbers), `sun` (the week with Jan 1 is week 1) | `mon` |
| `--day-pages` | `full` (day, notes, 2 meetings) · `standard` (day, notes) · `minimal` (day) · or a list like `day,meeting,reading` | `full` (focus: `minimal`) |
| `--style` | `ruled`, `dots`, `grid` | `ruled` |
| `--hours` | e.g. `7-21`: the day page gets an hourly schedule; `off` turns it off | off (free "plan" column); focus: `8-20` |
| `--left-handed` | put the month tabs on the left edge | off |
| `--reading` | `off`, `bible-devotional` (curated verses), `bible-continuous` (NT + Psalms + Proverbs), `stoic` (Marcus Aurelius, Seneca, Epictetus) | `off` |
| `--reading-mode` | `compact` (verse on day page + weekly study page), `page` (full daily reading page + weekly page), `weekly` (weekly page only) | `compact` |
| `--reading-style` | `minimal` (open reflection space), `guided` (3 themed reflection prompts) | `minimal` |
| `-o`, `--output` | output file (with `--preview`: output folder) | `planner-YEAR-LANG.pdf` (`preview/`) |
| `--preview` | render page types to PNG instead of the PDF: `index`, `month`, `week`, `day`, `notes`, `meeting`, `reading`, `checkin`, `reading_week`, `setup` and `restart` (focus), a list, or `all` | off |
| `--preview-date` | date shown in month/week/day previews, e.g. `2027-04-21` | first holiday, else the 2nd week |

### Page sizes

The tablet presets match the screen's aspect ratio, so the page fills the display with no bars.

| `--size` | Points | Good for |
|---|---|---|
| `letter` | 612 × 792 | printing (US), generic |
| `a4` | 595 × 842 | printing (rest of the world) |
| `eink` | 612 × 816 (3:4) | reMarkable 2 / Paper Pro, Kindle Scribe, Boox Note Air, Supernote, iPad Pro 12.9" |
| `ipad` | 612 × 880 | iPad (10th gen), iPad Air, iPad Pro 11" |
| `ipad-mini` | 612 × 932 | iPad mini |
| `android` | 612 × 979 (16:10) | Galaxy Tab S and most Android tablets |

### Holidays

Holidays come from the [`holidays`](https://pypi.org/project/holidays/) package. It is installed
automatically. Use
[ISO 3166 codes](https://en.wikipedia.org/wiki/ISO_3166-1_alpha-2), optionally followed by a
state or province: `BR-SP`, `BR-RJ`, `ES-CT`, `US-NY`, `PT-11`, ….

Names appear in the planner language whenever the country provides a translation. Otherwise
they appear in English or in the country's own language. Some countries also have extra
categories. In Brazil, `--holiday-categories public,optional` adds Carnaval, Ash Wednesday,
Corpus Christi and a few others.

## How it's structured

| Section | Pages |
|---|---|
| Index (year at a glance + holiday list) | 1 |
| Month calendars | 12 |
| Per week | 1 week planner + (day pages × each day) + 1 check-in |

The weeks cover the whole year, including partial weeks at both ends. With `--week-start mon`,
weeks use ISO numbers: in 2027, Jan 1–3 fall in week 53 of 2026.

```
run.sh / run.bat        one-step launchers (create .venv on first run)
pyproject.toml          package metadata, dependencies, `eink-planner` commands
build_planner.py        compatibility shim for the command line
planner/cli.py          command line (eink-planner)
planner/ui.py, ui.html  local web interface (eink-planner-ui); runs the command line
planner/config.py       options, page-size and day-page presets
planner/i18n.py         translations and date formats (EN / PT / ES)
planner/holidays_src.py holidays lookup
planner/weeks.py        weeks, week numbers, page order
planner/draw.py         drawing primitives, navigation tabs, writing styles
planner/pages.py        one renderer per page type
tests/                  pytest suite
scripts/render.py       renders pages to PNG (sample set, a date, or page numbers)
scripts/compare.py      before/after comparison of two PDFs (pages, links, pixels)
scripts/screenshots.py  regenerates the images above
AGENTS.md               guide for coding agents (CLAUDE.md points to it)
```

## Customizing

- **Add a language**: copy one block in `planner/i18n.py`, translate it, and add the language
  code to `LANGS`. Drawn text must stay within Latin-1 (the built-in PDF fonts can't render
  other characters). `pytest` checks this for you.
- **Change a page**: the renderers in `planner/pages.py` are small standalone functions. Links
  are resolved by page order, so you never manage page numbers by hand.
- **Colors and margins**: see the constants at the top of `planner/draw.py`.

## Working with a coding agent

The repository includes [`AGENTS.md`](AGENTS.md), a guide for coding agents such as Claude Code,
Codex, Cursor, GitHub Copilot or Gemini CLI. It explains how to set up the venv, run the
generator, look at the generated pages, test, and the rules that keep the PDF correct. Most
agents read it automatically (Claude Code through `CLAUDE.md`).

Open a terminal in the project folder, start your agent and describe what you want in plain
words, in any language. For example:

- "Generate my 2027 planner in Portuguese with São Paulo holidays, sized for an iPad."
- "Add a habit-tracker page after each day's notes page."
- "Add French as a fourth language."
- "Show the ISO week number on every day page."

`AGENTS.md` tells the agent to:
- build a test PDF;
- render the pages it changed and look at them;
- compare against the previous version with `scripts/compare.py`;
- run the tests.

Ask it to show you the rendered pages before you accept a change.

## Development

```bash
pip install -e ".[dev]"
pytest                        # ~2 min: calendar checks 2020–2040, CLI, interface, 5 full builds
```

Generated PDFs are git-ignored. Build them locally or attach them to a GitHub release.

## Disclaimer

This project is an **independent, original implementation** of a common planner layout
(month / week / day / meeting). It is **not affiliated with, endorsed by, or derived from
any commercial planner product or brand**. No third-party planner files are included in
this repository.

## License

[MIT](LICENSE) © 2026 Leandro Oricchio
