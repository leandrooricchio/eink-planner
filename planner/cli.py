"""Command line interface:  eink-planner [options]   (or: python -m planner [options])

Build a lightweight, fully hyperlinked annual planner PDF for e-ink readers and tablets
(reMarkable, Kindle Scribe, Boox, Supernote, iPad, Android tablets, ...).

Structure:  Index -> 12 month calendars -> for each week:
  Week planner -> for each day [ Day -> Notes -> Meeting 1 -> Meeting 2 ] -> Week check-in.
"""
import argparse
import os
import sys

from . import Config, build
from .config import (DAY_PAGE_PRESETS, EDITION_DEFAULTS, EDITIONS, READING_MODES, READING_PLANS,
                     READING_STYLES, SIZES, STYLES, WEEK_STARTS,
                     default_year, parse_day_pages, parse_hours, parse_size)
from .i18n import LANGS

EXAMPLES = """examples:
  eink-planner                                   current/next year, English, US Letter
  eink-planner --year 2027 --lang pt --holidays BR
  eink-planner --lang es --holidays ES-MD --size ipad --week-start sun
  eink-planner --size eink --day-pages standard --style dots --hours 7-21
  eink-planner --edition focus --lang pt          Focus edition (for people who tend to drop planners)
  eink-planner --lang pt --reading bible-devotional --reading-style guided   daily verse + weekly study
  eink-planner --lang pt --holidays BR --preview day,month -o /tmp/pv   quick PNG preview, no PDF
  eink-planner-ui                                open the graphical interface in your browser
"""


def _arg(fn):
    def conv(s):
        try:
            return fn(s)
        except ValueError as e:
            raise argparse.ArgumentTypeError(str(e))
    conv.__name__ = fn.__name__.replace("parse_", "")
    return conv


def make_parser(parser_class=argparse.ArgumentParser):
    ap = parser_class(
        prog="eink-planner",
        description="Build a hyperlinked planner PDF for e-ink readers and tablets.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=EXAMPLES + "\nsizes:\n" + "\n".join(f"  {k:<10} {w:g} x {h:g} pt" for k, (w, h) in SIZES.items()),
    )
    ap.add_argument("--year", type=int, default=default_year(),
                    help="year to build (default: current year, or next year from October on)")
    ap.add_argument("--lang", choices=LANGS, default="en",
                    help="language: en (English), pt (Português), es (Español). Default: en")
    ap.add_argument("--holidays", default="", metavar="CC[-SUB],...",
                    help="mark public holidays, e.g. BR, BR-SP, PT, ES-MD, US-CA, 'BR,US'")
    ap.add_argument("--holiday-categories", default="public", metavar="CAT,...",
                    help="holiday categories, e.g. 'public,optional' (BR optional adds Carnaval, "
                         "Corpus Christi, ...). Default: public")
    ap.add_argument("--edition", choices=EDITIONS, default="classic",
                    help="classic, or focus: setup + restart pages, Top-3 day page, blame-free weekly "
                         "review; defaults to --day-pages minimal --hours 8-20 (see docs/focus.md)")
    ap.add_argument("--size", type=_arg(parse_size), default=SIZES["letter"],
                    help=f"page size: {', '.join(SIZES)} or WIDTHxHEIGHT in points. Default: letter")
    ap.add_argument("--week-start", choices=list(WEEK_STARTS), default="mon",
                    help="first day of the week. mon = ISO week numbers; sun = week with Jan 1 is week 1")
    presets = ", ".join(f"{k} ({'+'.join(v)})" for k, v in DAY_PAGE_PRESETS.items())
    ap.add_argument("--day-pages", type=_arg(parse_day_pages), default=None,
                    help=f"pages per day: {presets}, or a custom list like 'day,meeting'. "
                         "Default: full (focus edition: minimal)")
    ap.add_argument("--style", choices=STYLES, default="ruled", help="writing areas. Default: ruled")
    ap.add_argument("--hours", type=_arg(parse_hours), default=None, metavar="START-END",
                    help="turn the day plan column into an hourly schedule, e.g. 7-21 "
                         "(focus edition default: 8-20; 'off' turns it off)")
    ap.add_argument("--left-handed", action="store_true", help="put the month tabs on the left edge")
    rd = ap.add_argument_group("daily & weekly readings (optional)")
    rd.add_argument("--reading", choices=("off",) + READING_PLANS, default="off",
                    help="add a daily/weekly reading plan: bible-devotional (curated verses), "
                         "bible-continuous (NT + Psalms + Proverbs), or stoic. Default: off")
    rd.add_argument("--reading-mode", choices=READING_MODES, default="compact",
                    help="where readings appear: compact (short quote on day + weekly page), "
                         "page (full daily reading page + weekly page), or weekly (weekly page only). Default: compact")
    rd.add_argument("--reading-style", choices=READING_STYLES, default="minimal",
                    help="reflection layout on reading pages: minimal (open space) or guided (3 prompts). Default: minimal")
    ap.add_argument("-o", "--output", default=None, help="output file (default: planner-YEAR-LANG.pdf)")
    pv = ap.add_argument_group("preview (render single pages to PNG instead of building the PDF; ~1 s)")
    pv.add_argument("--preview", metavar="KINDS",
                    help="page types to render: index, month, week, day, notes, meeting, reading, "
                         "checkin, reading_week, setup, restart (focus edition), "
                         "a comma list, or 'all'. -o is then the output folder (default: preview/)")
    pv.add_argument("--preview-date", type=_arg(_parse_date), metavar="YYYY-MM-DD",
                    help="date shown by month/week/day previews (default: first holiday from the "
                         "2nd week on, else the 2nd week)")
    pv.add_argument("--preview-dpi", type=int, default=110, help="PNG resolution. Default: 110")
    ap.add_argument("--progress", choices=("auto", "bar", "plain", "none"), default="auto",
                    help="progress output on stderr. auto = bar on a terminal, none otherwise")
    return ap


def _reporter(mode):
    if mode == "auto":
        mode = "bar" if sys.stderr.isatty() else "none"
    if mode == "none":
        return None
    last = [-1]

    def report(done, total):
        pct = done * 100 // total
        if pct == last[0]:
            return
        last[0] = pct
        if mode == "plain":
            print(f"progress: {pct}%", file=sys.stderr, flush=True)
        else:
            n = pct // 4
            end = "\n" if done == total else ""
            print(f"\r[{'#' * n}{'.' * (25 - n)}] {pct:3d}%  page {done}/{total}", end=end,
                  file=sys.stderr, flush=True)
    return report


def _parse_date(s):
    from datetime import date
    return date.fromisoformat(s)


def run_preview(a, cfg, ap):
    from pathlib import Path

    from .preview import KINDS, render_preview
    kinds = None if a.preview.strip() == "all" else [k.strip() for k in a.preview.split(",") if k.strip()]
    bad = [k for k in kinds or [] if k not in KINDS]
    if bad:
        ap.error(f"--preview: unknown page type(s) {bad}; choose from {', '.join(KINDS)} or all")
    try:
        when, pngs = render_preview(cfg, kinds, a.preview_date, a.preview_dpi)
    except ValueError as e:
        ap.error(str(e))
    out = Path(a.output or "preview")
    out.mkdir(parents=True, exist_ok=True)
    print(f"preview date: {when.isoformat()}")
    for kind, data in pngs.items():
        path = out / f"{kind}.png"
        path.write_bytes(data)
        print(path)
    return 0


def config_from_args(a):
    dflt = EDITION_DEFAULTS[a.edition]
    return Config(
        year=a.year, lang=a.lang, size=a.size, week_start=WEEK_STARTS[a.week_start],
        day_pages=a.day_pages if a.day_pages is not None else dflt["day_pages"],
        style=a.style, hours=a.hours if a.hours is not None else dflt["hours"],
        left_handed=a.left_handed, edition=a.edition,
        holidays=tuple(x.strip() for x in a.holidays.split(",") if x.strip()),
        holiday_categories=tuple(x.strip() for x in a.holiday_categories.split(",") if x.strip()),
        reading=None if a.reading == "off" else a.reading,
        reading_style=a.reading_style, reading_mode=a.reading_mode,
        output=a.output,
    )


def main(argv=None):
    ap = make_parser()
    a = ap.parse_args(argv)
    try:
        cfg = config_from_args(a)
    except ValueError as e:
        ap.error(str(e))
    if a.preview:
        return run_preview(a, cfg, ap)
    out, st = build(cfg, progress=_reporter(a.progress))
    print(f"pages: {st['pages']}  weeks: {st['weeks']}  toc: {st['toc']}  holidays: {st['holidays']}")
    print(f"saved {out}  {os.path.getsize(out) / 1024:.0f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
