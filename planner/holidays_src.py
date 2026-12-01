"""Public holidays via the optional `holidays` package (https://pypi.org/project/holidays/)."""
import sys
from collections import defaultdict

from .i18n import safe_text

# Preferred `holidays` language codes for each planner language (first match wins).
_LANG_PREFS = {
    "en": ("en_US", "en_GB", "en_CA", "en_AU", "en"),
    "pt": ("pt_BR", "pt_PT", "pt"),
    "es": ("es", "es_ES", "es_MX", "es_AR", "es_CL", "es_CO", "es_419"),
}


def _pick_language(supported, lang):
    for code in _LANG_PREFS.get(lang, ()) + ("en_US",):
        if code in supported:
            return code
    return None  # country default


def load_holidays(specs, year, lang, categories=("public",)):
    """Return {date: [name, ...]} for the given specs like ("BR", "BR-SP", "US-CA").

    Names are returned in the planner language when the country supports it and are made
    safe for the base-14 fonts.
    """
    if not specs:
        return {}
    try:
        import holidays
    except ImportError:
        raise SystemExit("Holidays need the 'holidays' package:  pip install holidays") from None

    supported = holidays.list_supported_countries()
    out = defaultdict(list)
    for spec in specs:
        cc, _, sub = spec.strip().partition("-")
        cc = cc.upper()
        if cc not in supported:
            raise SystemExit(f"Unknown country code {cc!r} (use ISO 3166-1 alpha-2, e.g. BR, PT, ES, US)")
        if sub:
            by_upper = {s.upper(): s for s in supported[cc]}
            if sub.upper() not in by_upper:
                subs = ", ".join(supported[cc]) or "none"
                raise SystemExit(f"Unknown subdivision {sub!r} for {cc}; available: {subs}")
            sub = by_upper[sub.upper()]
        probe = holidays.country_holidays(cc, subdiv=sub or None, years=year)
        cats = tuple(c for c in categories if c in probe.supported_categories)
        if not cats:
            raise SystemExit(f"Holidays {spec!r}: none of the categories {list(categories)} exist; "
                             f"available: {sorted(probe.supported_categories)}")
        skipped = sorted(set(categories) - set(cats))
        if skipped:
            print(f"note: {cc} has no holiday categories {skipped}; ignored", file=sys.stderr)
        h = holidays.country_holidays(cc, subdiv=sub or None, years=year, categories=cats,
                                      language=_pick_language(probe.supported_languages, lang))
        for d, names in sorted(h.items()):
            if d.year != year:
                continue
            for name in names.split("; "):
                name = safe_text(name).strip()
                if name and name not in out[d]:
                    out[d].append(name)
    return dict(out)
