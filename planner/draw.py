"""Drawing context and primitives shared by all page renderers."""
import math
from datetime import timedelta

import pymupdf

from .i18n import safe_text

MARGIN = 36
TAB_W = 26
INK   = (0.18, 0.18, 0.18)
GREY  = (0.45, 0.45, 0.45)
LIGHT = (0.72, 0.72, 0.72)
HAIR  = (0.82, 0.82, 0.82)
FILL  = (0.92, 0.92, 0.90)
DOT   = (0.78, 0.78, 0.78)
SERIF, SERIF_B, SERIF_I = "times-roman", "times-bold", "times-italic"
SANS, SANS_B = "helv", "hebo"
LETTER_H = 792          # reference height the layout was designed on


def tlen(t, f, s):
    return pymupdf.get_text_length(t, fontname=f, fontsize=s)


def fit(t, f, s, maxw):
    """Font size <= s that makes `t` fit in `maxw`."""
    w = tlen(t, f, s)
    return s if w <= maxw or w == 0 else s * maxw / w


def truncate(t, f, s, maxw):
    if tlen(t, f, s) <= maxw:
        return t
    while t and tlen(t + "...", f, s) > maxw:
        t = t[:-1]
    return t.rstrip() + "..."


def wrap(t, f, s, maxw, maxlines):
    words, lines, cur = t.split(), [], ""
    for w in words:
        nxt = f"{cur} {w}".strip()
        if tlen(nxt, f, s) <= maxw or not cur:
            cur = nxt
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > maxlines:
        lines = lines[:maxlines]
        lines[-1] = lines[-1] + " ..."
    return [truncate(x, f, s, maxw) for x in lines]


class Ctx:
    """Everything a renderer needs: config, locale, calendar, holidays and page geometry."""

    def __init__(self, cfg, loc, cal, hol, links=True, readings=None):
        self.cfg, self.t, self.cal, self.hol = cfg, loc, cal, hol
        self.readings = readings
        self.links = links                  # False for single-page previews (no targets exist)
        self.year = cfg.year
        self.W, self.H = cfg.size
        if cfg.left_handed:
            self.tab_x0 = 0
            self.L, self.R = TAB_W + MARGIN, self.W - 24
            self.gutter = (TAB_W, TAB_W + MARGIN)
        else:
            self.tab_x0 = self.W - TAB_W
            self.L, self.R = MARGIN, self.W - TAB_W - 12
            self.gutter = (0, MARGIN)
        self.bottom = self.H - MARGIN
        self._pattern_src = {}

    # ---- scaling helpers: keep Letter output identical, stretch on taller pages ----
    def sy(self, y, top=0):
        """Map a y designed for Letter onto this page, anchored at `top`."""
        return top + (y - top) * (self.H - MARGIN - top) / (LETTER_H - MARGIN - top)

    # ---- page lifecycle: all vector drawing on a page goes into one Shape ----
    # (PyMuPDF rewrites the content stream on every page.draw_*/insert_text call, which made
    # a full-year build take minutes; batching into a single Shape is ~10x faster.)
    def begin(self, page):
        self.sh = page.new_shape()

    def end(self):
        self.sh.commit()
        self.sh = None

    # ---- text ----
    def text(self, page, x, y, s, font=SANS, size=8, color=INK):
        self.sh.insert_text(pymupdf.Point(x, y), safe_text(s), fontname=font, fontsize=size, color=color)

    # ---- primitives ----
    def hline(self, page, x0, x1, y, c=HAIR, w=0.5):
        self.sh.draw_line(pymupdf.Point(x0, y), pymupdf.Point(x1, y))
        self.sh.finish(color=c, width=w, closePath=False)

    def vline(self, page, x, y0, y1, c=HAIR, w=0.5):
        self.sh.draw_line(pymupdf.Point(x, y0), pymupdf.Point(x, y1))
        self.sh.finish(color=c, width=w, closePath=False)

    def box(self, page, x0, y0, x1, y1, fill=None, c=LIGHT, w=0.6):
        self.sh.draw_rect(pymupdf.Rect(x0, y0, x1, y1))
        self.sh.finish(color=c, fill=fill, width=w)

    def circle(self, page, cx, cy, r, color=None, fill=None, w=1):
        self.sh.draw_circle(pymupdf.Point(cx, cy), r)
        self.sh.finish(color=color, fill=fill, width=w)

    def restart_icon(self, page, cx, cy, r=4.6, color=INK, w=0.9):
        """Circular arrow (vector; the fonts have no glyph for it): an arc that runs
        counter-clockwise from the top round to the right side, with an arrowhead at its end."""
        def pt(deg, rad=r):
            a = math.radians(deg)
            return pymupdf.Point(cx + rad * math.cos(a), cy - rad * math.sin(a))
        sh = self.sh
        sh.draw_polyline([pt(a) for a in range(100, 381, 10)])
        sh.finish(color=color, width=w, closePath=False)
        end = math.radians(380)
        tx, ty = -math.sin(end), -math.cos(end)        # on-screen tangent (y grows downward)
        e = pt(380)
        tip = pymupdf.Point(e.x + tx * 1.6, e.y + ty * 1.6)
        nx, ny = -ty, tx
        sh.draw_polyline([pymupdf.Point(tip.x - tx * 3 + nx * 2.4, tip.y - ty * 3 + ny * 2.4), tip,
                          pymupdf.Point(tip.x - tx * 3 - nx * 2.4, tip.y - ty * 3 - ny * 2.4)])
        sh.finish(color=color, width=w, closePath=False)

    def link(self, page, rect, target):
        if not self.links:
            return
        page.insert_link({"kind": pymupdf.LINK_GOTO, "from": rect,
                          "page": self.cal.pno(target), "to": pymupdf.Point(0, 0)})

    def ulabel(self, page, x0, x1, y, txt, size=8):
        self.text(page, x0, y, txt, size=fit(txt, SANS, size, x1 - x0), color=INK)
        self.hline(page, x0, x1, y + 4, c=INK, w=0.8)

    def qlabel(self, page, x0, x1, y, txt, size=8):  # question-style label (sentence case)
        self.text(page, x0, y, txt, size=fit(txt, SANS, size, x1 - x0), color=INK)
        self.hline(page, x0, x1, y + 4, c=GREY, w=0.6)

    def checks(self, page, x0, x1, y0, n, gap=24):
        for i in range(n):
            y = y0 + i * gap
            self.circle(page, x0 + 4, y - 3, 3.2, color=LIGHT, w=0.7)
            self.hline(page, x0 + 14, x1, y, HAIR)

    def field(self, page, x0, x1, y, label):
        self.text(page, x0, y, label, size=8, color=GREY)
        self.hline(page, x0 + tlen(label, SANS, 8) + 6, x1, y + 1, c=HAIR, w=0.6)

    # ---- writing areas: ruled / dots / grid ----
    def writing(self, page, x0, x1, y0, y1, gap=24):
        style = self.cfg.style
        if style == "ruled":
            y = y0
            while y <= y1:
                self.hline(page, x0, x1, y, HAIR)
                y += gap
            return
        s = gap / 2
        if style == "grid":
            sh = self.sh
            # stretch the cell size slightly (<5%) so the grid fills the area exactly
            nx, ny = max(1, round((x1 - x0) / s)), max(1, round((y1 - y0) / s))
            sx, sy = (x1 - x0) / nx, (y1 - y0) / ny
            for i in range(nx + 1):
                sh.draw_line((x0 + i * sx, y0), (x0 + i * sx, y1))
            for j in range(ny + 1):
                sh.draw_line((x0, y0 + j * sy), (x1, y0 + j * sy))
            sh.finish(color=HAIR, width=0.35, closePath=False)
            return
        # dots: one shared Form XObject per spacing, shown clipped into each area
        pad = 2
        src = self._dot_pattern(s)
        w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
        page.show_pdf_page(pymupdf.Rect(x0 - pad, y0 - pad, x0 - pad + w, y0 - pad + h),
                           src, 0, clip=pymupdf.Rect(0, 0, w, h))

    def _dot_pattern(self, s):
        if s not in self._pattern_src:
            doc = pymupdf.open()
            pg = doc.new_page(width=self.W + 10, height=self.H + 10)
            sh = pg.new_shape()
            y = 2.0
            while y <= self.H + 8:
                x = 2.0
                while x <= self.W + 8:
                    sh.draw_line((x, y), (x, y))
                    x += s
                y += s
            sh.finish(color=DOT, width=1.3, lineCap=1)
            sh.commit()
            self._pattern_src[s] = doc
        return self._pattern_src[s]

    # ---- navigation chrome ----
    def tab(self, page, x0, y0, w, h, label, target, active=False):
        self.box(page, x0, y0, x0 + w, y0 + h, fill=FILL if active else None, c=LIGHT, w=0.6)
        size = fit(label, SANS, 6.5, w - 4)
        self.text(page, x0 + (w - tlen(label, SANS, size)) / 2, y0 + h / 2 + 2.3, label,
                  size=size, color=INK if active else GREY)
        self.link(page, pymupdf.Rect(x0, y0, x0 + w, y0 + h), target)

    def chrome(self, page, active_month=None):
        """Month tab column (right, or left when left-handed) + home button."""
        x0, x1 = self.tab_x0, self.tab_x0 + TAB_W
        top = 58
        th = (self.H - top) / 12
        for i, mm in enumerate(self.t.mon3):
            y = top + i * th
            if active_month == i + 1:
                self.box(page, x0, y, x1, y + th, fill=FILL, c=None, w=0)
            self.hline(page, x0, x1, y, c=HAIR, w=0.4)
            self.text(page, x0 + 6, y + th / 2 + 3, mm, size=6.5,
                      color=INK if active_month == i + 1 else GREY)
            self.link(page, pymupdf.Rect(x0, y, x1, y + th), ("month", i + 1))
        self.vline(page, x0 if not self.cfg.left_handed else x1, 0, self.H, c=LIGHT, w=0.6)
        cx = x0 + TAB_W / 2  # home icon: three short bars
        for yy in (12.5, 16, 19.5):
            self.hline(page, cx - 5, cx + 5, yy, c=INK, w=0.9)
        if self.cfg.edition == "focus":
            # focus edition: a "restart" button under the home icon, on every page
            self.restart_icon(page, cx, 41)
            self.link(page, pymupdf.Rect(x0, 0, x1, 29), ("index",))
            self.link(page, pymupdf.Rect(x0, 29, x1, top), ("restart",))
        else:
            self.link(page, pymupdf.Rect(x0, 0, x1, top), ("index",))

    def daystrip(self, page, mo, active_day=None):
        from datetime import date
        L, R = self.L, self.R
        sw = (R - L) / 31
        for day in range(1, self.cal.ndays(mo) + 1):
            cx = L + (day - 0.5) * sw
            cy = 20
            d = date(self.year, mo, day)
            if day == active_day:
                self.circle(page, cx, cy - 2, 7, fill=(0.20, 0.22, 0.20))
                self.text(page, cx - (2.5 if day < 10 else 5), cy + 1, str(day), size=6.5, color=(1, 1, 1))
            else:
                self.text(page, cx - (2.5 if day < 10 else 5), cy + 1, str(day), size=6.5,
                          color=INK if d in self.hol else GREY)
            if d in self.hol:
                self.circle(page, cx, cy + 5, 0.9, fill=INK)
            self.link(page, pymupdf.Rect(cx - sw / 2, 8, cx + sw / 2, 30), ("day", d))

    def weekstrip(self, page, d):
        """Top strip = the 7 days of d's week; tap to jump within the week. Returns week index."""
        wi = self.cal.week_index_of(d)
        L, R = self.L, self.R
        cw = (R - L) / 7
        for i, dd in enumerate(self.cal.days_of_week(wi)):
            cx = L + i * cw
            if dd == d:
                self.box(page, cx + 3, 7, cx + cw - 3, 31, fill=FILL, c=None, w=0)
            lab = self.t.wd3[dd.weekday()]
            self.text(page, cx + (cw - tlen(lab, SANS, 6)) / 2, 16, lab, size=6, color=GREY)
            self.text(page, cx + (cw - tlen(str(dd.day), SANS, 9)) / 2, 28, str(dd.day), size=9,
                      color=INK if dd.year == self.year else LIGHT)
            if dd in self.hol:
                self.circle(page, cx + cw / 2 + tlen(str(dd.day), SANS, 9) / 2 + 3, 21, 1.0, fill=INK)
            if dd.year == self.year:
                self.link(page, pymupdf.Rect(cx, 6, cx + cw, 32), ("day", dd))
        return wi

    def day_tabbar(self, page, d, wi, active):
        """Header tab bar shared by the per-day pages. `active` is a day-kind tuple."""
        t, cal = self.t, self.cal
        tabs = [(t.tab_week_plan, ("week", wi), False, 64)]
        if len(cal.day_kinds) > 1:
            for kind in cal.day_kinds:
                if kind[0] == "day":
                    label = t.tab_day
                elif kind[0] == "notes":
                    label = t.tab_notes
                elif kind[0] == "reading":
                    label = t.tab_reading
                else:
                    label = t.tab_meeting if cal.n_meetings == 1 else f"{t.tab_meeting} {kind[1]}"
                tabs.append((label, (kind[0], d) + kind[1:], kind == active, 46))
        g = 6
        widths = [max(mw, tlen(lab, SANS, 6.5) + 12) for lab, _, _, mw in tabs]
        x = self.R - sum(widths) - g * (len(tabs) - 1)
        for (lab, target, act, _), w in zip(tabs, widths):
            self.tab(page, x, 50, w, 15, lab, target, active=act)
            x += w + g
        return self.R - sum(widths) - g * (len(tabs) - 1)

    def week_tabs(self, page, wi, active):
        t = self.t
        if not self.cal.has_weekly_reading:
            w2 = max(74, tlen(t.tab_checkin, SANS, 6.5) + 12)
            w1 = max(72, tlen(t.tab_planner, SANS, 6.5) + 12)
            x2 = self.R - w2
            x1 = x2 - 4 - w1
            self.tab(page, x1, 26, w1, 16, t.tab_planner, ("week", wi), active=(active == "week"))
            self.tab(page, x2, 26, w2, 16, t.tab_checkin, ("checkin", wi), active=(active == "checkin"))
            return x1
        tabs = [
            (t.tab_planner, ("week", wi), active == "week", 62),
            (t.tab_reading_week, ("reading_week", wi), active == "reading_week", 62),
            (t.tab_checkin, ("checkin", wi), active == "checkin", 62),
        ]
        g = 4
        widths = [max(mw, tlen(lab, SANS, 6.5) + 10) for lab, _, _, mw in tabs]
        x0 = self.R - sum(widths) - g * (len(tabs) - 1)
        x = x0
        for (lab, target, act, _), w in zip(tabs, widths):
            self.tab(page, x, 26, w, 16, lab, target, active=act)
            x += w + g
        return x0

    def holiday_names(self, d):
        return " / ".join(self.hol.get(d, []))


def week_bounds(cal, wi):
    mon = cal.weeks[wi]
    return mon, mon + timedelta(days=6)
