#!/usr/bin/env python3
"""Generate a lightweight, fully hyperlinked annual planner PDF for e-ink tablets
(Kindle Scribe, reMarkable, Boox, ...).

Structure:  Index -> 12 month calendars -> for each ISO week:
  Week planner -> for each day [ Day -> Notes -> Meeting 1 -> Meeting 2 ] -> Week check-in.

Pure vector (no embedded fonts or images) so the file stays small and crisp on e-ink.
Set YEAR below, then run:  python build_planner.py
"""
import fitz, os
from datetime import date, timedelta

YEAR = 2026
PAGE_W, PAGE_H = 612, 792
MARGIN = 36
TAB_W = 26
INK   = (0.18, 0.18, 0.18)
GREY  = (0.45, 0.45, 0.45)
LIGHT = (0.72, 0.72, 0.72)
HAIR  = (0.82, 0.82, 0.82)
FILL  = (0.92, 0.92, 0.90)
DOT   = (0.78, 0.78, 0.78)
SERIF, SERIF_B = "times-roman", "times-bold"
SANS = "helv"

MONTHS = ["JANUARY","FEBRUARY","MARCH","APRIL","MAY","JUNE","JULY",
          "AUGUST","SEPTEMBER","OCTOBER","NOVEMBER","DECEMBER"]
MON3 = ["JAN","FEB","MAR","APR","MAY","JUN","JUL","AUG","SEP","OCT","NOV","DEC"]
WD   = ["MONDAY","TUESDAY","WEDNESDAY","THURSDAY","FRIDAY","SATURDAY","SUNDAY"]
WDF  = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]

def tlen(t, f, s): return fitz.get_text_length(t, fontname=f, fontsize=s)
def ndays(mo):     return (date(YEAR + mo//12, mo%12 + 1, 1) - timedelta(days=1)).day

# ---------- weeks (Monday-start, ISO: week belongs to month of its Thursday) ----------
jan1 = date(YEAR, 1, 1)
w0 = jan1 - timedelta(days=jan1.weekday())
weeks = []
m = w0
while (m + timedelta(days=3)).year <= YEAR:
    if (m + timedelta(days=3)).year == YEAR:
        weeks.append(m)
    m += timedelta(days=7)
NWEEKS = len(weeks)

def week_index_of(d):
    for i, w in enumerate(weeks):
        if w <= d <= w + timedelta(days=6):
            return i
    return 0 if d < weeks[0] else NWEEKS - 1

def primary_month(i):  return (weeks[i] + timedelta(days=3)).month
weeks_by_month = {mo: [i for i in range(NWEEKS) if primary_month(i) == mo] for mo in range(1, 13)}

# ---------- page ordering ----------
order = [('index',)]
for mo in range(1, 13):                 # all 12 month calendars up front
    order.append(('month', mo))
for i in range(NWEEKS):                  # then continuous week flow, no month dividers
    order.append(('week', i))
    for off in range(7):
        d = weeks[i] + timedelta(days=off)
        if d.year == YEAR:
            order.append(('day', d))
            order.append(('notes', d))
            order.append(('meeting', d, 1))
            order.append(('meeting', d, 2))
    order.append(('checkin', i))
page_index = {item: n for n, item in enumerate(order)}
def pno(item): return page_index[item]

# ---------- primitives ----------
def hline(page, x0, x1, y, c=HAIR, w=0.5): page.draw_line(fitz.Point(x0, y), fitz.Point(x1, y), color=c, width=w)
def vline(page, x, y0, y1, c=HAIR, w=0.5): page.draw_line(fitz.Point(x, y0), fitz.Point(x, y1), color=c, width=w)
def box(page, x0, y0, x1, y1, fill=None, c=LIGHT, w=0.6): page.draw_rect(fitz.Rect(x0, y0, x1, y1), color=c, fill=fill, width=w)

def link_goto(page, rect, target):
    page.insert_link({"kind": fitz.LINK_GOTO, "from": rect, "page": pno(target), "to": fitz.Point(0, 0)})

def ulabel(page, x0, x1, y, txt, size=8):
    page.insert_text(fitz.Point(x0, y), txt, fontname=SANS, fontsize=size, color=INK)
    hline(page, x0, x1, y+4, c=INK, w=0.8)

def qlabel(page, x0, x1, y, txt, size=8):  # question-style label (sentence case)
    page.insert_text(fitz.Point(x0, y), txt, fontname=SANS, fontsize=size, color=INK)
    hline(page, x0, x1, y+4, c=GREY, w=0.6)

def ruled(page, x0, x1, y0, y1, gap=24, c=HAIR):
    y = y0
    while y <= y1: hline(page, x0, x1, y, c); y += gap

def checks(page, x0, x1, y0, n, gap=24):
    for i in range(n):
        y = y0 + i*gap
        page.draw_circle(fitz.Point(x0+4, y-3), 3.2, color=LIGHT, width=0.7)
        hline(page, x0+14, x1, y, HAIR)

def field(page, x0, x1, y, label):
    page.insert_text(fitz.Point(x0, y), label, fontname=SANS, fontsize=8, color=GREY)
    hline(page, x0 + tlen(label, SANS, 8) + 6, x1, y+1, c=HAIR, w=0.6)

def tab(page, x0, y0, w, h, label, target, active=False):
    box(page, x0, y0, x0+w, y0+h, fill=FILL if active else None, c=LIGHT, w=0.6)
    page.insert_text(fitz.Point(x0 + (w - tlen(label, SANS, 6.5))/2, y0 + h/2 + 2.3),
                     label, fontname=SANS, fontsize=6.5, color=INK if active else GREY)
    link_goto(page, fitz.Rect(x0, y0, x0+w, y0+h), target)

def chrome(page, active_month=None):
    x0 = PAGE_W - TAB_W; top = 58; th = (PAGE_H - top) / 12
    for i, mm in enumerate(MON3):
        y = top + i*th
        if active_month == i+1: box(page, x0, y, PAGE_W, y+th, fill=FILL, c=None, w=0)
        hline(page, x0, PAGE_W, y, c=HAIR, w=0.4)
        page.insert_text(fitz.Point(x0+6, y+th/2+3), mm, fontname=SANS, fontsize=6.5,
                         color=INK if active_month == i+1 else GREY)
        link_goto(page, fitz.Rect(x0, y, PAGE_W, y+th), ('month', i+1))
    vline(page, x0, 0, PAGE_H, c=LIGHT, w=0.6)
    page.insert_text(fitz.Point(x0+8, 20), "≡", fontname=SANS, fontsize=12, color=INK)
    link_goto(page, fitz.Rect(x0, 0, PAGE_W, top), ('index',))
    return PAGE_W - TAB_W - 12

def daystrip(page, right, mo, active_day=None):
    nd = ndays(mo); sw = (right - MARGIN) / 31
    for day in range(1, nd+1):
        cx = MARGIN + (day-0.5)*sw; cy = 20
        if day == active_day:
            page.draw_circle(fitz.Point(cx, cy-2), 7, color=None, fill=(0.20,0.22,0.20))
            page.insert_text(fitz.Point(cx-(2.5 if day<10 else 5), cy+1), str(day), fontname=SANS, fontsize=6.5, color=(1,1,1))
        else:
            page.insert_text(fitz.Point(cx-(2.5 if day<10 else 5), cy+1), str(day), fontname=SANS, fontsize=6.5, color=GREY)
        link_goto(page, fitz.Rect(cx-sw/2, 8, cx+sw/2, 30), ('day', date(YEAR, mo, day)))

def weekstrip(page, right, d):
    """Top strip = the 7 days of d's week (Mon–Sun); tap to jump within the week. Returns week index."""
    wi = week_index_of(d); mon = weeks[wi]; cw = (right - MARGIN) / 7
    for i in range(7):
        dd = mon + timedelta(days=i); cx = MARGIN + i*cw
        if dd == d:
            box(page, cx+3, 7, cx+cw-3, 31, fill=FILL, c=None, w=0)
        page.insert_text(fitz.Point(cx + (cw - tlen(WD[i][:3], SANS, 6))/2, 16), WD[i][:3], fontname=SANS, fontsize=6, color=GREY)
        page.insert_text(fitz.Point(cx + (cw - tlen(str(dd.day), SANS, 9))/2, 28), str(dd.day),
                         fontname=SANS, fontsize=9, color=INK if dd.year==YEAR else LIGHT)
        if dd.year == YEAR:
            link_goto(page, fitz.Rect(cx, 6, cx+cw, 32), ('day', dd))
    return wi

def day_tabbar(page, right, d, wi, active):
    """Shared header tab bar for the 4 per-day pages. active in {day,notes,mtg1,mtg2}."""
    ts = 46; tw = 64; g = 6
    x5 = right-ts; x4 = x5-g-ts; x3 = x4-g-ts; x2 = x3-g-ts; x1 = x2-g-tw
    tab(page, x1, 50, tw, 15, "WEEK PLAN", ('week', wi))
    tab(page, x2, 50, ts, 15, "DAY",   ('day', d),         active=(active == 'day'))
    tab(page, x3, 50, ts, 15, "NOTES", ('notes', d),       active=(active == 'notes'))
    tab(page, x4, 50, ts, 15, "MTG 1", ('meeting', d, 1),  active=(active == 'mtg1'))
    tab(page, x5, 50, ts, 15, "MTG 2", ('meeting', d, 2),  active=(active == 'mtg2'))

# ---------- renderers ----------
def render_index(page):
    right = chrome(page, None)
    page.insert_text(fitz.Point(MARGIN, 50), str(YEAR), fontname=SERIF, fontsize=40, color=INK)
    page.insert_text(fitz.Point(MARGIN, 68), "YEAR  AT  A  GLANCE", fontname=SANS, fontsize=8, color=GREY)
    cols, rows = 3, 4
    gx0, gy0 = MARGIN, 96
    gw = (right - gx0) / cols; gh = (PAGE_H - gy0 - MARGIN) / rows
    for mo in range(1, 13):
        r, c = divmod(mo-1, cols)
        ox, oy = gx0 + c*gw, gy0 + r*gh
        page.insert_text(fitz.Point(ox, oy+8), MONTHS[mo-1], fontname=SERIF_B, fontsize=12, color=INK)
        link_goto(page, fitz.Rect(ox, oy-4, ox+gw-12, oy+12), ('month', mo))
        cellw = (gw-14) / 7; hy = oy + 22
        for wd in range(7):
            page.insert_text(fitz.Point(ox + wd*cellw + 1, hy), "MTWTFSS"[wd], fontname=SANS, fontsize=5.5, color=LIGHT)
        start = date(YEAR, mo, 1).weekday(); cy = hy + 10; col = start; rowi = 0
        for day in range(1, ndays(mo)+1):
            px = ox + col*cellw; py = cy + rowi*9
            page.insert_text(fitz.Point(px, py), str(day), fontname=SANS, fontsize=5.5, color=GREY)
            link_goto(page, fitz.Rect(px-1, py-6, px+cellw, py+2), ('day', date(YEAR, mo, day)))
            col += 1
            if col > 6: col = 0; rowi += 1

def render_month(page, mo):
    right = chrome(page, mo); daystrip(page, right, mo)
    page.insert_text(fitz.Point(MARGIN, 54), f"{MONTHS[mo-1]} {YEAR}", fontname=SERIF, fontsize=24, color=INK)
    gx0, gx1, gy0, gb = MARGIN, right, 70, 520
    cw = (gx1 - gx0) / 7
    for i in range(7):
        page.insert_text(fitz.Point(gx0 + i*cw + cw/2 - tlen(WD[i],SANS,7)/2, gy0-4), WD[i], fontname=SANS, fontsize=7, color=GREY)
    first = date(YEAR, mo, 1); start = first.weekday(); nd = ndays(mo)
    nrows = (start + nd + 6)//7; rh = (gb - gy0) / nrows
    for i in range(8): vline(page, gx0 + i*cw, gy0, gb, c=HAIR, w=0.5)
    cur = first - timedelta(days=start)
    for r in range(nrows):
        ry = gy0 + r*rh; hline(page, gx0, gx1, ry, c=HAIR, w=0.5)
        wi = week_index_of(cur + timedelta(days=3))
        link_goto(page, fitz.Rect(2, ry, gx0-2, ry+rh), ('week', wi))
        page.insert_text(fitz.Point(4, ry+rh/2), f"W{wi+1:02d}", fontname=SANS, fontsize=6, color=LIGHT)
        for c in range(7):
            cx = gx0 + c*cw; dd = cur
            page.insert_text(fitz.Point(cx+4, ry+11), str(dd.day), fontname=SANS, fontsize=8, color=INK if dd.month==mo else (0.78,0.78,0.78))
            if dd.year == YEAR: link_goto(page, fitz.Rect(cx, ry, cx+cw, ry+rh), ('day', dd))
            cur += timedelta(days=1)
    hline(page, gx0, gx1, gb, c=HAIR, w=0.5)
    by = gb + 22; colw = (right - MARGIN) / 3
    ulabel(page, MARGIN, MARGIN+colw-12, by, "THIS MONTH'S FOCUS"); box(page, MARGIN, by+8, MARGIN+colw-14, by+44, fill=FILL, c=None, w=0)
    ulabel(page, MARGIN, MARGIN+colw-12, by+58, "TOP PRIORITIES"); checks(page, MARGIN, MARGIN+colw-14, by+80, 6, 20)
    ulabel(page, MARGIN+colw, MARGIN+2*colw-12, by, "TO-DO"); checks(page, MARGIN+colw, MARGIN+2*colw-14, by+22, 9, 20)
    ulabel(page, MARGIN+2*colw, right, by, "NOTES"); ruled(page, MARGIN+2*colw, right, by+22, PAGE_H-MARGIN, 22)

def render_week(page, wi):
    right = chrome(page, primary_month(wi))
    mon = weeks[wi]; sun = mon + timedelta(days=6)
    sub = f"{MONTHS[mon.month-1]} {mon.day} – {sun.day}" if mon.month==sun.month else f"{MON3[mon.month-1]} {mon.day} – {MON3[sun.month-1]} {sun.day}"
    page.insert_text(fitz.Point(MARGIN, 40), f"WEEK {wi+1:02d}", fontname=SERIF, fontsize=24, color=INK)
    page.insert_text(fitz.Point(MARGIN + tlen(f'WEEK {wi+1:02d}',SERIF,24) + 12, 40), f"| {sub}", fontname=SERIF, fontsize=15, color=GREY)
    tab(page, right-150, 26, 72, 16, "PLANNER", ('week', wi), active=True)
    tab(page, right-74, 26, 74, 16, "CHECK-IN", ('checkin', wi), active=False)
    split = MARGIN + (right - MARGIN) * 0.62; top = 60; bottom = PAGE_H - MARGIN; bh = (bottom - top)/7
    for i in range(7):
        d = mon + timedelta(days=i); ry = top + i*bh
        hline(page, MARGIN, split-10, ry, c=HAIR, w=0.5)
        page.insert_text(fitz.Point(MARGIN, ry+bh/2-2), f"{d.day:02d}", fontname=SERIF, fontsize=14, color=INK if d.year==YEAR else LIGHT)
        page.insert_text(fitz.Point(MARGIN, ry+bh/2+10), WD[i], fontname=SANS, fontsize=6, color=GREY)
        if d.year == YEAR: link_goto(page, fitz.Rect(MARGIN-4, ry, split-10, ry+bh), ('day', d))
    hline(page, MARGIN, split-10, bottom, c=HAIR, w=0.5); vline(page, split-10, top, bottom, c=LIGHT, w=0.6)
    ulabel(page, split, right, top+6, "THIS WEEK'S FOCUS"); box(page, split, top+14, right, top+58, fill=FILL, c=None, w=0)
    ulabel(page, split, right, top+78, "TO-DO"); checks(page, split, right, top+100, 8, 22)
    yn = top+100+8*22+10; ulabel(page, split, right, yn, "NOTES"); ruled(page, split, right, yn+22, bottom, 22)

def render_day(page, d):
    mo = d.month; right = chrome(page, mo); wi = weekstrip(page, right, d)
    page.insert_text(fitz.Point(MARGIN, 56), f"{MONTHS[mo-1]} {d.day}", fontname=SERIF, fontsize=26, color=INK)
    sub = f"{WDF[d.weekday()]}  ·  {YEAR}"
    page.insert_text(fitz.Point(right - tlen(sub,SANS,9), 44), sub, fontname=SANS, fontsize=9, color=GREY)
    day_tabbar(page, right, d, wi, 'day')
    x0 = MARGIN; y = 82
    ulabel(page, x0, right, y, "FOCUS"); box(page, x0, y+8, right, y+40, fill=FILL, c=None, w=0)
    y += 54; cs = x0 + (right-x0)*0.5
    ulabel(page, x0, cs-14, y, "PLAN  (write your own times)"); ruled(page, x0, cs-14, y+22, y+22+11*24, 24)
    ulabel(page, cs+4, right, y, "TASKS"); checks(page, cs+4, right, y+22, 11, 24)
    yb = y + 22 + 11*24 + 16; ulabel(page, x0, right, yb, "NOTES")
    ruled(page, x0, right, yb+22, PAGE_H-MARGIN, 24)

def render_meeting(page, d, k):
    mo = d.month; right = chrome(page, mo); wi = weekstrip(page, right, d)
    page.insert_text(fitz.Point(MARGIN, 54), "MEETING PLANNER", fontname=SERIF, fontsize=24, color=INK)
    sub = f"{WDF[d.weekday()]}, {MONTHS[mo-1].title()} {d.day}  ·  Meeting {k} of 2"
    page.insert_text(fitz.Point(right - tlen(sub,SANS,9), 44), sub, fontname=SANS, fontsize=9, color=GREY)
    day_tabbar(page, right, d, wi, 'mtg1' if k == 1 else 'mtg2')
    x0 = MARGIN; cs = x0 + (right-x0)*0.5
    # header fields
    field(page, x0, cs-14, 82, "MEETING:");    field(page, cs+4, right, 82, "DATE / TIME:")
    field(page, x0, cs-14, 104, "ATTENDEES:");  field(page, cs+4, right, 104, "LOCATION:")
    # quadrants
    topY = 126; boxH = 158; botY = topY + boxH + 28
    ulabel(page, x0, cs-14, topY, "KEY TOPICS / OBJECTIVE"); box(page, x0, topY+8, cs-14, topY+boxH, fill=FILL, c=None, w=0)
    ulabel(page, cs+4, right, topY, "DECISIONS"); box(page, cs+4, topY+8, right, topY+boxH, fill=None, c=LIGHT, w=0.6)
    ulabel(page, x0, cs-14, botY, "ACTION ITEMS")
    n = int((PAGE_H - MARGIN - (botY+22)) // 24)
    checks(page, x0, cs-14, botY+22, n, 24)
    ulabel(page, cs+4, right, botY, "NOTES"); box(page, cs+4, botY+8, right, PAGE_H-MARGIN, fill=None, c=LIGHT, w=0.6)

def render_notes(page, d):
    mo = d.month; right = chrome(page, mo); wi = weekstrip(page, right, d)
    page.insert_text(fitz.Point(MARGIN, 54), "NOTES", fontname=SERIF, fontsize=24, color=INK)
    sub = f"{WDF[d.weekday()]}, {MONTHS[mo-1].title()} {d.day}"
    page.insert_text(fitz.Point(right - tlen(sub,SANS,9), 44), sub, fontname=SANS, fontsize=9, color=GREY)
    day_tabbar(page, right, d, wi, 'notes')
    ruled(page, MARGIN, right, 86, PAGE_H-MARGIN, 24)

def render_checkin(page, wi):
    right = chrome(page, primary_month(wi))
    mon = weeks[wi]; sun = mon + timedelta(days=6)
    sub = f"{MONTHS[mon.month-1]} {mon.day} – {sun.day}" if mon.month==sun.month else f"{MON3[mon.month-1]} {mon.day} – {MON3[sun.month-1]} {sun.day}"
    page.insert_text(fitz.Point(MARGIN, 40), f"WEEK {wi+1:02d}", fontname=SERIF, fontsize=24, color=INK)
    page.insert_text(fitz.Point(MARGIN + tlen(f'WEEK {wi+1:02d}',SERIF,24) + 12, 40), f"| {sub}", fontname=SERIF, fontsize=15, color=GREY)
    page.insert_text(fitz.Point(MARGIN, 56), "CHECK-IN", fontname=SANS, fontsize=9, color=GREY)
    tab(page, right-150, 26, 72, 16, "PLANNER", ('week', wi), active=False)
    tab(page, right-74, 26, 74, 16, "CHECK-IN", ('checkin', wi), active=True)
    x0 = MARGIN; cs = x0 + (right-x0)*0.5; bottom = PAGE_H - MARGIN
    # left column
    ulabel(page, x0, cs-14, 76, "BIGGEST ACHIEVEMENTS THIS WEEK"); box(page, x0, 84, cs-14, 230, fill=FILL, c=None, w=0)
    ulabel(page, x0, cs-14, 252, "CHALLENGES I OVERCAME");        box(page, x0, 260, cs-14, 388, fill=None, c=LIGHT, w=0.6)
    ulabel(page, x0, cs-14, 410, "NOTES");                         box(page, x0, 418, cs-14, bottom, fill=None, c=LIGHT, w=0.6)
    # right column (reflection prompts)
    qlabel(page, cs+4, right, 76, "What went well this week?");                ruled(page, cs+4, right, 96, 236, 24)
    qlabel(page, cs+4, right, 262, "What didn't go well this week?");           ruled(page, cs+4, right, 282, 446, 24)
    qlabel(page, cs+4, right, 472, "What can I do to make next week better?");  ruled(page, cs+4, right, 492, bottom, 24)

# ---------- build ----------
doc = fitz.open()
for _ in order: doc.new_page(width=PAGE_W, height=PAGE_H)
for n, item in enumerate(order):
    page = doc[n]; k = item[0]
    if   k == 'index':   render_index(page)
    elif k == 'month':   render_month(page, item[1])
    elif k == 'week':    render_week(page, item[1])
    elif k == 'day':     render_day(page, item[1])
    elif k == 'meeting': render_meeting(page, item[1], item[2])
    elif k == 'notes':   render_notes(page, item[1])
    elif k == 'checkin': render_checkin(page, item[1])

# outline / bookmarks
toc = [[1, f"{YEAR} Index", 1]]
for mo in range(1, 13):                  # month calendars grouped at front
    toc.append([2, f"{MONTHS[mo-1].title()} — calendar", pno(('month', mo)) + 1])
for i in range(NWEEKS):                   # week flow
    mn = weeks[i]
    toc.append([1, f"Week {i+1:02d}  ·  {MON3[mn.month-1].title()} {mn.day}", pno(('week', i)) + 1])
    for off in range(7):
        d = weeks[i] + timedelta(days=off)
        if d.year == YEAR:
            toc.append([2, f"{d.day:02d} {WDF[d.weekday()][:3]} {MON3[d.month-1].title()}", pno(('day', d)) + 1])
    toc.append([2, "Check-in", pno(('checkin', i)) + 1])
doc.set_toc(toc)
doc.set_metadata({"title": f"{YEAR} Planner", "author": "", "creator": "eink-planner / build_planner.py"})

out = f"planner-{YEAR}.pdf"
doc.save(out, deflate=True, deflate_images=True, garbage=4, clean=True)
print(f"pages: {doc.page_count}  weeks: {NWEEKS}  toc: {len(toc)}")
print(f"saved {out}  {os.path.getsize(out)/1024:.0f} KB")
