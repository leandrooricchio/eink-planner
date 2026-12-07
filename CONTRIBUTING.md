# Contributing to eink-planner

Thanks for your interest in contributing! This repository is open-source (MIT) and welcomes bug fixes, translations, layouts, reading plans, and documentation improvements.

> **Using an AI coding agent?** Read [AGENTS.md](AGENTS.md) first — it contains the full code map, visual verification steps, and repository conventions.

## Branch & Pull Request Workflow

**Never commit or push directly to `main`.** All changes must go through a Pull Request:

1. **Fork** the repository (or create a branch if you have write access):
   ```bash
   git checkout -b feat/short-description   # or fix/..., docs/...
   ```
2. **Make your changes** following the rules below.
3. **Run the checks** (`pytest`, visual `--preview`, and `compare.py` for non-visual changes).
4. **Open a Pull Request** targeting `main` and fill out the [PR template](.github/pull_request_template.md).
5. Wait for **CI (`pytest`)** to pass and review before merging.

## Local Setup

Requires **Python ≥ 3.10**. Always use the project virtual environment:

```bash
./run.sh --help                              # creates .venv on first run
.venv/bin/python -m pip install -e ".[dev]"  # installs pytest
```

## Key Project Rules

1. **Python ≥ 3.10 compatibility:** avoid 3.12-only syntax (such as nesting the same quote inside f-strings).
2. **Latin-1 drawn text:** PDFs use base-14 fonts (`Helvetica` / `Times`). Always draw through `ctx.text()` (`safe_text()`), and keep `check_all_locales()` passing.
3. **All three languages (`en`, `pt`, `es`):**
   - Add new planner labels to all three blocks in `planner/i18n.py`.
   - Add new web UI labels to `T.en`, `T.pt`, and `T.es` in `planner/ui.html`.
   - Document new user-facing options in `README.md`, `README.pt-BR.md`, and `README.es.md`.
4. **Keep the default output intact:** refactors, new options (when off), and edition work must not change the default `classic` Letter/EN build. Prove it with `scripts/compare.py`.
5. **Licensing (MIT):** any bundled text or dataset (e.g., reading plans in `planner/data/readings/`) must be Public Domain, CC0, CC BY (non-SA), or original MIT-licensed work. Never commit copyrighted translations or copyleft (CC-BY-SA/GPL) content.
6. **Never commit generated PDFs, `.venv/`, or temporary files.** Write test PDFs to `/tmp/`.
7. **Web UI security:** keep `eink-planner-ui` bound to `127.0.0.1`, JSON-only POSTs, allowlisted arguments, and subprocess execution (no shell).

## Verifying Before Opening a PR

```bash
# 1. Fast unit tests (~2 s) while iterating
.venv/bin/python -m pytest -m "not slow"

# 2. Visual check (no full PDF build needed, ~1 s)
.venv/bin/eink-planner --year 2027 --lang pt --holidays BR --preview day,month,week -o /tmp/pv

# 3. Full test suite (required before opening the PR)
.venv/bin/python -m pytest
```

For visual changes, check previews in at least **two languages** (`en` + `pt`/`es`), a taller device (`--size android`), and `--left-handed`.
