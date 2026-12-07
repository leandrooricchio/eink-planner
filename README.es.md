# eink-planner

🇺🇸 [English](README.md) · 🇧🇷 [Português](README.pt-BR.md) · 🇪🇸 **Español**

Un generador de **agendas anuales en PDF, ligeras y totalmente con hipervínculos**. Funciona en
lectores e-ink (reMarkable, Kindle Scribe, Boox, Supernote) y en tabletas (iPad con GoodNotes,
Notability o Noteshelf; tabletas Android con Samsung Notes, Xodo, …). También funciona en
cualquier otro lugar que abra un PDF.

El resultado es un único `.pdf` independiente que se navega solo con toques:
año → mes → semana → día, más páginas de notas y de reunión para cada día. Todo se dibuja
en **vector puro** con las fuentes integradas del PDF, así que un año completo (~1.600 páginas)
pesa pocos MB y se ve nítido con cualquier zoom.

| Índice | Mes | Semana | Día |
|---|---|---|---|
| ![índice](assets/index.png) | ![mes](assets/month.png) | ![semana](assets/week.png) | ![día](assets/day.png) |
| **Notas** | **Reunión** | **Revisión semanal** | **Variantes** |
| ![notas](assets/notes.png) | ![reunión](assets/meeting.png) | ![revisión](assets/checkin.png) | ![pt](assets/variant-pt-month-holidays.png) ![es](assets/variant-es-ipad-dots-hours.png) |

## Características

- **Interfaz o línea de comandos**: `./run.sh ui` abre un formulario en el navegador; `eink-planner` hace lo mismo desde la terminal. Ambos preparan su propio venv.
- **3 idiomas**: inglés, portugués y español (`--lang en|pt|es`). Se traducen los nombres de
  meses y días, todas las etiquetas, los formatos de fecha y los marcadores.
- **Días festivos** de ~150 países y de sus regiones/provincias (`--holidays ES`, `ES-MD`, `MX`,
  `AR`, `CO`, `US-CA`, …). Aparecen en el índice, el mes, la semana y el día, en el idioma de la agenda.
- **Diseños**: tamaños de página para e-ink y tabletas, semana que empieza en lunes o domingo,
  cantidad de páginas por día, áreas de escritura rayadas / de puntos / cuadriculadas, agenda
  por horas opcional y modo zurdo.
- **Edición Foco** (`--edition focus`): para quien suele abandonar la agenda, por ejemplo con TDAH.
  Tiene un día con Top 3, una página Recomenzar y una revisión semanal sin culpa, con base en investigaciones. Ver [abajo](#edición-foco).
- **Flujo semanal**: `Plan de la semana → [Día → Notas → Reunión 1 → Reunión 2] ×7 → Revisión → siguiente semana`.
- **Navegación táctil en todas partes**:
  - Los calendarios mensuales llevan a los días y a las semanas.
  - Una franja de 7 días salta entre los días de la semana actual.
  - Una barra de pestañas une las páginas de cada día.
  - Las pestañas de meses (ENE–DIC) y un botón ☰ de inicio están en todas las páginas.
- **Marcadores del PDF** (índice) para el panel de navegación del lector.
- **Ligera y rápida**: alrededor de 1 minuto y unos 4 MB para un año completo con todos los tipos de página.

## Edición Foco

Mucha gente empieza una agenda con entusiasmo y la deja en pocas semanas, sobre todo quien
tiene TDAH. La edición Foco está pensada para quien **vuelve después de días sin abrirla**:

- **Cómo voy a usar esta agenda:** una página que se completa una vez. Define después de qué
  hábito abres la agenda, la alarma en el móvil y qué hacer cuando la dejes.
- **Recomenzar:** enlazada desde todas las páginas (la flecha circular arriba). Dice que no
  rellenes el pasado, que vayas a hoy y que escribas una sola cosa.
- **Un día con menos tareas:**
  - Top 3, con la línea 1 marcada "si el día es difícil, solo esta";
  - un primer paso, y cuándo/dónde empezar;
  - agenda por horas;
  - minutos estimados y reales;
  - un espacio para aparcar distracciones.
- **Revisión semanal:** "usé la agenda __ de 7 días (cualquier número cuenta)", sin rachas.
  También tiene un plan para el obstáculo de la semana y una cosa para quitar.

```bash
./run.sh --edition focus --lang es --holidays ES
```

| Cómo voy a usarla | Recomenzar | Día | Revisión |
|---|---|---|---|
| ![cómo voy a usarla](assets/focus-setup.png) | ![recomenzar](assets/focus-restart.png) | ![día](assets/focus-day.png) | ![revisión](assets/focus-checkin.png) |

**Cada elemento está relacionado con su fuente,** desde ensayos de TCC para adultos con TDAH
hasta investigaciones sobre hábitos y nuevos comienzos; algunos están marcados como decisión de
diseño. Las fuentes, el nivel de evidencia de cada elemento y las limitaciones están en
[docs/focus.es.md](docs/focus.es.md). Es una edición *basada* en
investigaciones: no se ha probado como agenda y **no es un tratamiento**.

## Uso rápido

Necesitas [Python](https://www.python.org/downloads/) 3.10 o más reciente. Descarga o clona
este repositorio, abre una terminal en su carpeta y elige una de las opciones de abajo. La
primera vez se crea un entorno Python propio (`.venv`) con todo instalado, lo que tarda
alrededor de un minuto. El Python de tu sistema no se modifica.

### Opción 1: la interfaz (lo más fácil)

```bash
./run.sh ui          # Windows: run.bat ui
```

El navegador abre un formulario donde eliges año, idioma, dispositivo, diseño y festivos.
Al lado, una **vista previa en vivo** redibuja la página que estás mirando (índice, mes, semana,
día…) con cada cambio, sin generar el PDF completo. Haz clic para ampliarla, y elige una fecha
para ver un día concreto. Cuando te guste, haz clic en **Generar PDF** y descarga el archivo. El formulario también muestra el comando
equivalente para la terminal. Todo funciona solo en tu ordenador; pulsa `Ctrl+C` en la
terminal para detenerlo.

![interfaz](assets/ui.png)

### Opción 2: la línea de comandos

```bash
./run.sh --year 2027 --lang es --holidays ES     # Windows: run.bat --year 2027 --lang es --holidays ES
./run.sh --help                                  # todas las opciones
```

### Opción 3: gestionar el venv tú mismo

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .
eink-planner --year 2027 --lang es --holidays ES    # línea de comandos
eink-planner-ui                                     # interfaz
```

Dentro del venv, `eink-planner …` y `python -m planner …` también siguen funcionando.

El comando genera `planner-2027-es.pdf` (o el nombre que indiques con `-o`). Cópialo a tu dispositivo:
- **reMarkable**: con la app de escritorio o my.remarkable.com.
- **Kindle Scribe**: con Send to Kindle, manteniendo el PDF tal cual (sin convertir).
- **Boox**: con la app de Boox o por cable USB.
- **iPad**: ábrelo en GoodNotes, Notability o Noteshelf e impórtalo como PDF. Los enlaces funcionan ahí.
- **Android**: ábrelo con cualquier app de anotación de PDF.

Sin `--year`, se genera el año en curso, o el año siguiente a partir de octubre.

## Ejemplos

Con el venv activado usa `eink-planner`; sin activarlo, usa `./run.sh` (o `run.bat`) en su lugar.

```bash
# Español, festivos nacionales de España
eink-planner --year 2027 --lang es --holidays ES

# Festivos de la Comunidad de Madrid, tamaño iPad, semana empezando en domingo
eink-planner --lang es --holidays ES-MD --size ipad --week-start sun

# México o Argentina
eink-planner --lang es --holidays MX
eink-planner --lang es --holidays AR

# reMarkable / Kindle Scribe, solo Día + Notas, puntos, agenda de 7 a 21 h
eink-planner --lang es --size eink --day-pages standard --style dots --hours 7-21

# Zurdo, con nombre de archivo propio
eink-planner --lang es --left-handed -o mi-agenda.pdf

# Devocional bíblico (versículo en el día + página semanal guiada)
eink-planner --lang es --reading bible-devotional --reading-style guided

# Lectura continua de la Biblia (NT + Salmos + Proverbios) con página diaria dedicada
eink-planner --lang es --reading bible-continuous --reading-mode page

# Meditaciones estoicas diarias y semanales (Marco Aurelio, Séneca, Epicteto)
eink-planner --lang es --reading stoic --reading-style guided

# Vistazo rápido sin generar el PDF: PNG de algunos tipos de página (alrededor de 1 segundo)
eink-planner --lang es --holidays ES --size ipad --preview day,month,week -o preview/
```

## Opciones

| Opción | Valores | Por defecto |
|---|---|---|
| `--year` | p. ej. `2027` | año en curso (el siguiente a partir de octubre) |
| `--lang` | `en`, `pt`, `es` | `en` |
| `--edition` | `classic`, `focus` (ver [Edición Foco](#edición-foco)) | `classic` |
| `--holidays` | código de país, opcionalmente `-REGIÓN`, separados por comas: `ES`, `ES-MD`, `MX`, `ES,PT` | ninguno |
| `--holiday-categories` | p. ej. `public`, `public,optional` | `public` |
| `--size` | `letter`, `a4`, `eink`, `ipad`, `ipad-mini`, `android` o `ANCHOxALTO` en puntos | `letter` |
| `--week-start` | `mon` (lunes, numeración ISO), `sun` (domingo; la semana con el 1 de enero es la 1) | `mon` |
| `--day-pages` | `full` (día, notas, 2 reuniones) · `standard` (día, notas) · `minimal` (solo el día) · o una lista como `day,meeting,reading` | `full` (Foco: `minimal`) |
| `--style` | `ruled` (rayado), `dots` (puntos), `grid` (cuadrícula) | `ruled` |
| `--hours` | p. ej. `7-21`: la página del día tiene una agenda por horas; `off` la desactiva | desactivado (columna "plan" libre); Foco: `8-20` |
| `--left-handed` | pone las pestañas de los meses en el borde izquierdo | desactivado |
| `--reading` | `off`, `bible-devotional` (versículos seleccionados), `bible-continuous` (NT + Salmos + Proverbios), `stoic` (Marco Aurelio, Séneca, Epicteto) | `off` |
| `--reading-mode` | `compact` (versículo en el día + página semanal), `page` (página diaria + semanal), `weekly` (solo página semanal) | `compact` |
| `--reading-style` | `minimal` (reflexión libre), `guided` (3 secciones guiadas) | `minimal` |
| `-o`, `--output` | archivo de salida (con `--preview`: carpeta de salida) | `planner-AÑO-IDIOMA.pdf` (`preview/`) |
| `--preview` | genera PNG de tipos de página en lugar del PDF: `index`, `month`, `week`, `day`, `notes`, `meeting`, `reading`, `checkin`, `reading_week`, `setup` y `restart` (Foco), una lista o `all` | desactivado |
| `--preview-date` | fecha mostrada en las vistas previas de mes/semana/día, p. ej. `2027-04-21` | primer festivo, si no la 2.ª semana |

### Tamaños de página

Los tamaños para tabletas siguen la proporción de la pantalla, así que la página la llena entera, sin franjas.

| `--size` | Puntos | Ideal para |
|---|---|---|
| `letter` | 612 × 792 | impresión (carta), genérico |
| `a4` | 595 × 842 | impresión (A4) |
| `eink` | 612 × 816 (3:4) | reMarkable 2 / Paper Pro, Kindle Scribe, Boox Note Air, Supernote, iPad Pro 12,9" |
| `ipad` | 612 × 880 | iPad (10.ª gen.), iPad Air, iPad Pro 11" |
| `ipad-mini` | 612 × 932 | iPad mini |
| `android` | 612 × 979 (16:10) | Galaxy Tab S y la mayoría de las tabletas Android |

### Días festivos

Los festivos vienen del paquete [`holidays`](https://pypi.org/project/holidays/). Se instala
automáticamente. Usa los
[códigos ISO 3166](https://es.wikipedia.org/wiki/ISO_3166-1_alfa-2), opcionalmente seguidos de
la región: `ES-MD`, `ES-CT`, `ES-AN`, `AR-B`, `US-NY`, ….

Los nombres aparecen en español cuando el país ofrece esa traducción (España, México,
Argentina, …). Si no, aparecen en inglés o en el idioma del país. Algunos países tienen
categorías adicionales (`--holiday-categories public,optional`).

## Estructura

| Sección | Páginas |
|---|---|
| Índice (el año de un vistazo + lista de festivos) | 1 |
| Calendarios mensuales | 12 |
| Por semana | 1 plan semanal + (páginas del día × cada día) + 1 revisión |

Las semanas cubren todo el año, incluidas las semanas parciales del principio y del final. Con
`--week-start mon`, las semanas usan la numeración ISO: en 2027, del 1 al 3 de enero
pertenecen a la semana 53 de 2026.

```
run.sh / run.bat        lanzadores de un paso (crean el .venv la primera vez)
pyproject.toml          metadatos del paquete, dependencias, comandos `eink-planner`
build_planner.py        atajo de compatibilidad para la línea de comandos
planner/cli.py          línea de comandos (eink-planner)
planner/ui.py, ui.html  interfaz web local (eink-planner-ui); ejecuta la línea de comandos
planner/config.py       opciones y ajustes predefinidos de tamaño y de páginas por día
planner/i18n.py         traducciones y formatos de fecha (EN / PT / ES)
planner/holidays_src.py búsqueda de festivos
planner/weeks.py        semanas, números de semana, orden de páginas
planner/draw.py         primitivas de dibujo, pestañas de navegación, estilos de escritura
planner/pages.py        un renderizador por tipo de página
tests/                  pruebas (pytest)
scripts/render.py       renderiza páginas a PNG (muestra, una fecha o números de página)
scripts/compare.py      comparación antes/después de dos PDF (páginas, enlaces, píxeles)
scripts/screenshots.py  regenera las imágenes de arriba
AGENTS.md               guía para agentes de código (CLAUDE.md apunta a ella)
```

## Personalización

- **Nuevo idioma**: copia un bloque en `planner/i18n.py`, tradúcelo y añade el código a `LANGS`.
  El texto dibujado debe estar dentro de Latin-1 (las fuentes integradas del PDF no dibujan
  otros caracteres). `pytest` lo comprueba.
- **Cambiar una página**: los renderizadores de `planner/pages.py` son funciones pequeñas e
  independientes. Los enlaces se resuelven por el orden de las páginas, así que nunca tienes
  que gestionar números de página a mano.
- **Colores y márgenes**: mira las constantes al principio de `planner/draw.py`.

## Trabajar con un agente de código

El repositorio incluye [`AGENTS.md`](AGENTS.md), una guía para agentes de código como Claude
Code, Codex, Cursor, GitHub Copilot o Gemini CLI. Explica cómo preparar el venv, ejecutar el
generador, ver las páginas generadas, probar, y las reglas que mantienen el PDF correcto. La
mayoría de los agentes la leen solos (Claude Code la lee a través de `CLAUDE.md`). La guía está
en inglés, que es lo habitual para agentes, pero puedes hablar con el agente en español.

Abre una terminal en la carpeta del proyecto, inicia el agente y describe lo que quieres con tus
palabras. Por ejemplo:

- "Genera mi agenda 2027 en español con los festivos de Madrid, en tamaño iPad."
- "Añade una página de hábitos después de la página de notas de cada día."
- "Añade el francés como cuarto idioma."
- "Muestra el número de semana ISO en todas las páginas de día."

`AGENTS.md` le indica al agente que:
- genere un PDF de prueba;
- renderice las páginas que cambió y las revise;
- compare con la versión anterior usando `scripts/compare.py`;
- ejecute las pruebas.

Pídele que te muestre las páginas renderizadas antes de aceptar un cambio.

## Desarrollo

```bash
pip install -e ".[dev]"
pytest                        # ~2 min: calendarios 2020–2040, CLI, interfaz, 5 builds completos
```

Git ignora los PDF generados. Genéralos localmente o adjúntalos a una release de GitHub.

## Aviso

Este proyecto es una **implementación independiente y original** de un diseño de agenda común
(mes / semana / día / reunión). **No está afiliado, avalado ni derivado de ningún producto o
marca comercial de agendas.** Este repositorio no incluye archivos de agendas de terceros.

## Licencia

[MIT](LICENSE) © 2026 Leandro Oricchio
