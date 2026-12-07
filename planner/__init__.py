"""Hyperlinked planner PDF generator for e-ink readers and tablets."""
import pymupdf

from .config import Config
from .draw import Ctx
from .holidays_src import load_holidays
from .i18n import Locale
from .pages import renderers_for
from .readings import load_readings
from .weeks import Calendar

__all__ = ["Config", "build"]


def build_doc(cfg: Config, progress=None):
    """Render the planner described by `cfg` and return (pymupdf.Document, stats).

    `progress(done, total)` is called after each page when given.
    """
    loc = Locale(cfg.lang, cfg.week_start)
    readings = load_readings(cfg.reading, cfg.lang, cfg.year)
    cal = Calendar(cfg.year, cfg.week_start, cfg.day_pages, cfg.edition,
                   has_weekly_reading=bool(readings))
    hol = load_holidays(cfg.holidays, cfg.year, cfg.lang, cfg.holiday_categories)
    ctx = Ctx(cfg, loc, cal, hol, readings=readings)

    renderers = renderers_for(cfg)
    doc = pymupdf.open()
    for _ in cal.order:
        doc.new_page(width=ctx.W, height=ctx.H)
    for n, item in enumerate(cal.order):
        page = doc[n]
        ctx.begin(page)
        renderers[item[0]](ctx, page, *item[1:])
        ctx.end()
        if progress:
            progress(n + 1, len(cal.order))

    # outline / bookmarks (Unicode is fine here)
    p = cal.pno
    toc = [[1, loc.toc_index.format(year=cfg.year), 1]]
    for mo in range(1, 13):
        toc.append([2, loc.toc_month.format(month=loc.months_title[mo - 1]), p(("month", mo)) + 1])
    if cfg.edition == "focus":
        toc.append([2, loc.toc_setup, p(("setup",)) + 1])
        toc.append([2, loc.toc_restart, p(("restart",)) + 1])
    for i in range(cal.nweeks):
        toc.append([1, loc.toc_week.format(num=f"{cal.week_number(i):02d}",
                                           date=loc.toc_week_date(cal.weeks[i])), p(("week", i)) + 1])
        if cal.has_weekly_reading:
            toc.append([2, loc.toc_reading_week, p(("reading_week", i)) + 1])
        for d in cal.days_of_week(i):
            if d.year == cfg.year:
                label = loc.toc_day(d)
                if d in hol:
                    label += "  ·  " + " / ".join(hol[d])
                toc.append([2, label, p(("day", d)) + 1])
        toc.append([2, loc.toc_checkin, p(("checkin", i)) + 1])
    doc.set_toc(toc)
    doc.set_metadata({"title": loc.doc_title.format(year=cfg.year), "author": "",
                      "creator": "eink-planner / build_planner.py"})
    return doc, {"pages": doc.page_count, "weeks": cal.nweeks, "toc": len(toc), "holidays": len(hol)}


def build(cfg: Config, progress=None):
    """Build and save the PDF. Returns (output path, stats)."""
    doc, stats = build_doc(cfg, progress)
    out = cfg.output or f"planner-{cfg.year}-{cfg.lang}.pdf"
    doc.save(out, deflate=True, deflate_images=True, garbage=4, clean=True)
    doc.close()
    return out, stats
