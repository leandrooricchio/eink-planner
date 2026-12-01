#!/usr/bin/env python3
"""Render planner pages to PNG so you (or a coding agent) can look at them.

    python scripts/render.py planner.pdf                  # one sample page of each type
    python scripts/render.py planner.pdf --day 2027-04-21 # all pages of one date
    python scripts/render.py planner.pdf --pages 0 2 14   # specific pages (0-based)
    python scripts/render.py planner.pdf --out /tmp/png --dpi 100

Sample set = index, January, the first full week planner, its first day with the per-day
pages that follow it (notes, meetings), and that week's check-in.
Prints the path of every PNG written. Works for any language and --day-pages setting.
"""
import argparse
import sys
from datetime import date
from pathlib import Path

import pymupdf


def structure(doc):
    """Read the layout back from the bookmarks.

    Bookmarks: [index (level 1) > 12 months (level 2)], then per week:
    [week (level 1) > in-year days ..., check-in (level 2)]. Every bookmark starts a block of
    pages that runs until the next bookmark.
    Returns (weeks, days): weeks = [(week page, check-in page)], days = [range of pages] in date order.
    """
    toc = doc.get_toc()
    starts = [t[2] - 1 for t in toc] + [doc.page_count]
    i = 1
    while i < len(toc) and toc[i][0] == 2:      # month calendars under the index bookmark
        i += 1
    weeks, days, children, week_page = [], [], [], None
    for j in range(i, len(toc) + 1):
        if j == len(toc) or toc[j][0] == 1:
            if week_page is not None:
                *day_idx, checkin_idx = children
                days += [range(starts[k], starts[k + 1]) for k in day_idx]
                weeks.append((week_page, starts[checkin_idx]))
            if j < len(toc):
                week_page, children = starts[j], []
        else:
            children.append(j)
    return weeks, days


def sample_pages(doc):
    weeks, days = structure(doc)
    week, checkin = weeks[1] if len(weeks) > 1 else weeks[0]   # the 2nd week is always full
    first = next(r for r in days if r.start > week)
    pages = {"index": 0, "month-jan": 1, "week": week}
    pages.update({("day" if k == 0 else f"day+{k}"): p for k, p in enumerate(first)})
    pages["checkin"] = checkin
    return pages


def day_pages(doc, iso):
    d = date.fromisoformat(iso)
    _, days = structure(doc)
    n = d.timetuple().tm_yday - 1
    if n >= len(days):
        sys.exit(f"no day page for {iso} (this PDF has {len(days)} days)")
    return {(iso if k == 0 else f"{iso}+{k}"): p for k, p in enumerate(days[n])}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("--pages", type=int, nargs="+", help="0-based page numbers")
    ap.add_argument("--day", help="render the pages of this date (YYYY-MM-DD, same year as the PDF)")
    ap.add_argument("--out", default=None, help="output folder (default: <pdf name>-png/ next to it)")
    ap.add_argument("--dpi", type=int, default=80)
    a = ap.parse_args()

    doc = pymupdf.open(a.pdf)
    if a.pages:
        pages = {f"p{p}": p for p in a.pages}
    elif a.day:
        pages = day_pages(doc, a.day)
    else:
        pages = sample_pages(doc)
    pdf = Path(a.pdf)
    out = Path(a.out) if a.out else pdf.with_name(pdf.stem + "-png")
    out.mkdir(parents=True, exist_ok=True)
    for name, p in pages.items():
        path = out / f"{p:04d}-{name}.png"
        doc[p].get_pixmap(dpi=a.dpi).save(path)
        print(path)


if __name__ == "__main__":
    main()
