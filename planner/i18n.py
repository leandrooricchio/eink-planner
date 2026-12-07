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
        # ---- focus edition (see docs/focus.md) ----
        toc_setup="How I'll use this planner", toc_restart="Restart",
        setup_title="HOW I'LL USE THIS PLANNER",
        setup_sub="Fill this in once. Come back here whenever you restart.",
        s_when="1. WHEN I OPEN IT", f_after="Every day, right after I",
        f_after2="...I open today's page and write my Top 1.",
        f_alarm="Phone alarm at", f_alarm_set="alarm set",
        f_where="This planner lives in (app / folder / home screen):",
        s_one="2. ONE PLACE",
        one_text="Appointments, deadlines and tasks all go here, nowhere else. "
                 "If it is not in the planner, it does not exist.",
        s_why="3. WHY I'M DOING THIS",
        w_wish="What I want from using a planner:", w_outcome="The best thing that could come of it:",
        w_obstacle="What in me usually gets in the way:", w_if="If", w_then="then I will",
        s_review="4. WEEKLY REVIEW (15 MIN)", f_review_day="Day:", f_review_time="Time:",
        f_person="Someone I tell how my week went (optional):",
        s_lapse="5. IF I STOP FOR A WHILE",
        lapse_text="It will happen, and that is expected. I go to the RESTART page (the circular "
                   "arrow at the top of every page) and start again from today.",
        restart_title="RESTART", restart_sub="Welcome back. Blank days are normal.",
        restart_steps=["Don't fill in the days you missed. Leave them blank and start from today.",
                       "Go to today's page: tap the month tab, then the day (or use the index).",
                       "Write just one thing in the Top 1. Small counts.",
                       "Read your 'when I open it' plan again. If it didn't work, change it."],
        restart_index="INDEX", restart_plan="MY PLAN",
        restart_log="TIMES I RESTARTED  (every restart counts)",
        restart_date="DATE", restart_helped="WHAT HELPED ME COME BACK",
        top3="TOP 3", top1_hint="if the day is hard, just this one",
        est_min="est. min", real_min="real min",
        f_first="First tiny step for #1:", f_start="When / where I start #1:",
        if_time="IF THERE'S TIME", parking="PARKING LOT  (ideas & distractions for later)",
        ci_fresh="New week, fresh start.",
        ci_days_a="I used the planner on", ci_days_b="of 7 days", ci_days_c="(any number counts)",
        ci_worked="WHAT WORKED", ci_obstacle="WHAT GOT IN THE WAY", ci_ifthen="If it happens again, I will:",
        ci_next="NEXT WEEK: TOP 3", ci_dates="DATES & DEADLINES  (copy them into the days)",
        ci_drop="ONE THING TO DROP OR POSTPONE",
        # ---- daily & weekly readings ----
        tab_reading="READ", tab_reading_week="READING", toc_reading_week="Weekly reading",
        reading_title_bible="DAILY READING", reading_title_stoic="DAILY MEDITATION",
        reading_week_sub_bible="WEEKLY STUDY", reading_week_sub_stoic="WEEKLY MEDITATION",
        reading_compact_bible="VERSE OF THE DAY", reading_compact_stoic="DAILY THOUGHT",
        reading_plan_week="THIS WEEK'S READING", reading_today="TODAY'S READING:",
        reflection="REFLECTION",
        g_bible_1="OBSERVATION  (what stood out?)",
        g_bible_2="APPLICATION  (how to live this?)",
        g_bible_3="PRAYER & GRATITUDE",
        g_stoic_1="WHAT IS IN MY CONTROL?",
        g_stoic_2="ACTION  (how to practice this?)",
        g_stoic_3="EXAMEN & GRATITUDE",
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
        # ---- edição foco ----
        toc_setup="Como vou usar este planner", toc_restart="Recomeçar",
        setup_title="COMO VOU USAR ESTE PLANNER",
        setup_sub="Preencha uma vez. Volte aqui sempre que recomeçar.",
        s_when="1. QUANDO EU ABRO", f_after="Todo dia, logo depois de",
        f_after2="...abro a página de hoje e escrevo meu Top 1.",
        f_alarm="Alarme no celular às", f_alarm_set="alarme criado",
        f_where="O planner fica em (app / pasta / tela inicial):",
        s_one="2. UM LUGAR SÓ",
        one_text="Compromissos, prazos e tarefas vão todos aqui, em nenhum outro lugar. "
                 "Se não está no planner, não existe.",
        s_why="3. POR QUE ESTOU FAZENDO ISSO",
        w_wish="O que eu quero ao usar um planner:", w_outcome="O melhor que poderia acontecer:",
        w_obstacle="O que em mim costuma atrapalhar:", w_if="Se", w_then="então eu vou",
        s_review="4. REVISÃO SEMANAL (15 MIN)", f_review_day="Dia:", f_review_time="Hora:",
        f_person="Pessoa com quem conto como foi a semana (opcional):",
        s_lapse="5. SE EU PARAR POR UNS DIAS",
        lapse_text="Vai acontecer, e é normal. Vou para a página RECOMEÇAR (a seta circular no "
                   "topo de toda página) e começo de novo a partir de hoje.",
        restart_title="RECOMEÇAR", restart_sub="Que bom que você voltou. Dias em branco são normais.",
        restart_steps=["Não preencha os dias que passaram. Deixe em branco e comece de hoje.",
                       "Vá para a página de hoje: toque na aba do mês e depois no dia (ou use o índice).",
                       "Escreva só uma coisa no Top 1. Pequeno vale.",
                       "Releia seu plano de quando abrir o planner. Se não funcionou, mude."],
        restart_index="ÍNDICE", restart_plan="MEU PLANO",
        restart_log="VEZES QUE RECOMECEI  (todo recomeço conta)",
        restart_date="DATA", restart_helped="O QUE ME AJUDOU A VOLTAR",
        top3="TOP 3", top1_hint="se o dia estiver difícil, só esta",
        est_min="est. min", real_min="real min",
        f_first="Primeiro passo pequeno da #1:", f_start="Quando / onde começo a #1:",
        if_time="SE DER TEMPO", parking="ESTACIONAR  (ideias e distrações para depois)",
        ci_fresh="Semana nova, começo novo.",
        ci_days_a="Usei o planner em", ci_days_b="de 7 dias", ci_days_c="(qualquer número conta)",
        ci_worked="O QUE FUNCIONOU", ci_obstacle="O QUE ATRAPALHOU", ci_ifthen="Se acontecer de novo, eu vou:",
        ci_next="PRÓXIMA SEMANA: TOP 3", ci_dates="COMPROMISSOS E PRAZOS  (passe para os dias)",
        ci_drop="UMA COISA PARA TIRAR OU ADIAR",
        # ---- leituras diárias e semanais ----
        tab_reading="LEIT.", tab_reading_week="LEITURA", toc_reading_week="Leitura da semana",
        reading_title_bible="LEITURA DIÁRIA", reading_title_stoic="MEDITAÇÃO DIÁRIA",
        reading_week_sub_bible="ESTUDO SEMANAL", reading_week_sub_stoic="MEDITAÇÃO SEMANAL",
        reading_compact_bible="VERSÍCULO DO DIA", reading_compact_stoic="REFLEXÃO DO DIA",
        reading_plan_week="LEITURA DA SEMANA", reading_today="LEITURA DE HOJE:",
        reflection="REFLEXÃO",
        g_bible_1="OBSERVAÇÃO  (o que chamou atenção?)",
        g_bible_2="APLICAÇÃO  (como viver isso?)",
        g_bible_3="ORAÇÃO E GRATIDÃO",
        g_stoic_1="O QUE ESTÁ SOB MEU CONTROLE?",
        g_stoic_2="AÇÃO  (como praticar isso?)",
        g_stoic_3="EXAME E GRATIDÃO",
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
        # ---- edición foco ----
        toc_setup="Cómo voy a usar esta agenda", toc_restart="Recomenzar",
        setup_title="CÓMO VOY A USAR ESTA AGENDA",
        setup_sub="Complétala una vez. Vuelve aquí cada vez que recomiences.",
        s_when="1. CUÁNDO LA ABRO", f_after="Cada día, justo después de",
        f_after2="...abro la página de hoy y escribo mi Top 1.",
        f_alarm="Alarma en el móvil a las", f_alarm_set="alarma creada",
        f_where="La agenda está en (app / carpeta / pantalla de inicio):",
        s_one="2. UN SOLO LUGAR",
        one_text="Citas, plazos y tareas van todos aquí, en ningún otro sitio. "
                 "Si no está en la agenda, no existe.",
        s_why="3. POR QUÉ HAGO ESTO",
        w_wish="Lo que quiero al usar una agenda:", w_outcome="Lo mejor que podría pasar:",
        w_obstacle="Lo que en mí suele frenarme:", w_if="Si", w_then="entonces voy a",
        s_review="4. REVISIÓN SEMANAL (15 MIN)", f_review_day="Día:", f_review_time="Hora:",
        f_person="Persona a quien le cuento cómo fue la semana (opcional):",
        s_lapse="5. SI DEJO DE USARLA UNOS DÍAS",
        lapse_text="Pasará, y es normal. Voy a la página RECOMENZAR (la flecha circular arriba "
                   "en cada página) y vuelvo a empezar desde hoy.",
        restart_title="RECOMENZAR", restart_sub="Qué bueno que volviste. Los días en blanco son normales.",
        restart_steps=["No rellenes los días que pasaron. Déjalos en blanco y empieza desde hoy.",
                       "Ve a la página de hoy: toca la pestaña del mes y luego el día (o usa el índice).",
                       "Escribe solo una cosa en el Top 1. Lo pequeño cuenta.",
                       "Vuelve a leer tu plan de cuándo abrirla. Si no funcionó, cámbialo."],
        restart_index="ÍNDICE", restart_plan="MI PLAN",
        restart_log="VECES QUE RECOMENCÉ  (cada vez cuenta)",
        restart_date="FECHA", restart_helped="QUÉ ME AYUDÓ A VOLVER",
        top3="TOP 3", top1_hint="si el día es difícil, solo esta",
        est_min="est. min", real_min="real min",
        f_first="Primer paso pequeño de la #1:", f_start="Cuándo / dónde empiezo la #1:",
        if_time="SI HAY TIEMPO", parking="APARCAR  (ideas y distracciones para después)",
        ci_fresh="Semana nueva, nuevo comienzo.",
        ci_days_a="Usé la agenda", ci_days_b="de 7 días", ci_days_c="(cualquier número cuenta)",
        ci_worked="QUÉ FUNCIONÓ", ci_obstacle="QUÉ ME FRENÓ", ci_ifthen="Si vuelve a pasar, voy a:",
        ci_next="PRÓXIMA SEMANA: TOP 3", ci_dates="CITAS Y PLAZOS  (pásalos a los días)",
        ci_drop="UNA COSA PARA QUITAR O APLAZAR",
        # ---- lecturas diarias y semanales ----
        tab_reading="LECT.", tab_reading_week="LECTURA", toc_reading_week="Lectura semanal",
        reading_title_bible="LECTURA DIARIA", reading_title_stoic="MEDITACIÓN DIARIA",
        reading_week_sub_bible="ESTUDIO SEMANAL", reading_week_sub_stoic="MEDITACIÓN SEMANAL",
        reading_compact_bible="VERSÍCULO DEL DÍA", reading_compact_stoic="REFLEXIÓN DEL DÍA",
        reading_plan_week="LECTURA DE LA SEMANA", reading_today="LECTURA DE HOY:",
        reflection="REFLEXIÓN",
        g_bible_1="OBSERVACIÓN  (¿qué llamó tu atención?)",
        g_bible_2="APLICACIÓN  (¿cómo vivir esto?)",
        g_bible_3="ORACIÓN Y GRATITUD",
        g_stoic_1="¿QUÉ ESTÁ BAJO MI CONTROL?",
        g_stoic_2="ACCIÓN  (¿cómo practicar esto?)",
        g_stoic_3="EXAMEN Y GRATITUD",
    ),
}

# Keys whose text is only used in PDF bookmarks/metadata (Unicode allowed).
_TOC_KEYS = {"toc_index", "toc_month", "toc_week", "toc_checkin", "toc_reading_week",
             "toc_setup", "toc_restart", "doc_title"}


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
