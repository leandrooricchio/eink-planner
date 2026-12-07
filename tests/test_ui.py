"""Tests for the CLI wrapper and the local web interface."""
import json
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from planner import cli, ui  # noqa: E402


def test_cli_help(capsys):
    with pytest.raises(SystemExit) as e:
        cli.main(["--help"])
    assert e.value.code == 0
    assert "eink-planner" in capsys.readouterr().out


def test_cli_rejects_bad_options(capsys):
    for bad in (["--hours", "21-7"], ["--size", "900x600"], ["--day-pages", "notes"]):
        with pytest.raises(SystemExit) as e:
            cli.main(bad)
        assert e.value.code == 2


def test_build_argv_defaults_are_minimal():
    assert ui.build_argv({"year": 2027, "lang": "pt"}) == ["--year", "2027", "--lang", "pt"]


def test_build_argv_all_options():
    args = ui.build_argv({"year": 2027, "lang": "es", "holidays": ["ES-MD"],
                          "holiday_categories": ["public", "optional"], "size": "ipad",
                          "week_start": "sun", "day_pages": "standard", "style": "dots",
                          "hours": "7-21", "left_handed": True})
    assert args == ["--year", "2027", "--lang", "es", "--holidays", "ES-MD",
                    "--holiday-categories", "public,optional", "--size", "ipad",
                    "--week-start", "sun", "--day-pages", "standard", "--style", "dots",
                    "--hours", "7-21", "--left-handed"]
    ui.validate(args)


def test_build_argv_focus_edition():
    # the focus edition's own defaults (minimal, 8-20) are left out of the command line
    assert ui.build_argv({"year": 2027, "edition": "focus", "day_pages": "minimal", "hours": "8-20"}) == \
        ["--year", "2027", "--lang", "en", "--edition", "focus"]
    args = ui.build_argv({"year": 2027, "edition": "focus", "day_pages": "full", "hours": ""})
    assert args[-4:] == ["--day-pages", "full", "--hours", "off"]
    ui.validate(args)
    assert ui.build_argv({"year": 2027, "day_pages": "minimal", "hours": ""})[-2:] == ["--day-pages", "minimal"]


@pytest.mark.parametrize("bad", [
    {"edition": "adhd"}, {"lang": "fr"}, {"size": "letter; rm -rf /"}, {"holidays": ["BR; echo"]},
    {"day_pages": "day,evil"}, {"hours": "7-21 --output x"}, {"year": 99999},
    {"reading": "bad-plan"}, {"reading": "stoic", "reading_mode": "bad"}, {"reading": "stoic", "reading_style": "bad"},
])
def test_build_argv_rejects(bad):
    with pytest.raises(ValueError):
        ui.build_argv({"year": 2027, **bad})


def test_validate_uses_cli_rules():
    with pytest.raises(ValueError):
        ui.validate(["--hours", "20-8"])
    with pytest.raises(ValueError):
        ui.validate(["--size", "900x600"])


def test_countries_meta():
    pytest.importorskip("holidays")
    cs = {c["code"]: c for c in ui.countries()}
    assert ["SP", "São Paulo"] in cs["BR"]["subdivisions"]
    assert cs["BR"]["categories"][0] == "public"
    assert cs["US"]["name"] == "United States"


@pytest.fixture(scope="module")
def server():
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), ui.Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.shutdown()


def _req(url, data=None, headers=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None,
                                 headers={"Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, r.read(), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read(), dict(e.headers)


def test_http_basics(server):
    code, body, _ = _req(server + "/")
    assert code == 200 and b"eink-planner" in body
    code, body, _ = _req(server + "/api/command", {"year": 2027, "lang": "pt", "holidays": ["BR"]})
    assert code == 200
    assert json.loads(body)["command"] == "eink-planner --year 2027 --lang pt --holidays BR -o planner-2027-pt.pdf"
    code, body, _ = _req(server + "/api/command", {"year": 2027, "hours": "20-8"})
    assert code == 400 and "hours" in json.loads(body)["error"]


def test_http_security(server):
    assert _req(server + "/api/meta", headers={"Host": "evil.example:80"})[0] == 403
    req = urllib.request.Request(server + "/api/build", data=b"{}", headers={"Content-Type": "text/plain"})
    with pytest.raises(urllib.error.HTTPError) as e:
        urllib.request.urlopen(req, timeout=10)
    assert e.value.code == 415


@pytest.mark.slow
def test_http_build_job(server):
    """End to end: the interface runs the CLI in a subprocess and serves the PDF."""
    code, body, _ = _req(server + "/api/build", {"year": 2027, "lang": "es", "day_pages": "minimal"})
    assert code == 200
    job = json.loads(body)["job"]
    for _ in range(240):
        st = json.loads(_req(f"{server}/api/jobs/{job}")[1])
        if st["state"] != "running":
            break
        time.sleep(0.5)
    assert st["state"] == "done", st
    code, pdf, headers = _req(f"{server}/download/{job}")
    assert code == 200 and pdf[:5] == b"%PDF-"
    assert 'filename="planner-2027-es.pdf"' in headers["Content-Disposition"]


# ---------------- previews ----------------

def test_render_preview_all_kinds():
    from datetime import date

    from planner import Config
    from planner.preview import available_kinds, render_preview
    when, pngs = render_preview(Config(year=2027, lang="es"))
    assert when == date(2027, 1, 4)                                # no holidays: 2nd week's start
    assert list(pngs) == available_kinds(("day", "notes", "meeting", "meeting"))
    assert all(p[:8] == b"\x89PNG\r\n\x1a\n" for p in pngs.values())
    with pytest.raises(ValueError):
        render_preview(Config(year=2027, day_pages=("day",)), ["notes"])
    with pytest.raises(ValueError):
        render_preview(Config(year=2027), ["day"], date(2026, 5, 1))


def test_preview_default_date_uses_holidays():
    pytest.importorskip("holidays")
    from datetime import date

    from planner import Config
    from planner.preview import render_preview
    when, _ = render_preview(Config(year=2027, lang="pt", holidays=("BR",)), ["day"])
    assert when == date(2027, 3, 26)                               # Sexta-feira Santa


def test_cli_preview(tmp_path, capsys):
    assert cli.main(["--year", "2027", "--preview", "day,month", "--preview-date", "2027-04-21",
                     "-o", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "preview date: 2027-04-21" in out
    assert (tmp_path / "day.png").exists() and (tmp_path / "month.png").exists()
    with pytest.raises(SystemExit):
        cli.main(["--year", "2027", "--preview", "foo", "-o", str(tmp_path)])


def test_http_preview_and_cache(server):
    body = {"year": 2027, "lang": "pt", "kind": "week", "date": "2027-04-21"}
    t0 = time.time()
    code, png, headers = _req(server + "/api/preview", body)
    first = time.time() - t0
    assert code == 200 and png[:4] == b"\x89PNG"
    assert headers["X-Preview-Date"] == "2027-04-21"
    t0 = time.time()
    assert _req(server + "/api/preview", body)[1] == png           # served from cache
    assert time.time() - t0 < first
    code, err, _ = _req(server + "/api/preview", {**body, "day_pages": "minimal", "kind": "notes"})
    assert code == 400 and b"notes" in err
    assert _req(server + "/api/preview", {**body, "kind": "x"})[0] == 400
    assert _req(server + "/api/preview", {**body, "kind": "restart"})[0] == 400      # classic: no restart page
    code, png, _ = _req(server + "/api/preview", {**body, "kind": "restart", "edition": "focus"})
    assert code == 200 and png[:4] == b"\x89PNG"
    assert _req(server + "/api/preview", {**body, "date": "21/04/2027"})[0] == 400


def test_build_argv_and_preview_readings(server):
    # reading off leaves reading flags out
    assert ui.build_argv({"year": 2027, "reading": "off", "reading_style": "guided"}) == \
        ["--year", "2027", "--lang", "en"]
    args = ui.build_argv({"year": 2027, "lang": "pt", "reading": "bible-continuous",
                          "reading_mode": "page", "reading_style": "guided"})
    assert args == ["--year", "2027", "--lang", "pt", "--reading", "bible-continuous",
                    "--reading-mode", "page", "--reading-style", "guided"]
    ui.validate(args)
    code, png, _ = _req(server + "/api/preview",
                        {"year": 2027, "lang": "pt", "reading": "stoic", "reading_mode": "page",
                         "reading_style": "guided", "kind": "reading_week"})
    assert code == 200 and png[:4] == b"\x89PNG"
    assert _req(server + "/api/preview", {"year": 2027, "kind": "reading_week"})[0] == 400
