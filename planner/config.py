"""Build configuration and presets."""
import re
from dataclasses import dataclass
from datetime import date

# Page sizes in PDF points (1 pt = 1/72 in). Tablet presets keep a 612 pt width and
# match the screen's aspect ratio, so the page fills the display with no letterboxing.
SIZES = {
    "letter":    (612, 792),   # US Letter, 8.5 x 11 in
    "a4":        (595, 842),   # ISO A4
    "eink":      (612, 816),   # 3:4 - reMarkable, Kindle Scribe, Boox Note, Supernote, iPad Pro 12.9"
    "ipad":      (612, 880),   # ~0.70 - iPad 10th gen, iPad Air, iPad Pro 11"
    "ipad-mini": (612, 932),   # ~0.66 - iPad mini
    "android":   (612, 979),   # 16:10 - Galaxy Tab S, most Android tablets
}

DAY_PAGE_PRESETS = {
    "full":     ("day", "notes", "meeting", "meeting"),
    "standard": ("day", "notes"),
    "minimal":  ("day",),
}
DAY_PAGE_KINDS = ("day", "notes", "meeting", "reading")
STYLES = ("ruled", "dots", "grid")
WEEK_STARTS = {"mon": 0, "sun": 6}
READING_PLANS = ("bible-devotional", "bible-continuous", "stoic")
READING_STYLES = ("minimal", "guided")
READING_MODES = ("compact", "page", "weekly")

# "classic" = the original planner. "focus" = a lighter edition for people who struggle to keep
# using a planner (e.g. ADHD): setup + restart pages, a Top-3 day page, a blame-free weekly
# review. See docs/focus.md for the research behind each element.
EDITIONS = ("classic", "focus")
# Defaults that depend on the edition (used when --day-pages / --hours are not given).
EDITION_DEFAULTS = {
    "classic": {"day_pages": DAY_PAGE_PRESETS["full"], "hours": None},
    "focus":   {"day_pages": DAY_PAGE_PRESETS["minimal"], "hours": (8, 20)},
}


@dataclass
class Config:
    year: int
    lang: str = "en"
    size: tuple = SIZES["letter"]
    week_start: int = 0                 # 0 = Monday (ISO weeks), 6 = Sunday
    day_pages: tuple = DAY_PAGE_PRESETS["full"]
    style: str = "ruled"
    hours: tuple = None                 # (start, end) for an hourly schedule, or None
    left_handed: bool = False
    holidays: tuple = ()                # e.g. ("BR", "BR-SP", "US-CA")
    holiday_categories: tuple = ("public",)
    output: str = None
    edition: str = "classic"
    reading: str = None                 # None/"off", or one of READING_PLANS
    reading_style: str = "minimal"      # "minimal" or "guided"
    reading_mode: str = "compact"       # "compact" (on day + weekly), "page" (daily + weekly), "weekly"

    def __post_init__(self):
        w, h = self.size
        if h / w < 1.25:
            raise ValueError(f"page {w}x{h} is too wide; the layout needs a portrait page "
                             "at least 1.25x taller than wide")
        if "day" not in self.day_pages:
            raise ValueError("day pages must include 'day' (calendars link to it)")
        if self.style not in STYLES:
            raise ValueError(f"style must be one of {', '.join(STYLES)}")
        if self.edition not in EDITIONS:
            raise ValueError(f"edition must be one of {', '.join(EDITIONS)}")
        if self.reading == "off":
            self.reading = None
        if self.reading is not None and self.reading not in READING_PLANS:
            raise ValueError(f"reading must be off or one of {', '.join(READING_PLANS)}")
        if self.reading_style not in READING_STYLES:
            raise ValueError(f"reading style must be one of {', '.join(READING_STYLES)}")
        if self.reading_mode not in READING_MODES:
            raise ValueError(f"reading mode must be one of {', '.join(READING_MODES)}")
        if "reading" in self.day_pages and not self.reading:
            raise ValueError("day pages: 'reading' requires --reading <plan>")
        if self.reading:
            if self.reading_mode == "page" and "reading" not in self.day_pages:
                self.day_pages = self.day_pages + ("reading",)
            elif "reading" in self.day_pages and self.reading_mode == "compact":
                self.reading_mode = "page"


def default_year(today=None):
    """Current year, or next year from October onward (planners are made in advance)."""
    today = today or date.today()
    return today.year + (1 if today.month >= 10 else 0)


def parse_size(s):
    s = s.strip().lower()
    if s in SIZES:
        return SIZES[s]
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*x\s*(\d+(?:\.\d+)?)", s)
    if not m:
        raise ValueError(f"unknown size {s!r}; use one of {', '.join(SIZES)} or WIDTHxHEIGHT in points")
    return float(m.group(1)), float(m.group(2))


def parse_day_pages(s):
    s = s.strip().lower()
    if s in DAY_PAGE_PRESETS:
        return DAY_PAGE_PRESETS[s]
    items = tuple(x.strip() for x in s.split(",") if x.strip())
    bad = [x for x in items if x not in DAY_PAGE_KINDS]
    if bad or not items:
        raise ValueError(f"day pages: use {', '.join(DAY_PAGE_PRESETS)} or a comma list of "
                         f"{', '.join(DAY_PAGE_KINDS)} (got {s!r})")
    if items.count("day") != 1 or items.count("notes") > 1 or items.count("reading") > 1:
        raise ValueError("day pages: include 'day' exactly once, and 'notes'/'reading' at most once")
    return items


def parse_hours(s):
    if s.strip().lower() in ("off", "none", "no"):
        return ()                       # explicit "no hourly schedule" (overrides an edition default)
    m = re.fullmatch(r"\s*(\d{1,2})\s*-\s*(\d{1,2})\s*", s)
    if not m:
        raise ValueError(f"hours must look like 7-21, or off (got {s!r})")
    a, b = int(m.group(1)), int(m.group(2))
    if not (0 <= a < b <= 23) or b - a > 17:
        raise ValueError("hours: need 0 <= start < end <= 23 and at most 18 rows (e.g. 7-21)")
    return a, b
