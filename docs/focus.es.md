# Edición Foco

🇺🇸 [English](focus.md) · 🇧🇷 [Português](focus.pt-BR.md) · 🇪🇸 **Español**

La edición Foco es una versión más ligera de la agenda. Es para quien ya intentó usar una agenda y la dejó, algo muy común en personas con TDAH. Este documento relaciona cada elemento de la página con su fuente y su nivel de evidencia. Algunos vienen de estudios y otros son decisiones de diseño, y la tabla dice cuál es cuál.

```bash
./run.sh --edition focus --lang es --holidays ES      # o elige "Foco" en la interfaz
```

| Cómo voy a usarla | Recomenzar | Día | Revisión semanal |
|---|---|---|---|
| ![cómo voy a usarla](../assets/focus-setup.png) | ![recomenzar](../assets/focus-restart.png) | ![día](../assets/focus-day.png) | ![revisión](../assets/focus-checkin.png) |

> **No es un tratamiento.** No existe ningún estudio que pruebe *esta* agenda, ni ningún diseño de agenda para TDAH. La edición combina componentes de programas de terapia que sí se han probado con resultados de investigación sobre conducta. Está "basada en" investigaciones, no "validada". Si el TDAH te complica la vida, consulta con un profesional. La terapia cognitivo-conductual (TCC) para TDAH, que enseña justamente a usar agenda y lista de tareas, tiene evidencia propia.

## Por qué la gente deja la agenda

Casi no hay estudios cuantitativos sobre esto. Lo que hay:
- Los adultos con TDAH consideran calendarios, listas y agendas **menos eficaces** que las personas sin TDAH, aunque los adoptan de forma parecida (Desrochers et al., 2019, citado en Chen et al., 2026).
- En 22 entrevistas con adultos con TDAH (Chen et al., 2026), los planes se "escribían con entusiasmo y luego se abandonaban", lo que llevaba a **ciclos de decepción y autoculpa**. Otros relatos:
  - sobreestimar lo que cabe en un día;
  - ansiedad al escribir un plan que "sé que no voy a cumplir";
  - organizar la app en lugar de hacer la tarea;
  - herramientas que se vuelven "invisibles a los pocos días" sin un recordatorio externo.

De ahí sale el principio de la edición: **pensar en quien vuelve después de dos semanas sin abrir la agenda.** Esa persona necesita menos cosas que rellenar, ninguna marca de "fallé" y un camino claro de vuelta.

## Cómo usarla

1. **El primer día, unos 10 minutos:** completa la página *Cómo voy a usar esta agenda* (botón **MI PLAN** en el índice).
   - Elige **después de qué hábito** abres la agenda, por ejemplo después del café.
   - **Crea la alarma en el móvil.** Un PDF no le recuerda nada a nadie.
2. **Cada día, 2 minutos:**
   - Escribe el **Top 3**. Solo la línea 1 importa en un día difícil.
   - Escribe el **primer paso** de la tarea 1 y **cuándo/dónde** empiezas.
   - Las ideas y distracciones van a **Aparcar**.
3. **Una vez por semana, 15 minutos:** haz la *Revisión*.
   - Anota cuántos días usaste la agenda. Cualquier número cuenta.
   - Anota qué funcionó y qué te frenó, y haz un plan "si vuelve a pasar, voy a...".
   - Elige el Top 3 de la próxima semana y una cosa para quitar.
4. **Cuando la dejes unos días** (pasará): toca la **flecha circular** arriba en cualquier página. La página *Recomenzar* te dice que no rellenes el pasado, que vayas a hoy y que escribas una sola cosa.

La edición Foco genera **solo la página del día**, con agenda de 8:00 a 20:00. Eso significa menos páginas y menos espacio en blanco. Puedes cambiarlo con `--day-pages standard` y `--hours 7-22` (o `--hours off`). El índice, los meses y las semanas son iguales a los de la edición clásica.

## Cada elemento y la investigación detrás

Niveles de evidencia:
- **A:** ensayo aleatorizado con adultos con TDAH. El componente formaba parte de un programa de terapia que se probó en conjunto.
- **B:** TDAH, pero en niños, en tareas de laboratorio o en un estudio cualitativo.
- **C:** investigación con la población general, no centrada en el TDAH.
- **D:** decisión de diseño, con evidencia mixta o solo indirecta.

| Elemento | Por qué | Fuentes | Nivel |
|---|---|---|---|
| Agenda y lista diarias como base de todo | El programa de TCC de Safren llama al sistema de agenda y lista de tareas la base del tratamiento. El ensayo de Solanto se centró en la gestión del tiempo, la organización y la planificación. | Safren 2010; Solanto 2010; Solanto 2025 | A |
| "Cada día, después de ___, abro la agenda" | Los planes del tipo "cuando X, hago Y" (intenciones de implementación) aumentan la probabilidad de actuar. Los hábitos se forman repitiendo una acción ligada a una señal estable. | Gollwitzer & Sheeran 2006; Lally 2010; Gawrilow 2008/2011 | C, B |
| Alarma en el móvil | Los recordatorios y señales externas forman parte del módulo de distracción de la TCC. Sin refuerzo externo, la herramienta "se vuelve invisible". | Safren 2010; Chen 2026 | A, B |
| "Un solo lugar" | "Si no está en la agenda, no existe" aparece en una presentación del programa de Solanto. Solo lo vimos en diapositivas, no en el ensayo. | Solanto (diapositivas, fuente secundaria) | D |
| Deseo, resultado, obstáculo y plan "si... entonces" | El contraste mental con intenciones de implementación (MCII) tiene un efecto pequeño a mediano sobre el logro de metas (g = 0,34, con sesgo de publicación). | Wang, Wang & Gai 2021 | C |
| **Top 3** en lugar de 11 tareas | Priorizar es un componente de la TCC. Los adultos con TDAH sobreestiman lo que cabe en un día. | Safren 2010; Solanto 2010; Chen 2026 | A, B |
| Línea 1: "si el día es difícil, solo esta" | Un plan "ideal" junto a un plan "básico", para que hacer menos no sea un fracaso. | Chen 2026 (implicaciones de diseño) | B |
| Primer paso pequeño | Dividir tareas grandes en pasos es un componente de la TCC. | Safren 2010 | A |
| Cuándo / dónde empiezo | Intención de implementación para la tarea más importante. Ayudó a niños con TDAH en tareas de laboratorio. | Gollwitzer & Sheeran 2006; Gawrilow 2011 | C, B |
| Agenda por horas | Hacer visible el tiempo ("conciencia del tiempo", programación) es un objetivo de la TCC para TDAH. | Solanto 2025 | A |
| Minutos estimados y reales | Comparar lo estimado con lo real puede calibrar la noción del tiempo. La evidencia de dificultades para estimar el tiempo en adultos con TDAH es **mixta**. | Marx 2021; revisión de 2022 | D |
| Aparcar ideas y distracciones | Anotar la distracción para después en lugar de seguirla. La TCC tiene un módulo de distracción, pero no verificamos los detalles de esta técnica. | Safren 2010 (módulo) | D |
| Revisión semanal programada | Un programa escolar para TDAH (HOPS) hace que el alumno programe momentos de autoevaluación en su propia agenda. No verificamos cómo tratan la planificación semanal los ensayos de TCC con adultos. | Langberg (HOPS) | B |
| "Usé la agenda __ de 7 días" | El automonitoreo funciona en niños con TDAH. Es un **número**, no una racha: las rachas rotas reducen el compromiso. | Reid 2005; Silverman & Barasch 2023 | B, C |
| "Qué me frenó" → "si vuelve a pasar, voy a" | Planificar cómo afrontar obstáculos (coping planning) predice que la conducta se mantenga meses después. | Sniehotta 2005 | C |
| "Una cosa para quitar o aplazar" | Combate el exceso de planes. | Chen 2026 | B |
| Página **Recomenzar** (enlazada desde todas las páginas) | Saltarse un día no afecta de forma relevante a la formación del hábito. Los hitos temporales, como una semana o un mes nuevos, facilitan volver a empezar. Las rachas rotas y la autoculpa llevan al abandono. | Lally 2010; Dai, Milkman & Riis 2014; Silverman & Barasch 2023; Chen 2026 | C, B |
| Registro de recomienzos | Trata el recomenzar como parte del uso, no como un fracaso. | (decisión de diseño) | D |
| Persona a quien le cuento la semana | La "responsabilidad compartida" fue la principal recomendación de las entrevistas. No se ha probado de forma cuantitativa. | Chen 2026 | D |

**Lo que se dejó fuera a propósito:**
- rachas y cadenas de días;
- marcas de "no lo hice";
- puntuaciones de productividad;
- muchas líneas de tareas.

Todo eso hace que un día en blanco parezca un fracaso.

## Limitaciones

- **La evidencia más sólida es de paquetes de terapia,** con terapeuta, grupo y varias técnicas a la vez. Una agenda sola no reproduce eso.
- **La calidad de esa evidencia es limitada.** La revisión Cochrane (Lopez et al., 2018) calificó la evidencia de la TCC para adultos con TDAH entre muy baja y moderada. Frente a controles activos el efecto es menor (tamaño del efecto 0,32, Liu et al., 2023, citado en Solanto 2025).
- **Los estudios con población general no se hicieron con personas con TDAH,** como los de hábitos, nuevos comienzos y rachas.
- **Parte de las fuentes son cualitativas, pequeñas o con niños,** como las 22 entrevistas de Chen et al. (2026) y los estudios de laboratorio con niños.
- **No sabemos si esta edición hace que la gente use la agenda durante más tiempo.** Si la usas, el conteo semanal de días y el registro de recomienzos te ayudarán a ver qué pasa en tu caso.

## Referencias

- Safren SA et al. (2010). *Cognitive behavioral therapy vs relaxation with educational support for medication-treated adults with ADHD and persistent symptoms: a randomized controlled trial.* JAMA 304(8):875–880. [resumen](https://www.sciencedaily.com/releases/2010/08/100824161434.htm)
- Solanto MV et al. (2010). *Efficacy of meta-cognitive therapy for adult ADHD.* Am J Psychiatry 167(8):958–968. [PubMed](https://pubmed.ncbi.nlm.nih.gov/20231319/)
- Solanto MV (2025). *The efficacy of cognitive-behavioral therapy for adults with ADHD.* World Psychiatry 24(3):378–379. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12434339)
- Lopez PL et al. (2018). *Cognitive-behavioural interventions for ADHD in adults.* Cochrane Database Syst Rev, CD010840. [PubMed](https://pubmed.ncbi.nlm.nih.gov/29566425/)
- Gawrilow C, Gollwitzer PM (2008). *Implementation intentions facilitate response inhibition in ADHD children.* [página](https://www.socmot.uni-konstanz.de/publications/implementation-intentions-facilitate-response-inhibition-adhd-children)
- Gawrilow C, Gollwitzer PM, Oettingen G (2011). If-then plans and executive functions in children with ADHD. J Social and Clinical Psychology. [PDF](https://www.socmot.uni-konstanz.de/sites/default/files/Gawrilow_Gollwitzer_Oettingen_Executive_Function_JSCP_2011.pdf)
- Gollwitzer PM, Sheeran P (2006). Meta-analysis of implementation intentions (94 studies, d = 0.65), as cited in Gawrilow et al.
- Wang G, Wang Y, Gai X (2021). *A meta-analysis of the effects of mental contrasting with implementation intentions on goal attainment.* Front Psychol 12:565202. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC8149892)
- Lally P et al. (2010). *How are habits formed: modelling habit formation in the real world.* Eur J Soc Psychol 40(6). [resumen de la UCL](https://www.ucl.ac.uk/news/2009/aug/how-long-does-it-take-form-habit)
- Sniehotta FF et al. (2005). *Action planning and coping planning for long-term lifestyle change.* Eur J Soc Psychol 35(4):565–576. [página](https://kops.uni-konstanz.de/entities/publication/64ae85f9-c062-4bb5-84c2-c85c24a7e717)
- Dai H, Milkman KL, Riis J (2014). *The fresh start effect: temporal landmarks motivate aspirational behavior.* Management Science 60(10):2563–2582. [PDF](https://faculty.wharton.upenn.edu/wp-content/uploads/2014/06/Dai_Fresh_Start_2014_Mgmt_Sci.pdf)
- Silverman J, Barasch A (2023). *On or off track: how (broken) streaks affect consumer decisions.* J Consumer Research 49(6). [resumen](https://www.colorado.edu/business/faculty-research/2023/04/19/or-track-how-broken-streaks-affect-consumer-decisions)
- Chen J, Meng Y, Nie K (2026). *"Not just me and my to-do list": understanding challenges of task management for adults with ADHD.* arXiv:2603.17258 (CSCW 2026). [arXiv](https://arxiv.org/html/2603.17258v1)
- Desrochers B, Tuson E, Magee J (2019). *Evaluation of why individuals with ADHD struggle to find effective digital time management tools.* ASSETS '19, pp. 603–605. (Citado a partir de Chen et al. 2026; no leímos el original.)
- Canela C et al. (2017). *Skills and compensation strategies in adult ADHD: a qualitative study.* PLoS One 12(9):e0184964. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC5617155/)
- Reid R, Trout AL, Schartz M (2005). *Self-regulation interventions for children with attention deficit/hyperactivity disorder.* Exceptional Children. [registro](https://eric.ed.gov/?id=EJ697216)
- Langberg JM et al. *Homework, Organization and Planning Skills (HOPS)*, ensayo aleatorizado en escuelas. [PDF](https://pass.vcu.edu/media/pass/pdfs/HOPSRandomizedTrialSPR.pdf-correctedByPAVE.pdf)
- Marx I et al. (2021). *Meta-analysis: altered perceptual timing abilities in ADHD.* [repositorio](https://eprints.soton.ac.uk/456003)
- *Time perception in adult ADHD: findings from a decade, a review* (2022). [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9962130/)
