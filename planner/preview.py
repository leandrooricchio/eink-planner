"""Fast previews: render single pages to PNG without building the whole PDF.

The pages are drawn by the same renderers as the real PDF (only the links are left out),
so a preview is exactly what the PDF page will look like.
"""
from datetime import date, timedelta

import pymupdf

from .draw import Ctx
from .holidays_src import load_holidays
from .i18n import Locale
from .pages import renderers_for
from .readings import load_readings
from .weeks import Calendar

KINDS = ("index", "month", "week", "day", "notes", "meeting", "reading",
         "checkin", "reading_week", "setup", "restart")
FOCUS_ONLY = ("setup", "restart")


def available_kinds(day_pages, edition="classic", reading=None):
    """Page types this configuration has (notes/meeting/reading depend on --day-pages,
    reading_week exists when --reading is enabled, setup/restart exist only in focus)."""
    return [k for k in KINDS
            if (k not in ("notes", "meeting", "reading") or k in day_pages)
            and (k != "reading_week" or bool(reading))
            and (k not in FOCUS_ONLY or edition == "focus")]


def default_date(cal, hol):
    """A date worth looking at: the first holiday from the 2nd week on, else the 2nd week's start."""
    start = cal.weeks[1] if cal.nweeks > 1 else date(cal.year, 1, 1)
    start = max(start, date(cal.year, 1, 1))
    later = sorted(d for d in hol if d >= start)
    return later[0] if later else start


def _item(kind, cal, d):
    wi = cal.week_index_of(d)
    if kind in ("index",) + FOCUS_ONLY:
        return (kind,)
    if kind == "month":
        return ("month", d.month)
    if kind in ("week", "checkin", "reading_week"):
        return (kind, wi)
    if kind == "meeting":
        return ("meeting", d, 1)
    return (kind, d)                       # day, notes, reading


def render_preview(cfg, kinds=None, when=None, dpi=110):
    """Return (date used, {kind: PNG bytes}) for the requested page kinds."""
    loc = Locale(cfg.lang, cfg.week_start)
    readings = load_readings(cfg.reading, cfg.lang, cfg.year)
    cal = Calendar(cfg.year, cfg.week_start, cfg.day_pages, cfg.edition,
                   has_weekly_reading=bool(readings))
    hol = load_holidays(cfg.holidays, cfg.year, cfg.lang, cfg.holiday_categories)
    ctx = Ctx(cfg, loc, cal, hol, links=False, readings=readings)
    avail = available_kinds(cfg.day_pages, cfg.edition, cfg.reading)
    renderers = renderers_for(cfg)
    kinds = avail if kinds is None else list(kinds)
    for k in kinds:
        if k not in avail:
            raise ValueError(f"no '{k}' pages with these settings; available: {', '.join(avail)}")
    if when is None:
        when = default_date(cal, hol)
    elif when.year != cfg.year:
        raise ValueError(f"preview date {when} is not in {cfg.year}")
    out = {}
    for k in kinds:
        item = _item(k, cal, when)
        doc = pymupdf.open()
        page = doc.new_page(width=ctx.W, height=ctx.H)
        ctx.begin(page)
        renderers[item[0]](ctx, page, *item[1:])
        ctx.end()
        out[k] = page.get_pixmap(dpi=dpi).tobytes("png")
        doc.close()
    return when, out
