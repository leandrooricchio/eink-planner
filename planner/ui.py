"""Local web interface:  eink-planner-ui   (or: python -m planner.ui)

Serves a one-page form on http://127.0.0.1 (this computer only) and opens it in the browser.
Each build runs the regular command line tool (`python -m planner ...`) in a subprocess, so
the interface and the CLI always produce the same PDF. Only the Python standard library is
used, so there is nothing else to install.
"""
import argparse
import atexit
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import uuid
import webbrowser
from collections import OrderedDict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .config import (DAY_PAGE_PRESETS, EDITION_DEFAULTS, EDITIONS, READING_MODES, READING_PLANS,
                     READING_STYLES, SIZES, STYLES, WEEK_STARTS, default_year)
from .i18n import LANGS
from .preview import KINDS

PKG_DIR = Path(__file__).resolve().parent
HTML = PKG_DIR / "ui.html"
JOBS = {}
JOBS_LOCK = threading.Lock()
OUTDIR = Path(tempfile.mkdtemp(prefix="eink-planner-"))
atexit.register(shutil.rmtree, OUTDIR, ignore_errors=True)

_SPEC = re.compile(r"^[A-Za-z]{2}(-[\w .'-]{1,40})?$")
_CAT = re.compile(r"^[a-z_]{1,30}$")
_WXH = re.compile(r"^\d{2,4}(\.\d+)?x\d{2,4}(\.\d+)?$")
_DAYS = re.compile(r"^(day|notes|meeting|reading)(,(day|notes|meeting|reading)){0,7}$")
_HOURS = re.compile(r"^\d{1,2}-\d{1,2}$")
_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PREVIEW_CACHE = OrderedDict()          # (args, kind, date) -> (png bytes, date used)
PREVIEW_CACHE_MAX = 64                 # ~50-90 KB each
PREVIEW_LOCK = threading.Lock()


def build_argv(o):
    """Turn the form's JSON into CLI arguments. Raises ValueError on anything unexpected.

    The CLI does the real validation; this only makes sure nothing odd reaches it.
    """
    def pick(key, allowed, default):
        v = str(o.get(key, default))
        if v not in allowed:
            raise ValueError(f"{key}: {v!r}")
        return v

    year = int(o.get("year", default_year()))
    if not 1900 <= year <= 2200:
        raise ValueError(f"year: {year}")
    args = ["--year", str(year), "--lang", pick("lang", LANGS, "en")]
    edition = pick("edition", EDITIONS, "classic")
    if edition != "classic":
        args += ["--edition", edition]
    dflt = EDITION_DEFAULTS[edition]          # the CLI's defaults depend on the edition
    dflt_dp = next(k for k, v in DAY_PAGE_PRESETS.items() if v == dflt["day_pages"])
    dflt_hours = "-".join(map(str, dflt["hours"])) if dflt["hours"] else ""

    specs = [s.strip() for s in o.get("holidays", []) if str(s).strip()]
    if specs:
        if not all(_SPEC.match(s) for s in specs):
            raise ValueError(f"holidays: {specs!r}")
        args += ["--holidays", ",".join(specs)]
        cats = [c for c in o.get("holiday_categories", ["public"]) if c]
        if not cats or not all(_CAT.match(c) for c in cats):
            raise ValueError(f"holiday categories: {cats!r}")
        if cats != ["public"]:
            args += ["--holiday-categories", ",".join(cats)]

    size = str(o.get("size", "letter")).lower().replace(" ", "")
    if size not in SIZES and not _WXH.match(size):
        raise ValueError(f"size: {size!r}")
    if size != "letter":
        args += ["--size", size]

    ws = pick("week_start", WEEK_STARTS, "mon")
    if ws != "mon":
        args += ["--week-start", ws]
    dp = str(o.get("day_pages", dflt_dp)).replace(" ", "")
    if dp not in DAY_PAGE_PRESETS and not _DAYS.match(dp):
        raise ValueError(f"day pages: {dp!r}")
    if dp != dflt_dp:
        args += ["--day-pages", dp]
    style = pick("style", STYLES, "ruled")
    if style != "ruled":
        args += ["--style", style]
    hours = str(o.get("hours", dflt_hours) or "").replace(" ", "")
    if hours and not _HOURS.match(hours):
        raise ValueError(f"hours: {hours!r}")
    if hours != dflt_hours:
        args += ["--hours", hours or "off"]
    if o.get("left_handed"):
        args.append("--left-handed")
    reading = pick("reading", ("off",) + READING_PLANS, "off")
    if reading != "off":
        args += ["--reading", reading]
        rmode = pick("reading_mode", READING_MODES, "compact")
        if rmode != "compact":
            args += ["--reading-mode", rmode]
        rstyle = pick("reading_style", READING_STYLES, "minimal")
        if rstyle != "minimal":
            args += ["--reading-style", rstyle]
    return args


class _StrictParser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError(message)


def validate(args):
    """Run the CLI's own parsing/validation (without building) so the form shows the same
    errors the command line would."""
    from .cli import config_from_args, make_parser
    config_from_args(make_parser(_StrictParser).parse_args(args))


def output_name(o):
    return f"planner-{int(o.get('year', default_year()))}-{o.get('lang', 'en')}.pdf"


def command_line(args, o):
    return shlex.join(["eink-planner", *args, "-o", output_name(o)])


# ---------------- holiday metadata for the form ----------------

_META = None


def _split_camel(s):
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", s)


def countries():
    """[{code, name, subdivisions: [[code, name], ...], categories: [...]}, ...] or [] if
    the `holidays` package is missing."""
    try:
        import holidays
        from holidays.registry import COUNTRIES
    except ImportError:
        return []
    out = []
    for class_name, code, *_ in COUNTRIES.values():
        cls = getattr(holidays, code, None)
        if cls is None:
            continue
        names = {}
        for alias, sub in getattr(cls, "subdivisions_aliases", {}).items():
            names.setdefault(sub, alias)
        subs = [[s, names.get(s, "")] for s in getattr(cls, "subdivisions", ())]
        out.append({"code": code, "name": _split_camel(class_name), "subdivisions": subs,
                    "categories": sorted(getattr(cls, "supported_categories", ("public",)),
                                          key=lambda c: (c != "public", c))})
    return sorted(out, key=lambda c: c["name"])


def meta():
    global _META
    if _META is None:
        _META = {"default_year": default_year(), "langs": list(LANGS), "sizes": SIZES,
                 "editions": list(EDITIONS), "reading_plans": list(READING_PLANS),
                 "countries": countries()}
    return _META


# ---------------- running the CLI ----------------

def _cli(*args):
    return [sys.executable, "-m", "planner", *args]


def _child_env():
    extra = [os.environ["PYTHONPATH"]] if os.environ.get("PYTHONPATH") else []
    return dict(os.environ, PYTHONPATH=os.pathsep.join([str(PKG_DIR.parent)] + extra))


def _last_error(text, code):
    lines = [x for x in text.strip().splitlines() if x.strip() and not x.startswith("progress:")]
    return lines[-1] if lines else f"exit code {code}"


def preview_png(o, args):
    """Render one page type with `eink-planner --preview` and return (png, date used)."""
    kind = str(o.get("kind", "day"))
    if kind not in KINDS:
        raise ValueError(f"kind: {kind!r}")
    when = str(o.get("date") or "")
    if when and not _DATE.match(when):
        raise ValueError(f"date: {when!r}")
    key = (tuple(args), kind, when)
    with PREVIEW_LOCK:
        if key in PREVIEW_CACHE:
            PREVIEW_CACHE.move_to_end(key)
            return PREVIEW_CACHE[key]
    with tempfile.TemporaryDirectory(dir=OUTDIR) as d:
        cmd = _cli(*args, "--preview", kind, "-o", d) + (["--preview-date", when] if when else [])
        proc = subprocess.run(cmd, capture_output=True, text=True, env=_child_env(), timeout=120,
                              encoding="utf-8", errors="replace")
        png = Path(d) / f"{kind}.png"
        if proc.returncode != 0 or not png.exists():
            raise ValueError(_last_error(proc.stderr or proc.stdout, proc.returncode))
        m = re.search(r"preview date: (\S+)", proc.stdout)
        result = (png.read_bytes(), m.group(1) if m else "")
    with PREVIEW_LOCK:
        PREVIEW_CACHE[key] = result
        while len(PREVIEW_CACHE) > PREVIEW_CACHE_MAX:
            PREVIEW_CACHE.popitem(last=False)
    return result


def run_job(job_id, args, o):
    job = JOBS[job_id]
    out = OUTDIR / f"{job_id}.pdf"
    cmd = _cli(*args, "-o", str(out), "--progress", "plain")
    env = _child_env()
    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                env=env, encoding="utf-8", errors="replace")
    except OSError as e:
        job.update(state="error", error=str(e))
        return
    log = []
    for line in proc.stderr:
        m = re.match(r"progress: (\d+)%", line)
        if m:
            job["progress"] = int(m.group(1))
        else:
            log.append(line.rstrip())
    stdout = proc.stdout.read()
    proc.wait()
    if proc.returncode == 0 and out.exists():
        job.update(state="done", progress=100, path=str(out), size=out.stat().st_size,
                   summary=stdout.strip().splitlines()[0] if stdout.strip() else "")
    else:
        msg = "\n".join(x for x in log if x.strip()) or stdout or f"exit code {proc.returncode}"
        # argparse/SystemExit messages: keep the last meaningful line
        job.update(state="error", error=msg.strip().splitlines()[-1])


class Handler(BaseHTTPRequestHandler):
    server_version = "eink-planner"

    def log_message(self, fmt, *a):  # keep the terminal quiet
        pass

    def _host_ok(self):
        # Reject DNS-rebinding style requests: only answer to our own address.
        port = self.server.server_address[1]
        return self.headers.get("Host", "") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def _send(self, code, body, ctype="application/json", extra=None):
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode()
        elif isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self._host_ok():
            return self._send(403, {"error": "forbidden"})
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            return self._send(200, HTML.read_bytes(), "text/html; charset=utf-8")
        if path == "/api/meta":
            return self._send(200, meta())
        m = re.fullmatch(r"/api/jobs/([0-9a-f]{32})", path)
        if m and m.group(1) in JOBS:
            job = {k: v for k, v in JOBS[m.group(1)].items() if k != "path"}
            return self._send(200, job)
        m = re.fullmatch(r"/download/([0-9a-f]{32})", path)
        if m and JOBS.get(m.group(1), {}).get("state") == "done":
            job = JOBS[m.group(1)]
            return self._send(200, Path(job["path"]).read_bytes(), "application/pdf",
                              {"Content-Disposition": f'attachment; filename="{job["filename"]}"'})
        self._send(404, {"error": "not found"})

    def do_POST(self):
        if not self._host_ok():
            return self._send(403, {"error": "forbidden"})
        # JSON only: browsers can't send it cross-site without a CORS preflight we never allow
        if not self.headers.get("Content-Type", "").startswith("application/json"):
            return self._send(415, {"error": "expected application/json"})
        try:
            n = int(self.headers.get("Content-Length", 0))
            o = json.loads(self.rfile.read(min(n, 100_000)) or b"{}")
            args = build_argv(o)
            validate(args)
        except (ValueError, TypeError) as e:
            return self._send(400, {"error": str(e)})
        if self.path == "/api/command":
            return self._send(200, {"command": command_line(args, o)})
        if self.path == "/api/preview":
            try:
                png, used = preview_png(o, args)
            except (ValueError, subprocess.TimeoutExpired) as e:
                return self._send(400, {"error": str(e)})
            return self._send(200, png, "image/png", {"X-Preview-Date": used})
        if self.path == "/api/build":
            job_id = uuid.uuid4().hex
            with JOBS_LOCK:
                JOBS[job_id] = {"state": "running", "progress": 0, "filename": output_name(o),
                                "command": command_line(args, o)}
            threading.Thread(target=run_job, args=(job_id, args, o), daemon=True).start()
            return self._send(200, {"job": job_id})
        self._send(404, {"error": "not found"})


def serve(port=8765, open_browser=True):
    try:
        httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    except OSError:
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)   # port busy: pick a free one
    url = f"http://127.0.0.1:{httpd.server_address[1]}/"
    print(f"eink-planner interface: {url}\n(press Ctrl+C to stop)", flush=True)
    if open_browser:
        threading.Timer(0.3, webbrowser.open, args=(url,)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nbye")
    finally:
        httpd.server_close()


def main(argv=None):
    ap = argparse.ArgumentParser(prog="eink-planner-ui",
                                 description="Open the eink-planner interface in your browser.")
    ap.add_argument("--port", type=int, default=8765, help="port on 127.0.0.1 (default: 8765)")
    ap.add_argument("--no-browser", action="store_true", help="don't open the browser automatically")
    a = ap.parse_args(argv)
    serve(a.port, not a.no_browser)
    return 0


if __name__ == "__main__":
    sys.exit(main())
