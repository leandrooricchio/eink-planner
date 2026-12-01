#!/usr/bin/env python3
"""Regenerate the README screenshots in assets/ from a planner PDF.

    python build_planner.py --year 2027 --holidays US -o preview.pdf
    python scripts/screenshots.py preview.pdf
"""
import sys
from pathlib import Path

import pymupdf

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def main(pdf, dpi=96):
    doc = pymupdf.open(pdf)
    toc = doc.get_toc()
    # Use the second week (always a full week). Week pages are level-1 bookmarks after the
    # index; this assumes the default --day-pages full (day, notes, meeting, meeting).
    weeks = [t[2] - 1 for t in toc if t[0] == 1][1:]
    week = weeks[1]
    pages = {
        "index": 0,
        "month": 1,
        "week": week,
        "day": week + 1,
        "notes": week + 2,
        "meeting": week + 3,
        "checkin": weeks[2] - 1,
    }
    ASSETS.mkdir(exist_ok=True)
    for name, pno in pages.items():
        out = ASSETS / f"{name}.png"
        doc[pno].get_pixmap(dpi=dpi).save(out)
        print(f"{out.relative_to(ASSETS.parent)}  <- page {pno + 1}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
