"""Tests: calendar logic for many years (fast) + a few full builds (~30-50 s each)."""
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from planner import Config, build_doc  # noqa: E402
from planner.config import (SIZES, default_year, parse_day_pages, parse_hours,  # noqa: E402
                            parse_size)
from planner.i18n import Locale, check_all_locales, safe_text, GlyphError  # noqa: E402
from planner.weeks import Calendar  # noqa: E402


# ---------------- fast: calendar / config / i18n ----------------

@pytest.mark.parametrize("ws", [0, 6])
@pytest.mark.parametrize("year", range(2020, 2041))
def test_every_day_has_pages(year, ws):
    cal = Calendar(year, ws)
    d = date(year, 1, 1)
    while d.year == year:
        for kind in cal.day_kinds:
            cal.pno((kind[0], d) + kind[1:])           # KeyError = missing page
        wi = cal.week_index_of(d)
        assert d in cal.days_of_week(wi)
        d += timedelta(days=1)
    days = [it for it in cal.order if it[0] == "day"]
    assert len(days) == (date(year, 12, 31) - date(year, 1, 1)).days + 1
    assert all(w.weekday() == ws for w in cal.weeks)


def test_iso_week_numbers_2027():
    cal = Calendar(2027, 0)
    assert cal.weeks[0] == date(2026, 12, 28)
    assert cal.week_number(0) == 53                # Jan 1-3 2027 belong to ISO week 53 of 2026
    assert cal.week_number(1) == 1
    assert cal.primary_month(0) == 1               # clamped into the year


def test_sunday_week_numbers():
    cal = Calendar(2027, 6)
    assert cal.weeks[0] == date(2026, 12, 27)
    assert cal.week_number(0) == 1


def test_day_pages_parsing():
    assert parse_day_pages("full") == ("day", "notes", "meeting", "meeting")
    assert parse_day_pages("minimal") == ("day",)
    assert parse_day_pages("day, meeting") == ("day", "meeting")
    for bad in ("notes", "day,day", "day,foo"):
        with pytest.raises(ValueError):
            parse_day_pages(bad)
    cal = Calendar(2027, 0, ("day", "meeting", "meeting", "meeting"))
    assert cal.n_meetings == 3 and cal.day_kinds[-1] == ("meeting", 3)


def test_size_hours_year():
    assert parse_size("ipad") == SIZES["ipad"]
    assert parse_size("600x900") == (600.0, 900.0)
    with pytest.raises(ValueError):
        parse_size("huge")
    with pytest.raises(ValueError):
        Config(year=2027, size=(800, 600))        # landscape not supported
    assert parse_hours("7-21") == (7, 21)
    with pytest.raises(ValueError):
        parse_hours("21-7")
    assert default_year(date(2026, 12, 1)) == 2027
    assert default_year(date(2026, 3, 1)) == 2026


def test_locales_are_drawable():
    check_all_locales()                            # every drawn string is Latin-1
    assert safe_text("Jan 1 – 3") == "Jan 1 - 3"
    with pytest.raises(GlyphError):
        safe_text("≡", strict=True)
    pt, es = Locale("pt"), Locale("es", 6)
    assert pt.day_title(date(2027, 3, 5)) == "5 DE MARÇO"
    assert es.week_range(date(2027, 9, 26), date(2027, 10, 2)) == "26 SEP AL 2 OCT"
    assert es.wd1_cols() == "DLMXJVS"


# ---------------- full builds ----------------

def _links_ok(doc):
    n = doc.page_count
    for page in doc:
        for link in page.get_links():
            assert 0 <= link["page"] < n, f"page {page.number}: bad link target {link['page']}"


def _text(doc, pno):
    return doc[pno].get_text()


@pytest.fixture(scope="module")
def pt_full():
    pytest.importorskip("holidays")
    return build_doc(Config(year=2027, lang="pt", holidays=("BR",)))


@pytest.mark.slow
def test_pt_full(pt_full):
    doc, st = pt_full
    assert st["pages"] == 1 + 12 + 53 * 2 + 365 * 4
    _links_ok(doc)
    toc = doc.get_toc()
    assert toc[0][1] == "Índice 2027"
    assert "MARÇO" in _text(doc, 3)
    tir = next(t for t in toc if t[1].startswith("21 qua abr"))
    assert "Tiradentes" in tir[1]
    assert "Tiradentes" in _text(doc, tir[2] - 1)          # shown on the day page
    assert "Natal" in _text(doc, 0)                         # listed on the index
    assert "Carnaval" not in _text(doc, 0)                  # 'optional' category not requested
    assert "SEMANA 53" in _text(doc, 13)                    # first week of 2027 is ISO W53


@pytest.fixture(scope="module")
def es_ipad():
    return build_doc(Config(year=2027, lang="es", size=SIZES["ipad"], week_start=6, left_handed=True,
                            style="dots", hours=(7, 21), day_pages=("day", "notes")))


@pytest.mark.slow
def test_es_ipad(es_ipad):
    doc, st = es_ipad
    assert st["pages"] == 1 + 12 + 53 * 2 + 365 * 2
    assert doc[0].rect.height == SIZES["ipad"][1]
    _links_ok(doc)
    assert "MIÉRCOLES" in _text(doc, 1)
    day = _text(doc, 14)
    assert "1 DE ENERO" in day and "AGENDA" in day and "21" in day


@pytest.fixture(scope="module")
def en_minimal():
    return build_doc(Config(year=2028, size=SIZES["android"], style="grid", day_pages=("day",)))


@pytest.mark.slow
def test_en_minimal_leap_year(en_minimal):
    doc, st = en_minimal
    assert st["pages"] == 1 + 12 + 53 * 2 + 366
    _links_ok(doc)
    assert any("29 Tue Feb" in t[1] for t in doc.get_toc())


# ---------------- focus edition ----------------

def test_focus_order_and_classic_unchanged():
    classic = Calendar(2026, 0)
    assert len(classic.order) == 1 + 12 + 53 * 2 + 365 * 4        # the original 2026 planner
    assert ("setup",) not in classic.order
    focus = Calendar(2027, 0, ("day",), "focus")
    assert focus.order[:13] == classic.order[:13]
    assert focus.order[13:15] == [("setup",), ("restart",)]     # after index + 12 months
    assert [it for it in focus.order if it[0] == "month"] == [("month", m) for m in range(1, 13)]
    assert len(focus.order) == len(Calendar(2027, 0, ("day",)).order) + 2


def test_focus_cli_defaults():
    from planner.cli import config_from_args, make_parser
    p = make_parser()
    c = config_from_args(p.parse_args(["--edition", "focus"]))
    assert c.edition == "focus" and c.day_pages == ("day",) and c.hours == (8, 20)
    c = config_from_args(p.parse_args(["--edition", "focus", "--day-pages", "standard", "--hours", "off"]))
    assert c.day_pages == ("day", "notes") and not c.hours
    c = config_from_args(p.parse_args([]))
    assert c.edition == "classic" and c.day_pages == ("day", "notes", "meeting", "meeting") and c.hours is None
    with pytest.raises(ValueError):
        Config(year=2027, edition="adhd")


@pytest.mark.parametrize("lang", ["en", "pt", "es"])
def test_focus_previews_render(lang):
    from planner.preview import available_kinds, render_preview
    cfg = Config(year=2027, lang=lang, edition="focus", day_pages=("day",), hours=(8, 20),
                 size=SIZES["android"], left_handed=True)
    _, pngs = render_preview(cfg, dpi=40)
    assert list(pngs) == available_kinds(("day",), "focus")
    assert {"setup", "restart"} <= set(pngs)


@pytest.fixture(scope="module")
def pt_focus():
    pytest.importorskip("holidays")
    return build_doc(Config(year=2027, lang="pt", holidays=("BR",), edition="focus",
                            day_pages=("day",), hours=(8, 20)))


@pytest.mark.slow
def test_pt_focus(pt_focus):
    doc, st = pt_focus
    assert st["pages"] == 1 + 12 + 2 + 53 * 2 + 365
    _links_ok(doc)
    toc = doc.get_toc()
    assert [t[1] for t in toc[13:15]] == ["Como vou usar este planner", "Recomeçar"]
    assert "COMO VOU USAR ESTE PLANNER" in _text(doc, 13)
    assert "RECOMEÇAR" in _text(doc, 14)
    # every page links back to the restart page (top of the tab column)
    for pno in (0, 5, 15, 16, 200, doc.page_count - 1):
        assert 14 in [lk["page"] for lk in doc[pno].get_links()], pno
    assert 13 in [lk["page"] for lk in doc[0].get_links()]         # index -> "MEU PLANO" (setup)
    tir = next(t for t in toc if t[1].startswith("21 qua abr"))
    day = _text(doc, tir[2] - 1)
    assert "Tiradentes" in day and "TOP 3" in day and "ESTACIONAR" in day
    assert "Semana nova, começo novo." in _text(doc, 19)    # first check-in: W53 + Jan 1-3 = pages 15-18


# ---------------- daily & weekly readings ----------------

@pytest.mark.parametrize("plan", ["bible-devotional", "bible-continuous", "stoic"])
@pytest.mark.parametrize("lang", ["en", "pt", "es"])
def test_reading_datasets_complete_and_drawable(plan, lang):
    from planner.readings import load_readings
    rd = load_readings(plan, lang, 2027)
    assert rd is not None
    assert len(rd._daily) == 366
    assert len(rd._weekly) == 53
    d = date(2024, 1, 1)
    while d.year == 2024:
        entry = rd.daily(d)
        assert entry["ref"] and entry["text"]
        safe_text(entry["ref"], strict=True)
        safe_text(entry["text"], strict=True)
        if entry.get("reading"):
            safe_text(entry["reading"], strict=True)
        d += timedelta(days=1)
    for wi in range(53):
        wk = rd.weekly(wi)
        assert wk["theme"] and wk["ref"] and wk["text"]
        safe_text(wk["theme"], strict=True)
        safe_text(wk["ref"], strict=True)
        safe_text(wk["text"], strict=True)
        for item in wk.get("plan", ()):
            safe_text(item, strict=True)


def test_reading_easter_override_and_config():
    from planner.readings import easter_date, load_readings
    assert easter_date(2027) == date(2027, 3, 28)
    rd = load_readings("bible-devotional", "pt", 2027)
    assert "Isaías 53:5" in rd.daily(date(2027, 3, 26))["ref"]
    assert "João 11:25-26" in rd.daily(date(2027, 3, 28))["ref"]

    # config rules
    with pytest.raises(ValueError):
        Config(year=2027, day_pages=("day", "reading"))       # missing reading plan
    with pytest.raises(ValueError):
        Config(year=2027, reading="unknown")
    c = Config(year=2027, day_pages=("day",), reading="stoic", reading_mode="page")
    assert c.day_pages == ("day", "reading")
    c2 = Config(year=2027, day_pages=("day", "reading"), reading="bible-devotional")
    assert c2.reading_mode == "page"


@pytest.mark.parametrize("plan", ["bible-devotional", "bible-continuous", "stoic"])
@pytest.mark.parametrize("lang", ["en", "pt", "es"])
def test_reading_previews_render(plan, lang):
    from planner.preview import available_kinds, render_preview
    cfg = Config(year=2027, lang=lang, day_pages=("day",), reading=plan,
                 reading_mode="page", reading_style="guided",
                 size=SIZES["android"], left_handed=True)
    _, pngs = render_preview(cfg, ["day", "reading", "reading_week"], dpi=40)
    assert {"reading", "reading_week"} <= set(available_kinds(cfg.day_pages, cfg.edition, cfg.reading))
    assert all(p[:8] == b"\x89PNG\r\n\x1a\n" for p in pngs.values())


@pytest.mark.slow
def test_pt_reading_full_build():
    cfg = Config(year=2027, lang="pt", day_pages=("day",), reading="bible-devotional",
                 reading_mode="page", reading_style="guided")
    doc, st = build_doc(cfg)
    assert st["pages"] == 1 + 12 + 53 * 3 + 365 * 2
    _links_ok(doc)
    toc = doc.get_toc()
    assert toc[14][1] == "Leitura da semana"                 # right after week 0 (before Jan 1)
    assert "ESTUDO SEMANAL" in _text(doc, 14)
    # first daily reading page (after week 0 + reading_week 0 + day Jan 1)
    assert "LEITURA DIÁRIA" in _text(doc, 16)
    assert "OBSERVAÇÃO" in _text(doc, 16)
