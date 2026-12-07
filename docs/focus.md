# Focus edition

🇺🇸 **English** · 🇧🇷 [Português](focus.pt-BR.md) · 🇪🇸 [Español](focus.es.md)

The Focus edition is a lighter version of the planner. It is meant for people who have tried a planner before and stopped using it, which is very common with ADHD. This document maps every element on the pages to its source and evidence level. Some elements come from studies, others are design choices, and the table says which.

```bash
./run.sh --edition focus --holidays US      # or pick "Focus" in the interface
```

| How I'll use it | Restart | Day | Weekly review |
|---|---|---|---|
| ![setup](../assets/focus-setup.png) | ![restart](../assets/focus-restart.png) | ![day](../assets/focus-day.png) | ![check-in](../assets/focus-checkin.png) |

> **This is not a treatment.** No study has tested *this* planner, or any planner layout for ADHD. The edition combines parts of tested therapy programs with findings from behavioral research. It is "informed by" research, not "validated". If ADHD gets in the way of your life, talk to a professional. Cognitive-behavioral therapy (CBT) for ADHD, which teaches exactly this kind of calendar and task-list use, has evidence of its own.

## Why people drop their planner

There are almost no quantitative studies of this. What there is:
- Adults with ADHD rate calendars, to-do lists and planners as **less effective** than people without ADHD do, even though they adopt them at similar rates (Desrochers et al., 2019, as cited in Chen et al., 2026).
- In 22 interviews with adults with ADHD (Chen et al., 2026), plans were "written with enthusiasm, but then abandoned", leading to **cycles of disappointment and self-blame**. Participants also described:
  - overestimating what fits in a day;
  - anxiety about writing a plan "I know I won't follow";
  - organizing the app instead of doing the task;
  - tools that become "invisible after a few days" without an outside reminder.

That gives the edition its design principle: **design for the person coming back after two weeks away.** That person needs fewer things to fill in, no "failed" markers anywhere, and an obvious way back in.

## How to use it

1. **First day, about 10 minutes:** fill in *How I'll use this planner* (the **MY PLAN** button on the index).
   - Pick the habit **after which** you'll open the planner, for example after your coffee.
   - **Set the phone alarm.** A PDF can't remind anyone of anything.
2. **Every day, 2 minutes:**
   - Write the **Top 3**. Only line 1 matters on a hard day.
   - Write the **first tiny step** for #1, and **when/where** you'll start it.
   - Ideas and distractions go in the **Parking lot**.
3. **Once a week, 15 minutes:** do the *Check-in*.
   - Note how many days you used the planner. Any number counts.
   - Note what worked and what got in the way, and make an "if it happens again, I will..." plan.
   - Pick next week's Top 3 and one thing to drop.
4. **When you stop for a while** (you will): tap the **circular arrow** at the top of any page. The *Restart* page tells you not to fill in the past, to go to today, and to write one thing.

The Focus edition builds **only the day page**, with an 8:00–20:00 schedule. That means fewer pages and less blank space. You can change this with `--day-pages standard` and `--hours 7-22` (or `--hours off`). The index, months and weeks are the same as in the classic edition.

## Each element and the research behind it

Evidence levels:
- **A:** randomized trial in adults with ADHD. The element was one part of a therapy program that was tested as a whole.
- **B:** ADHD, but in children, in lab tasks, or in a qualitative study.
- **C:** research on the general population, not focused on ADHD.
- **D:** a design choice, with mixed or only indirect evidence.

| Element | Why | Sources | Level |
|---|---|---|---|
| A daily calendar and task list as the core | Safren's CBT program calls the calendar and task list system the foundation of the treatment. Solanto's trial targeted time management, organization and planning. | Safren 2010; Solanto 2010; Solanto 2025 | A |
| "Every day, right after I ___, I open the planner" | "When X, I do Y" plans (implementation intentions) make action more likely. Habits form through repetition tied to a stable cue. | Gollwitzer & Sheeran 2006; Lally 2010; Gawrilow 2008/2011 | C, B |
| Phone alarm | External reminders and cues are part of CBT's distractibility module. Without outside reinforcement, tools "become invisible". | Safren 2010; Chen 2026 | A, B |
| "One place" | "If it's not in the planner, it doesn't exist" appears in a presentation of Solanto's program. We only saw it in slides, not in the trial. | Solanto (slides, secondary) | D |
| Wish, outcome, obstacle and an if-then plan | Mental contrasting with implementation intentions (MCII) has a small-to-medium effect on reaching goals (g = 0.34, with publication bias). | Wang, Wang & Gai 2021 | C |
| **Top 3** instead of 11 tasks | Prioritizing is a CBT component. Adults with ADHD overestimate what fits in a day. | Safren 2010; Solanto 2010; Chen 2026 | A, B |
| Line 1: "if the day is hard, just this one" | An "ideal" plan alongside a "baseline" plan, so that doing less is not a failure. | Chen 2026 (design implications) | B |
| First tiny step | Breaking large tasks into steps is a CBT component. | Safren 2010 | A |
| When / where I start | An implementation intention for the most important task. It helped children with ADHD in lab tasks. | Gollwitzer & Sheeran 2006; Gawrilow 2011 | C, B |
| Hourly schedule | Making time visible ("time awareness", scheduling) is a target of CBT for ADHD. | Solanto 2025 | A |
| Estimated vs. real minutes | Comparing estimates with reality may calibrate time sense. The evidence for time-estimation problems in adults with ADHD is **mixed**. | Marx 2021; 2022 review | D |
| Parking lot for ideas and distractions | Write the distraction down for later instead of following it. CBT has a distractibility module, but we did not verify the details of this technique. | Safren 2010 (module) | D |
| A scheduled weekly review | A school program for ADHD (HOPS) has students schedule self-evaluation times in their planners. We did not verify how the adult CBT trials handle weekly planning. | Langberg (HOPS) | B |
| "I used the planner on __ of 7 days" | Self-monitoring works in children with ADHD. It is a **count**, not a streak: broken streaks reduce engagement. | Reid 2005; Silverman & Barasch 2023 | B, C |
| "What got in the way" → "if it happens again, I will" | Planning how to cope with obstacles (coping planning) predicts keeping up a behavior months later. | Sniehotta 2005 | C |
| "One thing to drop or postpone" | Counters over-planning. | Chen 2026 | B |
| **Restart** page (linked from every page) | Missing a day does not materially affect habit formation. Temporal landmarks such as a new week or month make fresh starts easier. Broken streaks and self-blame lead to dropping out. | Lally 2010; Dai, Milkman & Riis 2014; Silverman & Barasch 2023; Chen 2026 | C, B |
| Restart log | Treats restarting as part of using the planner, not as a failure. | (design choice) | D |
| Someone I tell about my week | "Relational accountability" was the interviews' main recommendation. It has not been tested quantitatively. | Chen 2026 | D |

**Left out on purpose:**
- streaks and chains of days;
- "didn't do it" marks;
- productivity scores;
- lots of task lines.

All of these make a blank day look like a failure.

## Limitations

- **The strongest evidence is for therapy packages,** with a therapist, a group and several techniques at once. A planner on its own does not reproduce that.
- **The quality of that evidence is limited.** The Cochrane review (Lopez et al., 2018) rated the evidence for CBT in adult ADHD as very low to moderate. Against active controls the effect is smaller (effect size 0.32, Liu et al., 2023, as cited in Solanto 2025).
- **The general-population studies did not test people with ADHD,** such as the ones on habits, fresh starts and streaks.
- **Some sources are qualitative, small or about children,** such as the 22 interviews in Chen et al. (2026) and the lab studies with children.
- **We don't know whether this edition keeps people using a planner longer.** If you use it, the weekly day count and the restart log will show you what happens in your case.

## References

- Safren SA et al. (2010). *Cognitive behavioral therapy vs relaxation with educational support for medication-treated adults with ADHD and persistent symptoms: a randomized controlled trial.* JAMA 304(8):875–880. [summary](https://www.sciencedaily.com/releases/2010/08/100824161434.htm)
- Solanto MV et al. (2010). *Efficacy of meta-cognitive therapy for adult ADHD.* Am J Psychiatry 167(8):958–968. [PubMed](https://pubmed.ncbi.nlm.nih.gov/20231319/)
- Solanto MV (2025). *The efficacy of cognitive-behavioral therapy for adults with ADHD.* World Psychiatry 24(3):378–379. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12434339)
- Lopez PL et al. (2018). *Cognitive-behavioural interventions for ADHD in adults.* Cochrane Database Syst Rev, CD010840. [PubMed](https://pubmed.ncbi.nlm.nih.gov/29566425/)
- Gawrilow C, Gollwitzer PM (2008). *Implementation intentions facilitate response inhibition in ADHD children.* [page](https://www.socmot.uni-konstanz.de/publications/implementation-intentions-facilitate-response-inhibition-adhd-children)
- Gawrilow C, Gollwitzer PM, Oettingen G (2011). If-then plans and executive functions in children with ADHD. J Social and Clinical Psychology. [PDF](https://www.socmot.uni-konstanz.de/sites/default/files/Gawrilow_Gollwitzer_Oettingen_Executive_Function_JSCP_2011.pdf)
- Gollwitzer PM, Sheeran P (2006). Meta-analysis of implementation intentions (94 studies, d = 0.65), as cited in Gawrilow et al.
- Wang G, Wang Y, Gai X (2021). *A meta-analysis of the effects of mental contrasting with implementation intentions on goal attainment.* Front Psychol 12:565202. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC8149892)
- Lally P et al. (2010). *How are habits formed: modelling habit formation in the real world.* Eur J Soc Psychol 40(6). [UCL summary](https://www.ucl.ac.uk/news/2009/aug/how-long-does-it-take-form-habit)
- Sniehotta FF et al. (2005). *Action planning and coping planning for long-term lifestyle change.* Eur J Soc Psychol 35(4):565–576. [page](https://kops.uni-konstanz.de/entities/publication/64ae85f9-c062-4bb5-84c2-c85c24a7e717)
- Dai H, Milkman KL, Riis J (2014). *The fresh start effect: temporal landmarks motivate aspirational behavior.* Management Science 60(10):2563–2582. [PDF](https://faculty.wharton.upenn.edu/wp-content/uploads/2014/06/Dai_Fresh_Start_2014_Mgmt_Sci.pdf)
- Silverman J, Barasch A (2023). *On or off track: how (broken) streaks affect consumer decisions.* J Consumer Research 49(6). [summary](https://www.colorado.edu/business/faculty-research/2023/04/19/or-track-how-broken-streaks-affect-consumer-decisions)
- Chen J, Meng Y, Nie K (2026). *"Not just me and my to-do list": understanding challenges of task management for adults with ADHD.* arXiv:2603.17258 (CSCW 2026). [arXiv](https://arxiv.org/html/2603.17258v1)
- Desrochers B, Tuson E, Magee J (2019). *Evaluation of why individuals with ADHD struggle to find effective digital time management tools.* ASSETS '19, pp. 603–605. (Cited from Chen et al. 2026; we did not read it.)
- Canela C et al. (2017). *Skills and compensation strategies in adult ADHD: a qualitative study.* PLoS One 12(9):e0184964. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC5617155/)
- Reid R, Trout AL, Schartz M (2005). *Self-regulation interventions for children with attention deficit/hyperactivity disorder.* Exceptional Children. [record](https://eric.ed.gov/?id=EJ697216)
- Langberg JM et al. *Homework, Organization and Planning Skills (HOPS)*, randomized trial in schools. [PDF](https://pass.vcu.edu/media/pass/pdfs/HOPSRandomizedTrialSPR.pdf-correctedByPAVE.pdf)
- Marx I et al. (2021). *Meta-analysis: altered perceptual timing abilities in ADHD.* [repository](https://eprints.soton.ac.uk/456003)
- *Time perception in adult ADHD: findings from a decade, a review* (2022). [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9962130/)
