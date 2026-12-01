#!/usr/bin/env python3
"""Compare two planner PDFs, e.g. before and after a code change.

    python scripts/compare.py before.pdf after.pdf               # report only
    python scripts/compare.py before.pdf after.pdf --out diffs   # also save PNGs of changed pages

Checks page count, page size, bookmarks (TOC), the links on every page, and pixel
differences on a sample of pages (index, every month, the first two weeks, the last week).
Exit code 0 = identical, 1 = differences found. Use it to prove a refactor changes nothing,
or that a layout change only touched the pages it should.
"""
import argparse
import sys
from pathlib import Path

import pymupdf


def sample(doc):
    n = doc.page_count
    toc = doc.get_toc()
    weeks = [t[2] - 1 for t in toc if t[0] == 1][1:]
    pages = set(range(min(13, n)))                         # index + 12 months
    if len(weeks) >= 3:
        pages |= set(range(weeks[0], weeks[2]))            # first two weeks, every page
    if weeks:
        pages |= set(range(weeks[-1], n))                  # last week
    return sorted(p for p in pages if p < n)


def links(page):
    return [(lk.get("page"), tuple(round(v, 1) for v in lk["from"])) for lk in page.get_links()]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("before")
    ap.add_argument("after")
    ap.add_argument("--out", help="folder for before/after PNGs of pages that differ")
    ap.add_argument("--dpi", type=int, default=72)
    a = ap.parse_args()
    A, B = pymupdf.open(a.before), pymupdf.open(a.after)
    same = True

    def report(ok, msg):
        nonlocal same
        same &= ok
        print(("ok    " if ok else "DIFF  ") + msg)

    report(A.page_count == B.page_count, f"page count: {A.page_count} vs {B.page_count}")
    report(A[0].rect == B[0].rect, f"page size: {A[0].rect} vs {B[0].rect}")
    ta, tb = A.get_toc(), B.get_toc()
    first = next((i for i, (x, y) in enumerate(zip(ta, tb)) if x != y), None)
    report(ta == tb, f"bookmarks: {len(ta)} vs {len(tb)} entries"
           + (f"; first difference at #{first}: {ta[first]} vs {tb[first]}" if first is not None else ""))
    n = min(A.page_count, B.page_count)
    bad_links = [p for p in range(n) if links(A[p]) != links(B[p])]
    report(not bad_links, f"links on all {n} pages" + (f"; differ on {len(bad_links)} pages, first: {bad_links[:10]}" if bad_links else ""))

    out = Path(a.out) if a.out else None
    if out:
        out.mkdir(parents=True, exist_ok=True)
    changed = []
    for p in sample(A):
        if p >= n:
            continue
        pa, pb = A[p].get_pixmap(dpi=a.dpi), B[p].get_pixmap(dpi=a.dpi)
        if pa.samples == pb.samples:
            continue
        if (pa.width, pa.height) == (pb.width, pb.height):
            sa, sb = pa.samples, pb.samples
            k = pa.n
            px = sum(1 for i in range(0, len(sa), k) if sa[i:i + k] != sb[i:i + k])
        else:
            px = -1
        changed.append((p, px))
        if out:
            pa.save(out / f"{p:04d}-before.png")
            pb.save(out / f"{p:04d}-after.png")
    checked = len([p for p in sample(A) if p < n])
    groups = {}
    for p, px in changed:                                   # group pages with the same change size
        groups.setdefault(px, []).append(p)
    lines = []
    for px, ps in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        shown = ", ".join(map(str, ps[:12])) + (f", ... (+{len(ps) - 12})" if len(ps) > 12 else "")
        what = "page size differs" if px < 0 else f"{px} px differ"
        lines.append(f"\n        {what} on {len(ps)} page(s): {shown}")
    report(not changed, f"pixels on {checked} sample pages" + "".join(lines))
    if changed and out:
        print(f"        before/after PNGs in {out}/")
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
