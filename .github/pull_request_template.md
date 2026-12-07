## Summary

<!-- Briefly describe what this PR changes and why. -->

## Type of change

- [ ] Bug fix
- [ ] New feature / option
- [ ] Layout / visual change
- [ ] Translations / documentation
- [ ] Refactor / tests / CI

## Verification

- [ ] `.venv/bin/python -m pytest` passes (full suite)
- [ ] Visual changes inspected via `--preview` in more than one language (`en`, `pt`/`es`), device size (`--size android`), and `--left-handed`
- [ ] `scripts/compare.py` shows no unintended changes on the default Letter/EN build
- [ ] New strings added to `en`, `pt`, and `es` (`i18n.py` / `ui.html`)
- [ ] New options wired through CLI, Web UI, tests, and all 3 READMEs (`README.md`, `README.pt-BR.md`, `README.es.md`)
- [ ] Any bundled content is MIT-compatible (Public Domain / CC0 / CC BY) and documented
- [ ] No PDFs, `.venv/`, or temporary files committed
