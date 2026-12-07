"""Daily and weekly reading datasets (Bible devotional, Bible continuous, Stoic)."""
import json
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data" / "readings"


def easter_date(year: int) -> date:
    """Gregorian Easter Sunday (Anonymous / Meeus-Jones-Butcher algorithm)."""
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return date(year, month, day)


@lru_cache(maxsize=16)
def _load_json(plan: str, lang: str) -> dict:
    path = DATA_DIR / f"{plan}_{lang}.json"
    if not path.exists():
        raise ValueError(f"unknown reading dataset: {plan!r} ({lang})")
    return json.loads(path.read_text(encoding="utf-8"))


class ReadingPlan:
    """Loaded reading plan for a specific year and language."""

    def __init__(self, plan: str, lang: str, year: int):
        data = _load_json(plan, lang)
        self.plan = plan
        self.lang = lang
        self.year = year
        self.kind = data["kind"]                      # "bible" or "stoic"
        self.source_short = data.get("source_short", "")
        self.source = data.get("source", "")
        self._daily = data["daily"]
        self._weekly = data["weekly"]
        self._overrides = {}
        special = data.get("special") or {}
        if special:
            easter = easter_date(year)
            if "easter" in special:
                self._overrides[easter] = special["easter"]
            if "good_friday" in special:
                self._overrides[easter - timedelta(days=2)] = special["good_friday"]

    def daily(self, d: date) -> dict:
        """Return {'ref': ..., 'text': ..., ('reading': ...)} for date `d`."""
        if d in self._overrides:
            return self._overrides[d]
        return self._daily[f"{d.month:02d}-{d.day:02d}"]

    def weekly(self, wi: int) -> dict:
        """Return {'theme': ..., 'ref': ..., 'text': ..., ('plan': [...])} for week index `wi`."""
        return self._weekly[wi % len(self._weekly)]


def load_readings(plan: str | None, lang: str, year: int) -> ReadingPlan | None:
    if not plan or plan == "off":
        return None
    return ReadingPlan(plan, lang, year)
