"""Page renderers. Each takes the drawing context and a fresh page."""
from datetime import date, timedelta

import pymupdf

from .draw import (FILL, GREY, INK, LIGHT, HAIR, SANS, SANS_B, SERIF, SERIF_B,
                   fit, tlen, truncate, week_bounds, wrap)


def _week_header(ctx, page, wi, tabs_x):
    t = ctx.t
    a, b = week_bounds(ctx.cal, wi)
    title = f"{t.week} {ctx.cal.week_number(wi):02d}"
    ctx.text(page, ctx.L, 40, title, font=SERIF, size=24)
    sx = ctx.L + tlen(title, SERIF, 24) + 12
    sub = f"| {t.week_range(a, b)}"
    ctx.text(page, sx, 40, sub, font=SERIF, size=fit(sub, SERIF, 15, tabs_x - 8 - sx), color=GREY)


def render_index(ctx, page):
    t, cal, L, R = ctx.t, ctx.cal, ctx.L, ctx.R
    ctx.chrome(page, None)
    ctx.text(page, L, 50, str(ctx.year), font=SERIF, size=40)
    ctx.text(page, L, 68, t.year_at_a_glance, size=8, color=GREY)
    cols, rows = 3, 4
    gx0, gy0 = L, 96
    gw = (R - gx0) / cols
    gh = (ctx.H - gy0 - 36) / rows
    letters = t.wd1_cols()
    for mo in range(1, 13):
        r, c = divmod(mo - 1, cols)
        ox, oy = gx0 + c * gw, gy0 + r * gh
        name = t.months[mo - 1]
        ctx.text(page, ox, oy + 8, name, font=SERIF_B, size=fit(name, SERIF_B, 12, gw - 14))
        ctx.link(page, pymupdf.Rect(ox, oy - 4, ox + gw - 12, oy + 12), ("month", mo))
        cellw = (gw - 14) / 7
        hy = oy + 22
        for wd in range(7):
            ctx.text(page, ox + wd * cellw + 1, hy, letters[wd], size=5.5, color=LIGHT)
        col = (date(ctx.year, mo, 1).weekday() - cal.ws) % 7
        cy, rowi = hy + 10, 0
        for day in range(1, cal.ndays(mo) + 1):
            d = date(ctx.year, mo, day)
            px, py = ox + col * cellw, cy + rowi * 9
            if d in ctx.hol:
                ctx.text(page, px, py, str(day), font=SANS_B, size=5.5, color=INK)
                ctx.hline(page, px, px + tlen(str(day), SANS_B, 5.5), py + 1.5, c=INK, w=0.4)
            else:
                ctx.text(page, px, py, str(day), size=5.5, color=GREY)
            ctx.link(page, pymupdf.Rect(px - 1, py - 6, px + cellw, py + 2), ("day", d))
            col += 1
            if col > 6:
                col, rowi = 0, rowi + 1
        # holiday list under the mini calendar
        items = sorted((d, n) for d, n in ctx.hol.items() if d.month == mo)
        if items:
            ly = cy + 6 * 9 + 4
            maxw = gw - 14
            limit = int((oy + gh - 10 - ly) // 7.5) + 1
            for k, (d, names) in enumerate(items):
                if k == limit - 1 and len(items) > limit:
                    ctx.text(page, ox, ly, f"+{len(items) - k}", size=5.5, color=GREY)
                    break
                num = f"{d.day:>2}"
                ctx.text(page, ox, ly, num, font=SANS_B, size=5.5, color=INK)
                nx = ox + tlen("00", SANS_B, 5.5) + 3
                ctx.text(page, nx, ly, truncate(" / ".join(names), SANS, 5.5, maxw - (nx - ox)),
                         size=5.5, color=GREY)
                ctx.link(page, pymupdf.Rect(ox, ly - 6, ox + maxw, ly + 2), ("day", d))
                ly += 7.5


def render_month(ctx, page, mo):
    t, cal, L, R = ctx.t, ctx.cal, ctx.L, ctx.R
    ctx.chrome(page, mo)
    ctx.daystrip(page, mo)
    ctx.text(page, L, 54, t.month_title(mo, ctx.year), font=SERIF, size=24)
    gx0, gx1, gy0 = L, R, 70
    gb = ctx.sy(520, top=gy0)
    cw = (gx1 - gx0) / 7
    for i in range(7):
        wd = t.weekdays[t.wd_col(i)]
        size = fit(wd, SANS, 7, cw - 4)
        ctx.text(page, gx0 + i * cw + cw / 2 - tlen(wd, SANS, size) / 2, gy0 - 4, wd, size=size, color=GREY)
    first = date(ctx.year, mo, 1)
    start = (first.weekday() - cal.ws) % 7
    nd = cal.ndays(mo)
    nrows = (start + nd + 6) // 7
    rh = (gb - gy0) / nrows
    for i in range(8):
        ctx.vline(page, gx0 + i * cw, gy0, gb, c=HAIR, w=0.5)
    cur = first - timedelta(days=start)
    g0, g1 = ctx.gutter
    for r in range(nrows):
        ry = gy0 + r * rh
        ctx.hline(page, gx0, gx1, ry, c=HAIR, w=0.5)
        wi = cal.week_index_of(cur)
        ctx.link(page, pymupdf.Rect(g0 + 2, ry, g1 - 2, ry + rh), ("week", wi))
        ctx.text(page, g0 + 4, ry + rh / 2, f"{t.wk}{cal.week_number(wi):02d}", size=6, color=LIGHT)
        for c in range(7):
            cx, dd = gx0 + c * cw, cur
            names = ctx.hol.get(dd) if dd.month == mo else None
            if names:
                ctx.box(page, cx + 0.3, ry + 0.3, cx + cw - 0.3, ry + 15, fill=FILL, c=None, w=0)
                maxl = max(1, min(3, int((rh - 20) // 7)))
                for k, line in enumerate(wrap(" / ".join(names), SANS, 5.5, cw - 8, maxl)):
                    ctx.text(page, cx + 4, ry + 23 + k * 7, line, size=5.5, color=GREY)
            ctx.text(page, cx + 4, ry + 11, str(dd.day), font=SANS_B if names else SANS, size=8,
                     color=INK if dd.month == mo else (0.78, 0.78, 0.78))
            if dd.year == ctx.year:
                ctx.link(page, pymupdf.Rect(cx, ry, cx + cw, ry + rh), ("day", dd))
            cur += timedelta(days=1)
    ctx.hline(page, gx0, gx1, gb, c=HAIR, w=0.5)
    by = gb + 22
    colw = (R - L) / 3
    ctx.ulabel(page, L, L + colw - 12, by, t.month_focus)
    ctx.box(page, L, by + 8, L + colw - 14, by + 44, fill=FILL, c=None, w=0)
    ctx.ulabel(page, L, L + colw - 12, by + 58, t.top_priorities)
    ctx.checks(page, L, L + colw - 14, by + 80, 6, 20)
    ctx.ulabel(page, L + colw, L + 2 * colw - 12, by, t.todo)
    ctx.checks(page, L + colw, L + 2 * colw - 14, by + 22, 9, 20)
    ctx.ulabel(page, L + 2 * colw, R, by, t.notes)
    ctx.writing(page, L + 2 * colw, R, by + 22, ctx.bottom, 22)


def render_week(ctx, page, wi):
    t, cal, L, R = ctx.t, ctx.cal, ctx.L, ctx.R
    ctx.chrome(page, cal.primary_month(wi))
    tabs_x = ctx.week_tabs(page, wi, "week")
    _week_header(ctx, page, wi, tabs_x)
    split = L + (R - L) * 0.62
    top, bottom = 60, ctx.bottom
    bh = (bottom - top) / 7
    for i, d in enumerate(cal.days_of_week(wi)):
        ry = top + i * bh
        inyear = d.year == ctx.year
        ctx.hline(page, L, split - 10, ry, c=HAIR, w=0.5)
        ctx.text(page, L, ry + bh / 2 - 2, f"{d.day:02d}", font=SERIF, size=14, color=INK if inyear else LIGHT)
        ctx.text(page, L, ry + bh / 2 + 10, t.weekdays[d.weekday()], size=6, color=GREY)
        if d in ctx.hol:
            ctx.text(page, L, ry + bh / 2 + 20, truncate(ctx.holiday_names(d), SANS, 6.5, split - 14 - L),
                     size=6.5, color=INK)
        if inyear:
            ctx.link(page, pymupdf.Rect(L - 4, ry, split - 10, ry + bh), ("day", d))
    ctx.hline(page, L, split - 10, bottom, c=HAIR, w=0.5)
    ctx.vline(page, split - 10, top, bottom, c=LIGHT, w=0.6)
    ctx.ulabel(page, split, R, top + 6, t.week_focus)
    ctx.box(page, split, top + 14, R, top + 58, fill=FILL, c=None, w=0)
    ctx.ulabel(page, split, R, top + 78, t.todo)
    ctx.checks(page, split, R, top + 100, 8, 22)
    yn = top + 100 + 8 * 22 + 10
    ctx.ulabel(page, split, R, yn, t.notes)
    ctx.writing(page, split, R, yn + 22, bottom, 22)


def _day_header(ctx, page, d, active, title, sub, title_y, title_size):
    """Shared header of the per-day pages; returns the week index."""
    ctx.chrome(page, d.month)
    wi = ctx.weekstrip(page, d)
    tabs_x = ctx.day_tabbar(page, d, wi, active)
    ctx.text(page, ctx.L, title_y, title, font=SERIF,
             size=fit(title, SERIF, title_size, tabs_x - 10 - ctx.L))
    ctx.text(page, ctx.R - tlen(sub, SANS, 9), 44, sub, size=9, color=GREY)
    return wi


def _hourly(ctx, page, x0, x1, y0, y1):
    a, b = ctx.cfg.hours
    n = b - a + 1
    rh = (y1 - y0) / n
    lw = tlen("00", SANS, 7) + 6
    for k in range(n):
        y = y0 + k * rh
        ctx.hline(page, x0, x1, y, c=HAIR)
        ctx.text(page, x0 + 1, y + min(rh - 3, 9), f"{a + k:02d}", size=7, color=GREY)
        ctx.hline(page, x0 + lw, x1, y + rh / 2, c=(0.9, 0.9, 0.9), w=0.4)  # half-hour guide
    ctx.hline(page, x0, x1, y1, c=HAIR)
    ctx.vline(page, x0 + lw - 3, y0, y1, c=HAIR, w=0.4)


def render_day(ctx, page, d):
    t, L, R = ctx.t, ctx.L, ctx.R
    _day_header(ctx, page, d, ("day",), t.day_title(d),
                f"{t.weekdays_title[d.weekday()]}  ·  {ctx.year}", 56, 26)
    if d in ctx.hol:
        ctx.text(page, L, 70, truncate(ctx.holiday_names(d), SANS, 7.5, R - L), size=7.5, color=INK)
    y = 82
    ctx.ulabel(page, L, R, y, t.focus)
    ctx.box(page, L, y + 8, R, y + 40, fill=FILL, c=None, w=0)
    y += 54
    cs = L + (R - L) * 0.5
    if ctx.cfg.hours:
        ctx.ulabel(page, L, cs - 14, y, t.schedule)
        _hourly(ctx, page, L, cs - 14, y + 12, y + 22 + 11 * 24)
    else:
        ctx.ulabel(page, L, cs - 14, y, t.plan)
        ctx.writing(page, L, cs - 14, y + 22, y + 22 + 11 * 24, 24)
    ctx.ulabel(page, cs + 4, R, y, t.tasks)
    ctx.checks(page, cs + 4, R, y + 22, 11, 24)
    yb = y + 22 + 11 * 24 + 16
    ctx.ulabel(page, L, R, yb, t.notes)
    ctx.writing(page, L, R, yb + 22, ctx.bottom, 24)


def render_meeting(ctx, page, d, k):
    t, L, R = ctx.t, ctx.L, ctx.R
    n = ctx.cal.n_meetings
    which = t.meeting_1 if n == 1 else t.meeting_n.format(k=k, n=n)
    _day_header(ctx, page, d, ("meeting", k), t.meeting_title, f"{t.long_date(d)}  ·  {which}", 54, 24)
    cs = L + (R - L) * 0.5
    ctx.field(page, L, cs - 14, 82, t.f_meeting)
    ctx.field(page, cs + 4, R, 82, t.f_datetime)
    ctx.field(page, L, cs - 14, 104, t.f_attendees)
    ctx.field(page, cs + 4, R, 104, t.f_location)
    top_y = 126
    box_h = ctx.sy(top_y + 158, top=top_y) - top_y
    bot_y = top_y + box_h + 28
    ctx.ulabel(page, L, cs - 14, top_y, t.key_topics)
    ctx.box(page, L, top_y + 8, cs - 14, top_y + box_h, fill=FILL, c=None, w=0)
    ctx.ulabel(page, cs + 4, R, top_y, t.decisions)
    ctx.box(page, cs + 4, top_y + 8, R, top_y + box_h, fill=None, c=LIGHT, w=0.6)
    ctx.ulabel(page, L, cs - 14, bot_y, t.action_items)
    ctx.checks(page, L, cs - 14, bot_y + 22, int((ctx.bottom - (bot_y + 22)) // 24), 24)
    ctx.ulabel(page, cs + 4, R, bot_y, t.notes)
    ctx.box(page, cs + 4, bot_y + 8, R, ctx.bottom, fill=None, c=LIGHT, w=0.6)


def render_notes(ctx, page, d):
    t = ctx.t
    _day_header(ctx, page, d, ("notes",), t.notes_title, t.long_date(d), 54, 24)
    ctx.writing(page, ctx.L, ctx.R, 86, ctx.bottom, 24)


def render_checkin(ctx, page, wi):
    t, cal, L, R = ctx.t, ctx.cal, ctx.L, ctx.R
    ctx.chrome(page, cal.primary_month(wi))
    tabs_x = ctx.week_tabs(page, wi, "checkin")
    _week_header(ctx, page, wi, tabs_x)
    ctx.text(page, L, 56, t.checkin_sub, size=9, color=GREY)
    cs = L + (R - L) * 0.5
    bottom = ctx.bottom
    sy = lambda v: ctx.sy(v, top=76)  # noqa: E731
    # left column: labelled boxes
    left = [(76, t.achievements, FILL), (252, t.challenges, None), (410, t.notes, None)]
    for j, (ly, label, fill) in enumerate(left):
        y = sy(ly)
        end = sy(left[j + 1][0]) - 22 if j + 1 < len(left) else bottom
        ctx.ulabel(page, L, cs - 14, y, label)
        if fill:
            ctx.box(page, L, y + 8, cs - 14, end, fill=fill, c=None, w=0)
        else:
            ctx.box(page, L, y + 8, cs - 14, end, fill=None, c=LIGHT, w=0.6)
    # right column: reflection prompts
    right = [(76, t.q_well), (262, t.q_not_well), (472, t.q_better)]
    for j, (ly, q) in enumerate(right):
        y = sy(ly)
        end = sy(right[j + 1][0]) - 26 if j + 1 < len(right) else bottom
        ctx.qlabel(page, cs + 4, R, y, q)
        ctx.writing(page, cs + 4, R, y + 20, end, 24)


# page item kind -> renderer; called as RENDERERS[item[0]](ctx, page, *item[1:])
RENDERERS = {
    "index": render_index,
    "month": render_month,
    "week": render_week,
    "day": render_day,
    "notes": render_notes,
    "meeting": render_meeting,
    "checkin": render_checkin,
}
