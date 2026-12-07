"""Page renderers. Each takes the drawing context and a fresh page."""
from datetime import date, timedelta

import pymupdf

from .draw import (FILL, GREY, INK, LIGHT, HAIR, SANS, SANS_B, SERIF, SERIF_B, SERIF_I,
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
    if ctx.cfg.edition == "focus":         # the setup page is otherwise only reachable via Restart
        w = max(70, tlen(t.restart_plan, SANS, 6.5) + 16)
        ctx.tab(page, R - w, 34, w, 16, t.restart_plan, ("setup",))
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
    if ctx.readings and ctx.cfg.reading_mode == "compact":
        card_top = ctx.bottom - 72
        ctx.writing(page, L, R, yb + 22, card_top - 12, 24)
        _compact_reading_box(ctx, page, d, card_top, ctx.bottom)
    else:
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


# ---------------------------------------------------------------------------------------------
# Focus edition (--edition focus). Each element is tied to a study in docs/focus.md; keep the
# pages sparse: the target reader is someone coming back after days or weeks away.
# ---------------------------------------------------------------------------------------------

def _page_title(ctx, page, title, sub):
    ctx.text(page, ctx.L, 50, title, font=SERIF, size=fit(title, SERIF, 26, ctx.R - ctx.L))
    ctx.text(page, ctx.L, 68, sub, size=8.5, color=GREY)


def _para(ctx, page, x0, x1, y, txt, size=8.5, lead=12, maxlines=4, color=INK):
    """Wrapped paragraph; returns the y below it."""
    for k, line in enumerate(wrap(txt, SANS, size, x1 - x0, maxlines)):
        ctx.text(page, x0, y + k * lead, line, size=size, color=color)
    return y + len(wrap(txt, SANS, size, x1 - x0, maxlines)) * lead


def render_setup(ctx, page):
    """One-off 'how I'll use this planner' page: implementation intentions for the habit itself."""
    t, L, R = ctx.t, ctx.L, ctx.R
    cs = L + (R - L) * 0.5
    ctx.chrome(page, None)
    _page_title(ctx, page, t.setup_title, t.setup_sub)
    # 1. when I open it: cue = an existing daily habit, plus an external reminder
    y = 100
    ctx.ulabel(page, L, R, y, t.s_when)
    ctx.field(page, L, R, y + 24, t.f_after)
    ctx.text(page, L, y + 40, t.f_after2, size=8, color=INK)
    ctx.field(page, L, cs - 14, y + 64, t.f_alarm)
    ctx.circle(page, cs + 8, y + 61, 3.2, color=LIGHT, w=0.7)
    ctx.text(page, cs + 16, y + 64, t.f_alarm_set, size=8, color=GREY)
    ctx.field(page, L, R, y + 88, t.f_where)
    # 2. one place
    y = 216
    ctx.ulabel(page, L, R, y, t.s_one)
    _para(ctx, page, L, R, y + 20, t.one_text, maxlines=2)
    # 3. why: wish / outcome / obstacle / if-then plan
    y = 274
    ctx.ulabel(page, L, R, y, t.s_why)
    for k, lab in enumerate((t.w_wish, t.w_outcome, t.w_obstacle)):
        yy = y + 24 + k * 44
        ctx.field(page, L, R, yy, lab)
        ctx.hline(page, L, R, yy + 22, c=HAIR, w=0.6)
    yy = y + 24 + 3 * 44
    ctx.field(page, L, cs - 14, yy, t.w_if)
    ctx.field(page, cs, R, yy, t.w_then)
    ctx.hline(page, L, R, yy + 22, c=HAIR, w=0.6)
    # 4. weekly review appointment
    y = 492
    ctx.ulabel(page, L, R, y, t.s_review)
    ctx.field(page, L, cs - 14, y + 24, t.f_review_day)
    ctx.field(page, cs, R, y + 24, t.f_review_time)
    ctx.field(page, L, R, y + 48, t.f_person)
    # 5. coping plan for the lapse
    y = 574
    ctx.ulabel(page, L, R, y, t.s_lapse)
    yb = _para(ctx, page, L, R, y + 20, t.lapse_text, maxlines=3)
    w = max(80, tlen(t.restart_title, SANS, 6.5) + 16)
    ctx.tab(page, L, yb + 2, w, 16, t.restart_title, ("restart",))
    yn = yb + 46
    ctx.ulabel(page, L, R, yn, t.notes)
    ctx.writing(page, L, R, yn + 22, ctx.bottom, 22)


def render_restart(ctx, page):
    """Blame-free re-entry page, linked from the top of every page (Ctx.chrome)."""
    t, L, R = ctx.t, ctx.L, ctx.R
    ctx.chrome(page, None)
    _page_title(ctx, page, t.restart_title, t.restart_sub)
    y = 108
    for k, step in enumerate(t.restart_steps):
        ctx.circle(page, L + 9, y - 3.5, 9, fill=FILL)
        num = str(k + 1)
        ctx.text(page, L + 9 - tlen(num, SERIF_B, 11) / 2, y, num, font=SERIF_B, size=11)
        lines = wrap(step, SANS, 10, R - L - 28, 2)
        for j, line in enumerate(lines):
            ctx.text(page, L + 28, y + j * 13, line, size=10)
        y += 26 + 13 * len(lines)
    w1 = max(70, tlen(t.restart_index, SANS, 6.5) + 16)
    w2 = max(70, tlen(t.restart_plan, SANS, 6.5) + 16)
    ctx.tab(page, L + 28, y, w1, 16, t.restart_index, ("index",))
    ctx.tab(page, L + 28 + w1 + 6, y, w2, 16, t.restart_plan, ("setup",))
    y += 52
    ctx.ulabel(page, L, R, y, t.restart_log)
    cx = L + 80
    ctx.text(page, L, y + 18, t.restart_date, size=6.5, color=GREY)
    ctx.text(page, cx + 8, y + 18, t.restart_helped, size=6.5, color=GREY)
    top = y + 24
    n = int((ctx.bottom - top) // 24)
    for i in range(1, n + 1):
        ctx.hline(page, L, R, top + i * 24, c=HAIR)
    ctx.vline(page, cx, top, top + n * 24, c=HAIR)


def render_day_focus(ctx, page, d):
    """Top 3 (with a one-task fallback), first step + when/where, schedule, parking lot."""
    t, L, R = ctx.t, ctx.L, ctx.R
    _day_header(ctx, page, d, ("day",), t.day_title(d),
                f"{t.weekdays_title[d.weekday()]}  ·  {ctx.year}", 56, 26)
    if d in ctx.hol:
        ctx.text(page, L, 70, truncate(ctx.holiday_names(d), SANS, 7.5, R - L), size=7.5, color=INK)
    # TOP 3, with estimated / real minutes
    y = 84
    ce1, ce0 = R, R - 40               # "real" column
    cr1, cr0 = R - 48, R - 88          # "est." column
    ctx.ulabel(page, L, R, y, t.top3)
    for lab, x0, x1 in ((t.est_min, cr0, cr1), (t.real_min, ce0, ce1)):
        size = fit(lab, SANS, 6.5, x1 - x0)
        ctx.text(page, x1 - tlen(lab, SANS, size), y, lab, size=size, color=GREY)
    for k in range(3):
        ry = y + 26 + k * 28
        if k == 0:
            ctx.box(page, L - 2, ry - 17, cr0 - 8, ry + 10, fill=FILL, c=None, w=0)
        ctx.text(page, L, ry, str(k + 1), font=SANS_B, size=9)
        ctx.circle(page, L + 14, ry - 3, 3.4, color=GREY, w=0.7)
        ctx.hline(page, L + 24, cr0 - 12, ry, c=LIGHT, w=0.6)
        ctx.hline(page, cr0 + 4, cr1, ry, c=LIGHT, w=0.6)
        ctx.hline(page, ce0 + 4, ce1, ry, c=LIGHT, w=0.6)
        if k == 0:
            ctx.text(page, L + 24, ry + 8, truncate(t.top1_hint, SANS, 6.5, cr0 - 36 - L),
                     size=6.5, color=GREY)
    y += 26 + 2 * 28 + 30
    ctx.field(page, L, R, y, t.f_first)
    ctx.field(page, L, R, y + 22, t.f_start)
    # schedule | if there's time + parking lot
    top = y + 50
    compact_reading = bool(ctx.readings and ctx.cfg.reading_mode == "compact")
    col_bot = ctx.sy(556 if compact_reading else 616, top=top)
    cs = L + (R - L) * 0.5
    if ctx.cfg.hours:
        ctx.ulabel(page, L, cs - 14, top, t.schedule)
        _hourly(ctx, page, L, cs - 14, top + 12, col_bot)
    else:
        ctx.ulabel(page, L, cs - 14, top, t.plan)
        ctx.writing(page, L, cs - 14, top + 22, col_bot, 24)
    ctx.ulabel(page, cs + 4, R, top, t.if_time)
    ctx.checks(page, cs + 4, R, top + 22, 5, 24)
    yp = top + 22 + 4 * 24 + 26
    ctx.ulabel(page, cs + 4, R, yp, t.parking)
    ctx.box(page, cs + 4, yp + 8, R, col_bot, fill=None, c=LIGHT, w=0.6)
    yn = col_bot + 22
    ctx.ulabel(page, L, R, yn, t.notes)
    if compact_reading:
        card_top = ctx.bottom - 68
        ctx.writing(page, L, R, yn + 22, card_top - 10, 22)
        _compact_reading_box(ctx, page, d, card_top, ctx.bottom)
    else:
        ctx.writing(page, L, R, yn + 22, ctx.bottom, 24)


def render_checkin_focus(ctx, page, wi):
    """Weekly review: days used (a count, never a streak), what worked, obstacle -> if-then plan,
    next week's Top 3, dates to copy into the days, one thing to drop."""
    t, cal, L, R = ctx.t, ctx.cal, ctx.L, ctx.R
    ctx.chrome(page, cal.primary_month(wi))
    tabs_x = ctx.week_tabs(page, wi, "checkin")
    _week_header(ctx, page, wi, tabs_x)
    ctx.text(page, L, 56, f"{t.checkin_sub}  ·  {t.ci_fresh}", size=9, color=GREY)
    cs = L + (R - L) * 0.5
    sy = lambda v: ctx.sy(v, top=80)  # noqa: E731
    # left column
    y = 84
    ctx.text(page, L, y, t.ci_days_a, size=8.5)
    bx = L + tlen(t.ci_days_a, SANS, 8.5) + 6
    ctx.box(page, bx, y - 11, bx + 26, y + 4, fill=FILL, c=None, w=0)
    ctx.text(page, bx + 32, y, t.ci_days_b, size=8.5)
    ctx.text(page, L, y + 14, t.ci_days_c, size=7, color=GREY)
    blocks = [(126, t.ci_worked, "u"), (346, t.ci_obstacle, "u"), (556, t.ci_ifthen, "q")]
    for j, (ly, label, kind) in enumerate(blocks):
        yy = sy(ly)
        end = sy(blocks[j + 1][0]) - 24 if j + 1 < len(blocks) else ctx.bottom
        (ctx.ulabel if kind == "u" else ctx.qlabel)(page, L, cs - 14, yy, label)
        ctx.writing(page, L, cs - 14, yy + 22, end, 24)
    # right column
    ctx.ulabel(page, cs + 4, R, 76, t.ci_next)
    for k in range(3):
        ry = 102 + k * 26
        ctx.text(page, cs + 4, ry, str(k + 1), font=SANS_B, size=9)
        ctx.hline(page, cs + 16, R, ry, c=LIGHT, w=0.6)
    yd = sy(200)
    yx = sy(470)
    ctx.ulabel(page, cs + 4, R, yd, t.ci_dates)
    ctx.writing(page, cs + 4, R, yd + 22, yx - 24, 24)
    ctx.ulabel(page, cs + 4, R, yx, t.ci_drop)
    ctx.box(page, cs + 4, yx + 8, R, yx + 46, fill=FILL, c=None, w=0)
    yn = yx + 70
    ctx.ulabel(page, cs + 4, R, yn, t.notes)
    ctx.writing(page, cs + 4, R, yn + 22, ctx.bottom, 24)


# ---------------------------------------------------------------------------------------------
# Daily & weekly readings (--reading bible-devotional | bible-continuous | stoic)
# ---------------------------------------------------------------------------------------------

def _format_ref(ref, source_short):
    return f"{ref}  ·  {source_short}" if source_short else ref


def _compact_reading_box(ctx, page, d, y0, y1):
    """Compact daily verse/quote card at the bottom of a day page."""
    t, L, R = ctx.t, ctx.L, ctx.R
    rd = ctx.readings
    entry = rd.daily(d)
    ctx.box(page, L, y0, R, y1, fill=FILL, c=None, w=0)
    ctx.vline(page, L, y0, y1, c=INK, w=1.8)
    pad_x = 10
    ref_str = _format_ref(entry["ref"], rd.source_short)
    ref_w = tlen(ref_str, SANS, 7)
    if entry.get("reading"):
        hdr = f"{t.reading_today} {entry['reading']}"
    else:
        hdr = t.reading_compact_bible if rd.kind == "bible" else t.reading_compact_stoic
    hdr_max = max(60, (R - L) - 2 * pad_x - ref_w - 10)
    ctx.text(page, L + pad_x, y0 + 12, truncate(hdr, SANS_B, 7, hdr_max),
             font=SANS_B, size=7, color=GREY)
    ctx.text(page, R - pad_x - ref_w, y0 + 12, ref_str, size=7, color=GREY)
    maxw = ((R - L) - 2 * pad_x) * 0.93
    maxlines = max(2, int((y1 - y0 - 20) // 12))
    lines = wrap(entry["text"], SERIF_I, 9.5, maxw, min(3, maxlines))
    for k, line in enumerate(lines):
        ctx.text(page, L + pad_x, y0 + 27 + k * 12.5, line, font=SERIF_I, size=9.5, color=INK)


def _passage_card(ctx, page, y0, text, ref, source_short, font_size=11, lead=15.5, maxlines=10):
    """Framed quote card with left accent bar; returns y below the card."""
    L, R = ctx.L, ctx.R
    pad_x, pad_top, pad_bot = 14, 16, 12
    maxw = (R - L) - 2 * pad_x
    lines = wrap(text, SERIF_I, font_size, maxw * 0.93, maxlines)
    ref_str = _format_ref(ref, source_short)
    h = pad_top + len(lines) * lead + 14 + pad_bot
    y1 = y0 + h
    ctx.box(page, L, y0, R, y1, fill=FILL, c=None, w=0)
    ctx.vline(page, L, y0, y1, c=INK, w=2.0)
    for k, line in enumerate(lines):
        ctx.text(page, L + pad_x, y0 + pad_top + 6 + k * lead, line,
                 font=SERIF_I, size=font_size, color=INK)
    ref_size = fit(ref_str, SANS, 8, maxw)
    ctx.text(page, R - pad_x - tlen(ref_str, SANS, ref_size), y1 - pad_bot,
             ref_str, size=ref_size, color=GREY)
    return y1


def _reflection_area(ctx, page, y_start, style, kind):
    """Draw either a single minimal reflection area or 3 themed guided sections."""
    t, L, R, bottom = ctx.t, ctx.L, ctx.R, ctx.bottom
    if style != "guided" or bottom - y_start < 180:
        ctx.ulabel(page, L, R, y_start, t.reflection)
        ctx.writing(page, L, R, y_start + 22, bottom, 24)
        return
    if kind == "stoic":
        labels = (t.g_stoic_1, t.g_stoic_2, t.g_stoic_3)
    else:
        labels = (t.g_bible_1, t.g_bible_2, t.g_bible_3)
    avail = bottom - y_start
    gap = 20
    # 38% / 36% / 26% split across the available height
    h1 = int((avail - 2 * gap) * 0.38)
    h2 = int((avail - 2 * gap) * 0.36)
    y1 = y_start
    y2 = y1 + h1 + gap
    y3 = y2 + h2 + gap
    ctx.ulabel(page, L, R, y1, labels[0])
    ctx.writing(page, L, R, y1 + 20, y2 - gap, 24)
    ctx.ulabel(page, L, R, y2, labels[1])
    ctx.writing(page, L, R, y2 + 20, y3 - gap, 24)
    ctx.ulabel(page, L, R, y3, labels[2])
    ctx.box(page, L, y3 + 8, R, bottom, fill=None, c=LIGHT, w=0.6)
    ctx.writing(page, L + 6, R - 6, y3 + 26, bottom - 6, 22)


def render_reading(ctx, page, d):
    """Dedicated daily reading & reflection page."""
    t, L, R = ctx.t, ctx.L, ctx.R
    rd = ctx.readings
    entry = rd.daily(d)
    title = t.reading_title_bible if rd.kind == "bible" else t.reading_title_stoic
    _day_header(ctx, page, d, ("reading",), title, t.long_date(d), 54, 20)
    y = 82
    if entry.get("reading"):
        ctx.text(page, L, y + 2, t.reading_today, size=8, color=GREY)
        rx = L + tlen(t.reading_today, SANS, 8) + 6
        ctx.text(page, rx, y + 2, truncate(entry["reading"], SANS_B, 9, R - rx - 20),
                 font=SANS_B, size=9, color=INK)
        ctx.circle(page, R - 6, y - 1, 3.6, color=LIGHT, w=0.7)
        ctx.hline(page, L, R, y + 8, c=HAIR, w=0.5)
        y += 20
    card_bot = _passage_card(ctx, page, y, entry["text"], entry["ref"], rd.source_short,
                             font_size=11, lead=15.5, maxlines=9)
    _reflection_area(ctx, page, card_bot + 24, ctx.cfg.reading_style, rd.kind)


def render_reading_week(ctx, page, wi):
    """Dedicated weekly deeper reading & reflection page."""
    t, cal, L, R = ctx.t, ctx.cal, ctx.L, ctx.R
    rd = ctx.readings
    wk = rd.weekly(wi)
    ctx.chrome(page, cal.primary_month(wi))
    tabs_x = ctx.week_tabs(page, wi, "reading_week")
    _week_header(ctx, page, wi, tabs_x)
    sub_kind = t.reading_week_sub_bible if rd.kind == "bible" else t.reading_week_sub_stoic
    sub = f"{sub_kind}  ·  {wk['theme']}"
    ctx.text(page, L, 56, truncate(sub, SANS, 9, R - L), size=9, color=GREY)
    card_bot = _passage_card(ctx, page, 72, wk["text"], wk["ref"], rd.source_short,
                             font_size=10, lead=14, maxlines=14)
    y = card_bot + 20
    if wk.get("plan"):
        ctx.ulabel(page, L, R, y, t.reading_plan_week)
        items = wk["plan"][:7]
        cw = (R - L) / max(1, len(items))
        for k, item in enumerate(items):
            cx = L + k * cw
            wd = t.wd3[t.wd_col(k)]
            ctx.circle(page, cx + 4, y + 16, 3.0, color=LIGHT, w=0.7)
            ctx.text(page, cx + 11, y + 19, wd, font=SANS_B, size=6.5, color=GREY)
            ctx.text(page, cx + 2, y + 31, truncate(item, SANS, 6.8, cw - 6), size=6.8, color=INK)
        y += 50
    _reflection_area(ctx, page, y, ctx.cfg.reading_style, rd.kind)


# page item kind -> renderer; called as RENDERERS[item[0]](ctx, page, *item[1:])
RENDERERS = {
    "index": render_index,
    "month": render_month,
    "week": render_week,
    "day": render_day,
    "notes": render_notes,
    "meeting": render_meeting,
    "reading": render_reading,
    "checkin": render_checkin,
    "reading_week": render_reading_week,
}

FOCUS_RENDERERS = {**RENDERERS, "day": render_day_focus, "checkin": render_checkin_focus,
                   "setup": render_setup, "restart": render_restart}


def renderers_for(cfg):
    """The kind -> renderer map for this configuration's edition."""
    return FOCUS_RENDERERS if cfg.edition == "focus" else RENDERERS
