# AGENTS.md

Instructions for coding agents (Claude Code, Codex, Cursor, Copilot, …) and for humans working
on this repository. Read this before changing code.

**What this is:** a Python generator for hyperlinked planner PDFs for e-ink readers and tablets.
It has a command line (`eink-planner`) and a local web interface (`eink-planner-ui`) that runs
that command line. Languages: EN/PT/ES. Holidays come from the `holidays` package. Rendering
uses PyMuPDF (`import pymupdf`).

## Contributing & Git Workflow

Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a PR.

- **Never commit or push directly to `main`.** Always create a branch (`feat/...`, `fix/...`, `docs/...`) and open a Pull Request targeting `main`.
- Fill out the checklist in [.github/pull_request_template.md](.github/pull_request_template.md).
- Every PR runs [.github/workflows/ci.yml](.github/workflows/ci.yml) (`pytest` on Python 3.10 and 3.12); wait for green CI before merging.
- Keep all bundled content compatible with the repository's **MIT** license (Public Domain, CC0, CC BY non-SA, or original MIT work). Never commit copyrighted texts or copyleft (CC-BY-SA/GPL) material.

## Setup

Always use the project venv. Never install into the system Python.

```bash
./run.sh --help                                   # creates .venv and installs on first run
.venv/bin/python -m pip install -e ".[dev]"       # adds pytest (run once)
```

If you prefer doing it by hand: `python3 -m venv .venv && .venv/bin/python -m pip install -e ".[dev]"`.
Call tools by their venv path (`.venv/bin/python`, `.venv/bin/eink-planner`) so that nothing
depends on an activated shell.

**Python ≥ 3.10.** Keep the code compatible with 3.10. In particular, don't nest the same
quote character inside f-strings (`f"{', '.join(x)}"` is fine, `f'{'+'.join(x)}'` is a
SyntaxError before 3.12).

## Run

```bash
.venv/bin/eink-planner --year 2027 --lang pt --holidays BR -o /tmp/p.pdf     # full year: ~50 s, 1,579 pages
.venv/bin/eink-planner --year 2027 --day-pages minimal -o /tmp/p.pdf         # ~15 s: use this while iterating
.venv/bin/eink-planner --help                                                # every option
```

`python -m planner …` and `python build_planner.py …` are equivalent to `eink-planner`.
Write test PDFs outside the repo (e.g. `/tmp`). `*.pdf` is git-ignored, so never commit PDFs.

**Look at what you changed.** The output is visual, so render pages and read the PNGs.
The fastest way, with no PDF build, takes about 1 s:

```bash
.venv/bin/eink-planner --year 2027 --lang pt --holidays BR --preview all -o /tmp/pv    # /tmp/pv/<kind>.png
.venv/bin/eink-planner --preview day,month --preview-date 2027-04-21 --size ipad -o /tmp/pv
```

`--preview` draws single pages with the same renderers as the PDF (only links are left out).
The kinds are index, month, week, day, notes, meeting, reading, checkin and reading_week, plus
setup and restart in the focus edition (`--edition focus`). To inspect a PDF you
actually built:

```bash
.venv/bin/python scripts/render.py /tmp/p.pdf                   # one page of each type
.venv/bin/python scripts/render.py /tmp/p.pdf --day 2027-04-21  # every page of one date
.venv/bin/python scripts/render.py /tmp/p.pdf --pages 0 3       # specific pages (0-based)
```

**Web interface.** Run it in the background without opening a browser:

```bash
.venv/bin/eink-planner-ui --no-browser --port 8765
curl -s localhost:8765/api/meta | head -c 300
curl -s -H 'Content-Type: application/json' -d '{"year":2027,"lang":"pt","holidays":["BR-SP"]}' \
     localhost:8765/api/command                                   # {"command": "eink-planner ..."}
```

API endpoints:
- `GET /`: the form
- `GET /api/meta`: countries, states and holiday categories
- `POST /api/command`: validates and returns the equivalent command line
- `POST /api/preview`: the form fields plus `kind` and `date`; returns a PNG via `eink-planner --preview`,
  with an in-memory cache
- `POST /api/build`: returns `{job}`
- `GET /api/jobs/<id>`: state and progress
- `GET /download/<id>`: the PDF

POSTs must be `Content-Type: application/json`, and the Host must be `127.0.0.1` or `localhost`.

`planner/ui.html` is read on every request, so reloading the page is enough after editing it.
Changes to `planner/ui.py` need a server restart. To check the page in a browser, a headless
Chromium works: `chromium --headless=new --screenshot=/tmp/ui.png --window-size=1100,1000 "http://127.0.0.1:8765/?ui=pt"`.
`?ui=en|pt|es` forces the interface language.

## Test

```bash
.venv/bin/python -m pytest -m "not slow"     # ~1 s: calendar logic, config, i18n, CLI, web API
.venv/bin/python -m pytest                   # ~2 min: adds 5 full PDF builds. Run before you finish.
```

## Code map

| File | Responsibility |
|---|---|
| `planner/config.py` | `Config` dataclass; presets `SIZES`, `DAY_PAGE_PRESETS`, `STYLES`, `WEEK_STARTS`; `parse_*` validators; `default_year()` |
| `planner/i18n.py` | `_DATA` strings per language, `Locale` (date formats, weekday rotation), `safe_text()`, `check_all_locales()` |
| `planner/weeks.py` | `Calendar`: the week list, week numbers, the **page order** and `pno(item)` → page index |
| `planner/holidays_src.py` | `load_holidays()` → `{date: [names]}` in the planner language |
| `planner/readings.py` | `load_readings()` → daily/weekly reading plans (`bible-devotional`, `bible-continuous`, `stoic`) + Easter date calculation |
| `planner/data/readings/` | bundled EN/PT/ES reading JSONs + `SOURCES.md` (MIT-compatible licenses) |
| `planner/draw.py` | `Ctx`: page geometry (`L`, `R`, `bottom`, `sy()`), drawing primitives, writing styles, navigation chrome (month tabs, strips, tab bars) |
| `planner/pages.py` | one `render_*` function per page type; `RENDERERS` maps item kind → renderer; `renderers_for(cfg)` swaps in the focus-edition renderers |
| `planner/preview.py` | `render_preview()`: single pages to PNG without building the PDF (`--preview`) |
| `planner/__init__.py` | `build_doc()`: page loop, dispatch to renderers, bookmarks (TOC), metadata; `build()` saves |
| `planner/cli.py` | argparse CLI, `config_from_args()`, progress output |
| `planner/ui.py` + `ui.html` | local web interface; every build runs the CLI in a subprocess |
| `docs/focus*.md` | the Focus edition: how to use it and the research behind every element (en/pt-BR/es) |
| `site/` | static GitHub Pages landing site (`index.html` + `previews/*.png`) |
| `CONTRIBUTING.md`, `.github/` | contribution guide, PR/Issue templates, `CODEOWNERS`, and GitHub Actions (`ci.yml`, `pages.yml`, `release-samples.yml`) |
| `tests/` | `test_build.py` (calendar, i18n, full builds), `test_ui.py` (CLI + web API) |
| `scripts/` | `render.py` (PDF → PNG), `compare.py` (before/after diff), `screenshots.py` (README images) |
| `run.sh`, `run.bat` | one-step launchers that create `.venv` |

A build works like this:
1. `Config` is turned into a `Locale`, a `Calendar` (with `order`, the list of page items) and the holidays.
2. These go into a `Ctx`.
3. For each item: `ctx.begin(page)` → `renderers_for(cfg)[item[0]](ctx, page, *item[1:])` → `ctx.end()`.
   Previews do the same for one item, on a one-page document, with `Ctx(links=False)`.
4. The TOC is built and the file is saved.

Page items are tuples:
- `('index',)`
- `('month', m)`
- `('week', i)`
- `('day', date)`
- `('notes', date)`
- `('meeting', date, k)`
- `('reading', date)`: daily reading page (when `--reading-mode page` or `reading` in `--day-pages`)
- `('checkin', i)`
- `('reading_week', i)`: weekly reading page (when `--reading` is enabled)
- `('setup',)`, `('restart',)`: focus edition only, right after the 12 months

## Rules (the non-obvious parts)

1. **Drawn text must be Latin-1.** The PDF uses the built-in base-14 fonts (Helvetica/Times,
   which is why files are tiny). They silently draw `·` for anything above U+00FF: `≡`, `–`, `’`, `→`,
   emoji. Accented letters (ç ã é ñ ¿) are fine.
   - Draw text through `ctx.text()`, which applies `safe_text()`.
   - New locale strings are checked by `check_all_locales()` in the tests.
   - Bookmark strings (`toc_*`, `doc_title`) are Unicode and may use anything.
2. **Draw only through `Ctx` primitives**: `ctx.text`, `hline`, `vline`, `box`, `circle`, `writing`,
   `tab`, …, between `begin()` and `end()`. Never call `page.draw_*` or `page.insert_text` directly.
   - All drawing on a page is batched into one PyMuPDF `Shape`. Per-call page drawing made a
     build ~3× slower.
   - Exceptions: links (`ctx.link`) and the dot pattern (`show_pdf_page`).
3. **Links point to page items, not page numbers.** Use `ctx.link(page, rect, ('day', d))`.
   - Every target must exist in `Calendar.order`, or the build fails with a `KeyError`. Example: Jan 1–3
     2027 belong to ISO week 53 of 2026; that once crashed the build.
   - Days outside the year have no pages. Draw them grey and don't link them.
4. **Layout coordinates were designed on US Letter (612×792 pt)** and must also work on taller
   pages (`a4`, `eink`, `ipad`, `ipad-mini`, `android`) and with `--left-handed`.
   - Horizontal: use `ctx.L` / `ctx.R` (content bounds) and `ctx.gutter`, never `MARGIN` or the
     page width. The month-tab column switches sides.
   - Vertical: top-anchored blocks keep fixed y. Areas that reach the bottom end at `ctx.bottom`
     or scale with `ctx.sy(y, top)`, which returns `y` unchanged on Letter.
   - **The default Letter output must not move unless you mean it to** (see "Verify" below).
5. **Text must fit in every language.** PT/ES labels are ~30% longer than EN. Use
   `fit()` (shrink), `truncate()` or `wrap()` from `draw.py`, and check renders in en, pt and es.
6. **Weeks:**
   - `--week-start mon` uses ISO week numbers. `sun` numbers the week that contains Jan 1 as week 1.
   - The week list includes the partial weeks at both ends of the year.
   - `Calendar.primary_month()` clamps into the year.
7. **A new user-facing option touches all of these:**
   - `config.py`: a `Config` field, plus a `parse_*` function if it needs one.
   - `cli.py`: the argument and `config_from_args`.
   - `ui.py`: `build_argv()`, with an allowlist or regex for every value; never pass anything to a shell.
   - `ui.html`: the form control, `payload()`, and UI strings in `T.en`/`T.pt`/`T.es`.
   - Tests and **all three READMEs**.

   The interface must keep running the CLI as a subprocess, for builds and for previews
   (`--preview`). Don't call `build()` or `render_preview()` from `ui.py`.
8. **Translations:**
   - Planner strings live in `_DATA` in `i18n.py`. Add every new key to `en`, `pt` **and** `es`.
   - Interface strings live in the `T` object in `ui.html`.
9. **Docs come in three languages:** `README.md`, `README.pt-BR.md` and `README.es.md` have the
   same sections. Update all three. If you can't translate well, leave a clearly marked English
   paragraph instead of skipping the file.
10. **Web UI safety stays as is:** it binds to 127.0.0.1, checks the Host header, accepts JSON-only
    POSTs, and passes arguments as a list (no shell).
11. **Editions.** `--edition classic` is the original planner and its output must not change
    when you work on the focus edition; prove it with `compare.py`. The focus edition:
    - swaps the `day` and `checkin` renderers (`render_day_focus`, `render_checkin_focus`);
    - adds `setup` and `restart` pages after the months, so the index + 12 months stay pages 0–12
      (the scripts rely on that);
    - adds a restart button in `Ctx.chrome()`;
    - defaults to `--day-pages minimal --hours 8-20` (`EDITION_DEFAULTS` in `config.py`;
      `ui.py` leaves an edition's defaults out of the command line).

    Every focus element is mapped to its source and evidence level (or marked as a design
    choice) in `docs/focus*.md`. If you add, change or remove one,
    update the table there in all three languages, keep the wording "informed by", never
    "validated", and don't add streaks or "missed" markers (see the docs for why).
12. Don't commit `.venv/`, PDFs or `*.egg-info`. Regenerate the README images only when the look changes:
    `.venv/bin/eink-planner --year 2027 --holidays US -o /tmp/p.pdf && .venv/bin/python scripts/screenshots.py /tmp/p.pdf`.
    Focus-edition images: `.venv/bin/python scripts/screenshots.py --focus`.

## Verify a change

**Refactors and non-visual changes must produce identical PDFs.** Build the same PDF before and
after your change, then compare:

```bash
REPO=$PWD; BASE=$(mktemp -d)/base
git worktree add -q "$BASE" HEAD                      # last commit = "before"
(cd "$BASE" && "$REPO/.venv/bin/python" -m planner --year 2027 --day-pages minimal -o /tmp/before.pdf)
.venv/bin/python -m planner --year 2027 --day-pages minimal -o /tmp/after.pdf
.venv/bin/python scripts/compare.py /tmp/before.pdf /tmp/after.pdf --out /tmp/diffs
git worktree remove --force "$BASE"
```

When run from inside a worktree, `python -m planner` imports that worktree's code, not the
editable install. `compare.py` checks page count, size, bookmarks and the links on every page.
It also pixel-diffs ~80 sample pages, prints the pages that differ grouped by size, and exits 1
if anything differs.

**Visual changes:**
1. Run the same comparison: only the pages you meant to change may differ.
2. Look at the before/after PNGs in `--out`.
3. Render the same page in pt/es, with `--size android`, and with `--left-handed`.

Before you say you're done:
- [ ] `pytest` passes (the full run, not just `-m "not slow"`).
- [ ] You looked at rendered pages of what you changed (`--preview` is enough while iterating),
      in more than one language and size.
- [ ] `compare.py` shows no unintended differences on the default Letter/EN build.
- [ ] New strings exist in en/pt/es. New options are wired through CLI, UI and the 3 READMEs.

## Recipes

- **Change a label:** edit `_DATA` in `planner/i18n.py` for all three languages, then render.
- **Add a language:**
  1. Copy one `_DATA` block in `i18n.py` and translate it.
  2. Add the code to `LANGS`.
  3. Extend `Locale.day_title` / `long_date` / `week_range` / `toc_*` if the date grammar differs.
  4. Add `_LANG_PREFS` in `holidays_src.py`.
  5. Add a `T` block and a language button in `ui.html`.
  6. Write a README in that language and link it from the other three.
- **Add a page-size preset:** add it to `SIZES` in `config.py`. It must be portrait, with height/width ≥ 1.25.
  Add the label in `ui.html` (`T.*.sizes`) and to the size tables in the READMEs.
- **Add a per-day page type** (e.g. `habits`):
  1. Add it to `DAY_PAGE_KINDS` (`config.py`).
  2. Write `render_habits(ctx, page, d)` in `pages.py`, using `_day_header()`.
  3. Add the dispatch in `build_doc()`.
  4. Give it a tab label in `Ctx.day_tabbar()`. Today every kind other than `day`/`notes` falls
     into the meeting branch, which would crash on a kind without a number. Add i18n keys for the label.
  5. For previews, add it to `KINDS` / `available_kinds()` / `_item()` in `preview.py`, and to
     `kindsAvail()` plus a `k_<kind>` label in `ui.html`.
  6. Optionally add it to a preset.
- **Change how holidays are shown:**
  - index list: `render_index`
  - month cells: `render_month`
  - week rows: `render_week`
  - day header: `render_day`
  - day/week strips: `Ctx.daystrip` / `Ctx.weekstrip`
  - bookmarks: `build_doc`
