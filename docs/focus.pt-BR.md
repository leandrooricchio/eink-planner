# Edição Foco

🇺🇸 [English](focus.md) · 🇧🇷 **Português** · 🇪🇸 [Español](focus.es.md)

A edição Foco é uma versão mais leve do planner. É para quem já tentou usar um planner e parou, o que é muito comum em quem tem TDAH. Este documento liga cada elemento da página à sua fonte e ao nível de evidência. Alguns vêm de estudos, outros são escolhas de design, e a tabela diz qual é qual.

```bash
./run.sh --edition focus --lang pt --holidays BR      # ou escolha "Foco" na interface
```

| Como vou usar | Recomeçar | Dia | Revisão semanal |
|---|---|---|---|
| ![como vou usar](../assets/focus-setup.png) | ![recomeçar](../assets/focus-restart.png) | ![dia](../assets/focus-day.png) | ![revisão](../assets/focus-checkin.png) |

> **Não é tratamento.** Não existe estudo que teste *este* planner, nem nenhum layout de planner para TDAH. A edição junta componentes que aparecem em programas de terapia testados e em pesquisas de comportamento. É "inspirada por" pesquisas, não "validada". Se o TDAH atrapalha sua vida, procure um profissional. A terapia cognitivo-comportamental (TCC) para TDAH, que ensina justamente a usar agenda e lista de tarefas, tem evidência própria.

## Por que as pessoas largam o planner

Quase não há estudos quantitativos sobre isso. O que existe:
- Adultos com TDAH acham calendários, listas e planners **menos eficazes** do que pessoas sem TDAH, apesar de adotá-los de forma parecida (Desrochers et al., 2019, citado em Chen et al., 2026).
- Em 22 entrevistas com adultos com TDAH (Chen et al., 2026), os planos eram "escritos com empolgação e depois abandonados", o que levava a **ciclos de decepção e autoculpa**. Outros relatos:
  - superestimar o que cabe no dia;
  - ansiedade ao escrever um plano que "eu sei que não vou cumprir";
  - organizar o app em vez de fazer a tarefa;
  - ferramentas que ficam "invisíveis depois de alguns dias" sem um lembrete de fora.

Daí vem o princípio da edição: **pensar em quem volta depois de duas semanas sem abrir o planner.** Para essa pessoa, a página precisa de menos coisa para preencher, de nenhuma marca de "falhou" e de um caminho claro de volta.

## Como usar

1. **No primeiro dia, uns 10 minutos:** preencha a página *Como vou usar este planner* (botão **MEU PLANO** no índice).
   - Escolha **depois de qual hábito** você abre o planner, por exemplo depois do café.
   - **Crie o alarme no celular.** O PDF não lembra ninguém de nada.
2. **Todo dia, 2 minutos:**
   - Escreva o **Top 3**. A linha 1 é a única obrigatória nos dias difíceis.
   - Escreva o **primeiro passo** da tarefa 1 e **quando/onde** você começa.
   - Ideias e distrações vão para **Estacionar**.
3. **Uma vez por semana, 15 minutos:** faça a *Revisão*.
   - Anote quantos dias você usou o planner. Qualquer número conta.
   - Anote o que funcionou e o que atrapalhou, e faça um plano "se acontecer de novo, eu vou...".
   - Escolha o Top 3 da próxima semana e uma coisa para tirar da lista.
4. **Quando parar por uns dias** (vai acontecer): toque na **seta circular** no topo de qualquer página. A página *Recomeçar* diz para não preencher o passado, ir para hoje e escrever uma coisa só.

A edição Foco gera **só a página do dia**, com agenda das 8h às 20h. Isso significa menos páginas e menos espaço em branco. Dá para mudar com `--day-pages standard` e `--hours 7-22` (ou `--hours off`). Índice, meses e semanas são iguais aos da edição clássica.

## Cada elemento e a pesquisa por trás

Níveis de evidência:
- **A:** ensaio clínico randomizado com adultos com TDAH. O componente fazia parte de um programa de terapia testado como um todo.
- **B:** TDAH, mas em crianças, em tarefas de laboratório ou em estudo qualitativo.
- **C:** pesquisa com a população geral, sem foco em TDAH.
- **D:** escolha de design, com evidência mista ou só indireta.

| Elemento | Por quê | Fontes | Nível |
|---|---|---|---|
| Agenda e lista diárias como base de tudo | O programa de TCC de Safren chama o sistema de agenda e lista de tarefas de base do tratamento. O ensaio de Solanto focou gestão do tempo, organização e planejamento. | Safren 2010; Solanto 2010; Solanto 2025 | A |
| "Todo dia, depois de ___, abro o planner" | Planos do tipo "quando X, faço Y" (intenções de implementação) aumentam a chance de agir. Hábitos se formam pela repetição ligada a um gatilho fixo. | Gollwitzer & Sheeran 2006; Lally 2010; Gawrilow 2008/2011 | C, B |
| Alarme no celular | Lembretes e pistas externas fazem parte do módulo de distração da TCC. Sem reforço externo, a ferramenta "fica invisível". | Safren 2010; Chen 2026 | A, B |
| "Um lugar só" | "Se não está no planner, não existe" aparece numa apresentação do programa de Solanto. Só vimos isso em slides, não no ensaio. | Solanto (slides, fonte secundária) | D |
| Desejo, resultado, obstáculo e plano "se... então" | O contraste mental com intenções de implementação (MCII) tem efeito pequeno a médio sobre atingir metas (g = 0,34, com viés de publicação). | Wang, Wang & Gai 2021 | C |
| **Top 3** em vez de 11 tarefas | Priorizar é um componente da TCC. Adultos com TDAH superestimam o que cabe no dia. | Safren 2010; Solanto 2010; Chen 2026 | A, B |
| Linha 1: "se o dia estiver difícil, só esta" | Ter um plano "ideal" e um plano "básico", sem que fazer menos vire fracasso. | Chen 2026 (implicações de design) | B |
| Primeiro passo pequeno | Dividir tarefas grandes em passos é um componente da TCC. | Safren 2010 | A |
| Quando / onde começo | Intenção de implementação para a tarefa mais importante. Ajudou crianças com TDAH em tarefas de laboratório. | Gollwitzer & Sheeran 2006; Gawrilow 2011 | C, B |
| Agenda por hora | Tornar o tempo visível ("consciência do tempo", agendamento) é um alvo da TCC para TDAH. | Solanto 2025 | A |
| Minutos estimados e reais | Comparar estimativa e realidade pode calibrar a noção de tempo. A evidência de dificuldade de estimar tempo em adultos com TDAH é **mista**. | Marx 2021; revisão de 2022 | D |
| Estacionar ideias e distrações | Anotar a distração para depois, em vez de segui-la. O módulo de distração da TCC existe, mas não verificamos os detalhes desta técnica. | Safren 2010 (módulo) | D |
| Revisão semanal marcada | Um programa escolar para TDAH (HOPS) faz o aluno agendar momentos de autoavaliação no próprio planner. Não verificamos como os ensaios de TCC com adultos tratam o planejamento semanal. | Langberg (HOPS) | B |
| "Usei o planner em __ de 7 dias" | O automonitoramento funciona em crianças com TDAH. É um **número**, não uma sequência (streak): sequências quebradas diminuem o engajamento. | Reid 2005; Silverman & Barasch 2023 | B, C |
| "O que atrapalhou" → "se acontecer de novo, eu vou" | Planejar como enfrentar obstáculos (coping planning) prevê a manutenção do comportamento meses depois. | Sniehotta 2005 | C |
| "Uma coisa para tirar ou adiar" | Combater o excesso de planos. | Chen 2026 | B |
| Página **Recomeçar** (link em toda página) | Pular um dia não atrapalha a formação do hábito de forma relevante. Marcos de tempo como semana nova e mês novo facilitam recomeçar. Sequências quebradas e autoculpa levam ao abandono. | Lally 2010; Dai, Milkman & Riis 2014; Silverman & Barasch 2023; Chen 2026 | C, B |
| Registro de recomeços | Tratar o recomeço como parte do uso, não como falha. | (escolha de design) | D |
| Pessoa com quem conto a semana | "Responsabilidade compartilhada" foi a principal recomendação das entrevistas. Não há teste quantitativo. | Chen 2026 | D |

**O que ficou de fora de propósito:**
- sequências e correntes de dias;
- marcações de "não fiz";
- contadores de produtividade;
- muitas linhas de tarefa.

Tudo isso faz um dia em branco parecer fracasso.

## Limitações

- **A evidência mais forte é de pacotes de terapia,** com terapeuta, grupo e várias técnicas ao mesmo tempo. Um planner sozinho não reproduz isso.
- **A qualidade dessa evidência é limitada.** A revisão Cochrane (Lopez et al., 2018) classificou a evidência de TCC para adultos com TDAH entre muito baixa e moderada. Contra controles ativos, o efeito é menor (efeito de 0,32, Liu et al., 2023, citado em Solanto 2025).
- **Estudos de população geral não testaram pessoas com TDAH,** como os de hábitos, recomeço e sequências.
- **Parte das fontes é qualitativa, pequena ou com crianças,** como as 22 entrevistas de Chen et al. (2026) e os estudos de laboratório com crianças.
- **Não sabemos se esta edição faz as pessoas usarem o planner por mais tempo.** Se você usar, a contagem semanal de dias e o registro de recomeços ajudam a ver o que acontece com você.

## Referências

- Safren SA et al. (2010). *Cognitive behavioral therapy vs relaxation with educational support for medication-treated adults with ADHD and persistent symptoms: a randomized controlled trial.* JAMA 304(8):875–880. [resumo](https://www.sciencedaily.com/releases/2010/08/100824161434.htm)
- Solanto MV et al. (2010). *Efficacy of meta-cognitive therapy for adult ADHD.* Am J Psychiatry 167(8):958–968. [PubMed](https://pubmed.ncbi.nlm.nih.gov/20231319/)
- Solanto MV (2025). *The efficacy of cognitive-behavioral therapy for adults with ADHD.* World Psychiatry 24(3):378–379. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12434339)
- Lopez PL et al. (2018). *Cognitive-behavioural interventions for ADHD in adults.* Cochrane Database Syst Rev, CD010840. [PubMed](https://pubmed.ncbi.nlm.nih.gov/29566425/)
- Gawrilow C, Gollwitzer PM (2008). *Implementation intentions facilitate response inhibition in ADHD children.* [página](https://www.socmot.uni-konstanz.de/publications/implementation-intentions-facilitate-response-inhibition-adhd-children)
- Gawrilow C, Gollwitzer PM, Oettingen G (2011). If-then plans and executive functions in children with ADHD. J Social and Clinical Psychology. [PDF](https://www.socmot.uni-konstanz.de/sites/default/files/Gawrilow_Gollwitzer_Oettingen_Executive_Function_JSCP_2011.pdf)
- Gollwitzer PM, Sheeran P (2006). Meta-analysis of implementation intentions (94 studies, d = 0.65), as cited in Gawrilow et al.
- Wang G, Wang Y, Gai X (2021). *A meta-analysis of the effects of mental contrasting with implementation intentions on goal attainment.* Front Psychol 12:565202. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC8149892)
- Lally P et al. (2010). *How are habits formed: modelling habit formation in the real world.* Eur J Soc Psychol 40(6). [resumo da UCL](https://www.ucl.ac.uk/news/2009/aug/how-long-does-it-take-form-habit)
- Sniehotta FF et al. (2005). *Action planning and coping planning for long-term lifestyle change.* Eur J Soc Psychol 35(4):565–576. [página](https://kops.uni-konstanz.de/entities/publication/64ae85f9-c062-4bb5-84c2-c85c24a7e717)
- Dai H, Milkman KL, Riis J (2014). *The fresh start effect: temporal landmarks motivate aspirational behavior.* Management Science 60(10):2563–2582. [PDF](https://faculty.wharton.upenn.edu/wp-content/uploads/2014/06/Dai_Fresh_Start_2014_Mgmt_Sci.pdf)
- Silverman J, Barasch A (2023). *On or off track: how (broken) streaks affect consumer decisions.* J Consumer Research 49(6). [resumo](https://www.colorado.edu/business/faculty-research/2023/04/19/or-track-how-broken-streaks-affect-consumer-decisions)
- Chen J, Meng Y, Nie K (2026). *"Not just me and my to-do list": understanding challenges of task management for adults with ADHD.* arXiv:2603.17258 (CSCW 2026). [arXiv](https://arxiv.org/html/2603.17258v1)
- Desrochers B, Tuson E, Magee J (2019). *Evaluation of why individuals with ADHD struggle to find effective digital time management tools.* ASSETS '19, pp. 603–605. (Citado a partir de Chen et al. 2026; não lemos o original.)
- Canela C et al. (2017). *Skills and compensation strategies in adult ADHD: a qualitative study.* PLoS One 12(9):e0184964. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC5617155/)
- Reid R, Trout AL, Schartz M (2005). *Self-regulation interventions for children with attention deficit/hyperactivity disorder.* Exceptional Children. [registro](https://eric.ed.gov/?id=EJ697216)
- Langberg JM et al. *Homework, Organization and Planning Skills (HOPS)*, ensaio randomizado em escolas. [PDF](https://pass.vcu.edu/media/pass/pdfs/HOPSRandomizedTrialSPR.pdf-correctedByPAVE.pdf)
- Marx I et al. (2021). *Meta-analysis: altered perceptual timing abilities in ADHD.* [repositório](https://eprints.soton.ac.uk/456003)
- *Time perception in adult ADHD: findings from a decade, a review* (2022). [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9962130/)
