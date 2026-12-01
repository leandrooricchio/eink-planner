"""Translations (English, Portuguese, Spanish) and date formatting.

Every string that is *drawn* on a page must be Latin-1: the base-14 PDF fonts used here
(Helvetica / Times) silently replace anything above U+00FF with a middle dot. Accented
letters such as Ç, Ã, É, Ñ, ¿, ¡ are fine; en/em dashes, curly quotes and symbols are not.
Use `safe_text()` for anything that comes from outside (e.g. holiday names).
Bookmark (TOC) strings are Unicode and may use any character.
"""
import unicodedata
from datetime import date

LANGS = ("en", "pt", "es")

_REPLACE = {"–": "-", "—": "-", "−": "-", "‐": "-", "‑": "-",
            "‘": "'", "’": "'", "“": '"', "”": '"', "…": "...",
            " ": " ", " ": " ", " ": " "}


class GlyphError(ValueError):
    pass


def safe_text(s, strict=False):
    """Map `s` to something the base-14 fonts can draw (Latin-1).

    Common typographic characters are normalized. Anything else above U+00FF raises
    GlyphError when `strict`, otherwise it is transliterated (accents stripped) or dropped.
    """
    s = "".join(_REPLACE.get(ch, ch) for ch in s)
    if all(ord(ch) <= 0xFF for ch in s):
        return s
    if strict:
        bad = sorted({ch for ch in s if ord(ch) > 0xFF})
        raise GlyphError(f"characters not drawable with base-14 fonts: {bad!r} in {s!r}")
    out = []
    for ch in s:
        if ord(ch) <= 0xFF:
            out.append(ch)
        else:
            base = "".join(c for c in unicodedata.normalize("NFKD", ch) if ord(c) <= 0xFF
                           and not unicodedata.combining(c))
            out.append(base)
    return "".join(out)


# Lists are Monday-first (index == date.weekday()); rotate for a Sunday start via Locale.wd().
_DATA = {
    "en": dict(
        months=["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY",
                "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER"],
        months_title=["January", "February", "March", "April", "May", "June", "July",
                      "August", "September", "October", "November", "December"],
        mon3=["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"],
        weekdays=["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"],
        weekdays_title=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
        wd3=["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"],
        wd1="MTWTFSS",
        year_at_a_glance="YEAR  AT  A  GLANCE",
        month_focus="THIS MONTH'S FOCUS", top_priorities="TOP PRIORITIES", todo="TO-DO",
        notes="NOTES", week_focus="THIS WEEK'S FOCUS", focus="FOCUS",
        plan="PLAN  (write your own times)", schedule="SCHEDULE", tasks="TASKS",
        week="WEEK", wk="W", meeting_title="MEETING PLANNER", notes_title="NOTES",
        tab_week_plan="WEEK PLAN", tab_day="DAY", tab_notes="NOTES", tab_meeting="MTG",
        tab_planner="PLANNER", tab_checkin="CHECK-IN", checkin_sub="CHECK-IN",
        f_meeting="MEETING:", f_datetime="DATE / TIME:", f_attendees="ATTENDEES:", f_location="LOCATION:",
        key_topics="KEY TOPICS / OBJECTIVE", decisions="DECISIONS", action_items="ACTION ITEMS",
        achievements="BIGGEST ACHIEVEMENTS THIS WEEK", challenges="CHALLENGES I OVERCAME",
        q_well="What went well this week?", q_not_well="What didn't go well this week?",
        q_better="What can I do to make next week better?",
        meeting_n="Meeting {k} of {n}", meeting_1="Meeting",
        toc_index="{year} Index", toc_month="{month} — calendar", toc_week="Week {num}  ·  {date}",
        toc_checkin="Check-in", doc_title="{year} Planner",
    ),
    "pt": dict(
        months=["JANEIRO", "FEVEREIRO", "MARÇO", "ABRIL", "MAIO", "JUNHO", "JULHO",
                "AGOSTO", "SETEMBRO", "OUTUBRO", "NOVEMBRO", "DEZEMBRO"],
        months_title=["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho",
                      "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"],
        mon3=["JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEZ"],
        weekdays=["SEGUNDA-FEIRA", "TERÇA-FEIRA", "QUARTA-FEIRA", "QUINTA-FEIRA", "SEXTA-FEIRA",
                  "SÁBADO", "DOMINGO"],
        weekdays_title=["Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira",
                        "Sábado", "Domingo"],
        wd3=["SEG", "TER", "QUA", "QUI", "SEX", "SÁB", "DOM"],
        wd1="STQQSSD",
        year_at_a_glance="VISÃO  GERAL  DO  ANO",
        month_focus="FOCO DO MÊS", top_priorities="PRIORIDADES", todo="A FAZER",
        notes="NOTAS", week_focus="FOCO DA SEMANA", focus="FOCO",
        plan="PLANO  (anote seus horários)", schedule="AGENDA", tasks="TAREFAS",
        week="SEMANA", wk="S", meeting_title="REUNIÃO", notes_title="NOTAS",
        tab_week_plan="SEMANA", tab_day="DIA", tab_notes="NOTAS", tab_meeting="REUNIÃO",
        tab_planner="PLANEJAR", tab_checkin="REVISÃO", checkin_sub="REVISÃO DA SEMANA",
        f_meeting="REUNIÃO:", f_datetime="DATA / HORA:", f_attendees="PARTICIPANTES:", f_location="LOCAL:",
        key_topics="PAUTA / OBJETIVO", decisions="DECISÕES", action_items="PRÓXIMOS PASSOS",
        achievements="MAIORES CONQUISTAS DA SEMANA", challenges="DESAFIOS QUE SUPEREI",
        q_well="O que deu certo esta semana?", q_not_well="O que não deu certo esta semana?",
        q_better="O que posso fazer para a próxima semana ser melhor?",
        meeting_n="Reunião {k} de {n}", meeting_1="Reunião",
        toc_index="Índice {year}", toc_month="{month} — calendário", toc_week="Semana {num}  ·  {date}",
        toc_checkin="Revisão", doc_title="Planner {year}",
    ),
    "es": dict(
        months=["ENERO", "FEBRERO", "MARZO", "ABRIL", "MAYO", "JUNIO", "JULIO",
                "AGOSTO", "SEPTIEMBRE", "OCTUBRE", "NOVIEMBRE", "DICIEMBRE"],
        months_title=["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
                      "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"],
        mon3=["ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"],
        weekdays=["LUNES", "MARTES", "MIÉRCOLES", "JUEVES", "VIERNES", "SÁBADO", "DOMINGO"],
        weekdays_title=["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"],
        wd3=["LUN", "MAR", "MIÉ", "JUE", "VIE", "SÁB", "DOM"],
        wd1="LMXJVSD",
        year_at_a_glance="EL  AÑO  DE  UN  VISTAZO",
        month_focus="ENFOQUE DEL MES", top_priorities="PRIORIDADES", todo="PENDIENTES",
        notes="NOTAS", week_focus="ENFOQUE DE LA SEMANA", focus="ENFOQUE",
        plan="PLAN  (escribe tus horarios)", schedule="AGENDA", tasks="TAREAS",
        week="SEMANA", wk="S", meeting_title="REUNIÓN", notes_title="NOTAS",
        tab_week_plan="SEMANA", tab_day="DÍA", tab_notes="NOTAS", tab_meeting="REUNIÓN",
        tab_planner="PLANIFICAR", tab_checkin="REVISIÓN", checkin_sub="REVISIÓN SEMANAL",
        f_meeting="REUNIÓN:", f_datetime="FECHA / HORA:", f_attendees="ASISTENTES:", f_location="LUGAR:",
        key_topics="TEMAS / OBJETIVO", decisions="DECISIONES", action_items="ACCIONES A SEGUIR",
        achievements="LOGROS DE LA SEMANA", challenges="RETOS QUE SUPERÉ",
        q_well="¿Qué salió bien esta semana?", q_not_well="¿Qué no salió bien esta semana?",
        q_better="¿Qué puedo hacer para que la próxima semana sea mejor?",
        meeting_n="Reunión {k} de {n}", meeting_1="Reunión",
        toc_index="Índice {year}", toc_month="{month} — calendario", toc_week="Semana {num}  ·  {date}",
        toc_checkin="Revisión", doc_title="Agenda {year}",
    ),
}

# Keys whose text is only used in PDF bookmarks/metadata (Unicode allowed).
_TOC_KEYS = {"toc_index", "toc_month", "toc_week", "toc_checkin", "doc_title"}


class Locale:
    def __init__(self, lang, week_start=0):
        if lang not in _DATA:
            raise ValueError(f"unsupported language {lang!r}; choose one of {', '.join(LANGS)}")
        self.lang = lang
        self.ws = week_start            # 0 = Monday, 6 = Sunday
        for k, v in _DATA[lang].items():
            setattr(self, k, v)

    # --- weekday helpers: column c (0..6) of a week -> localized name ---
    def wd_col(self, c):
        return (self.ws + c) % 7

    def wd1_cols(self):
        return "".join(self.wd1[self.wd_col(c)] for c in range(7))

    # --- date formatting (drawn text, Latin-1) ---
    def day_title(self, d):
        """Big title on the day page: 'JANUARY 5' / '5 DE JANEIRO' / '5 DE ENERO'."""
        m = self.months[d.month - 1]
        return f"{m} {d.day}" if self.lang == "en" else f"{d.day} DE {m}"

    def month_title(self, mo, year):
        return f"{self.months[mo - 1]} {year}"

    def long_date(self, d):
        """'Monday, January 5' / 'Segunda-feira, 5 de janeiro' / 'Lunes, 5 de enero'."""
        wd = self.weekdays_title[d.weekday()]
        if self.lang == "en":
            return f"{wd}, {self.months_title[d.month - 1]} {d.day}"
        return f"{wd}, {d.day} de {self.months_title[d.month - 1].lower()}"

    def week_range(self, a, b):
        """Header range for a week a..b."""
        if self.lang == "en":
            if a.month == b.month:
                return f"{self.months[a.month - 1]} {a.day} - {b.day}"
            return f"{self.mon3[a.month - 1]} {a.day} - {self.mon3[b.month - 1]} {b.day}"
        to = " A " if self.lang == "pt" else " AL "
        if a.month == b.month:
            return f"{a.day}{to}{b.day} DE {self.months[a.month - 1]}"
        return f"{a.day} {self.mon3[a.month - 1]}{to}{b.day} {self.mon3[b.month - 1]}"

    # --- bookmark strings (Unicode) ---
    def toc_week_date(self, d):
        if self.lang == "en":
            return f"{self.mon3[d.month - 1].title()} {d.day}"
        return f"{d.day} {self.mon3[d.month - 1].lower()}"

    def toc_day(self, d):
        if self.lang == "en":
            return f"{d.day:02d} {self.weekdays_title[d.weekday()][:3]} {self.mon3[d.month - 1].title()}"
        return f"{d.day:02d} {self.wd3[d.weekday()].lower()} {self.mon3[d.month - 1].lower()}"


def check_all_locales():
    """Raise GlyphError if any drawn string in any locale is not Latin-1 (used by tests)."""
    for lang, data in _DATA.items():
        for k, v in data.items():
            if k in _TOC_KEYS:
                continue
            for s in (v if isinstance(v, list) else [v]):
                if safe_text(s, strict=True) != s:
                    raise GlyphError(f"{lang}.{k}: {s!r} needs normalization")
    for lang in LANGS:
        loc = Locale(lang)
        for d in (date(2027, 1, 1), date(2027, 9, 28)):
            for s in (loc.day_title(d), loc.long_date(d), loc.week_range(d, d)):
                safe_text(s, strict=True)
