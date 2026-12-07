# eink-planner

🇺🇸 [English](README.md) · 🇧🇷 **Português** · 🇪🇸 [Español](README.es.md)

Um gerador de **planners anuais em PDF, leves e totalmente com hiperlinks**. Funciona em leitores
e-ink (reMarkable, Kindle Scribe, Boox, Supernote) e em tablets (iPad com GoodNotes, Notability
ou Noteshelf; tablets Android com Samsung Notes, Xodo, …). Também funciona em qualquer outro
lugar que abra PDF.

O resultado é um único `.pdf` independente, navegado só com toques:
ano → mês → semana → dia, além de páginas de notas e de reunião para cada dia. Tudo é
desenhado em **vetor puro** com as fontes nativas do PDF, então um ano inteiro (~1.600 páginas)
ocupa poucos MB e fica nítido em qualquer zoom.

| Índice | Mês | Semana | Dia |
|---|---|---|---|
| ![índice](assets/index.png) | ![mês](assets/month.png) | ![semana](assets/week.png) | ![dia](assets/day.png) |
| **Notas** | **Reunião** | **Revisão semanal** | **Variações** |
| ![notas](assets/notes.png) | ![reunião](assets/meeting.png) | ![revisão](assets/checkin.png) | ![pt](assets/variant-pt-month-holidays.png) ![es](assets/variant-es-ipad-dots-hours.png) |

## Recursos

- **Interface ou linha de comando**: `./run.sh ui` abre um formulário no navegador; `eink-planner` faz o mesmo pelo terminal. Os dois montam o próprio venv.
- **3 idiomas**: inglês, português e espanhol (`--lang en|pt|es`). Nomes de meses e dias da
  semana, todos os rótulos, formatos de data e marcadores são traduzidos.
- **Feriados** de ~150 países e de seus estados/províncias (`--holidays BR`, `BR-SP`, `PT`,
  `ES-MD`, `US-CA`, …). Eles aparecem no índice, no mês, na semana e no dia, no idioma do planner.
- **Layouts**: tamanhos de página para e-ink e tablets, semana começando na segunda ou no
  domingo, quantidade de páginas por dia, áreas de escrita pautadas / pontilhadas / quadriculadas,
  agenda por hora opcional e modo canhoto.
- **Edição Foco** (`--edition focus`): para quem costuma abandonar o planner, por exemplo quem tem TDAH.
  Tem página do dia com Top 3, página Recomeçar e revisão semanal sem culpa, com base em pesquisas. Veja [abaixo](#edição-foco).
- **Fluxo semanal**: `Planejamento da semana → [Dia → Notas → Reunião 1 → Reunião 2] ×7 → Revisão → próxima semana`.
- **Navegação por toque em todo lugar**:
  - Os calendários mensais levam aos dias e às semanas.
  - Uma faixa de 7 dias pula entre os dias da semana atual.
  - Uma barra de abas liga as páginas de cada dia.
  - Abas de meses (JAN–DEZ) e um botão ☰ de início ficam em todas as páginas.
- **Marcadores do PDF** (sumário) para o painel de navegação do leitor.
- **Leve e rápido**: cerca de 1 minuto e cerca de 4 MB para um ano inteiro com todos os tipos de página.

## Edição Foco

Muita gente começa um planner com empolgação e larga em poucas semanas, principalmente quem
tem TDAH. A edição Foco foi feita para quem **volta depois de dias sem abrir o planner**:

- **Como vou usar este planner:** uma página para preencher uma vez. Ela define depois de qual
  hábito você abre o planner, o alarme no celular e o que fazer quando parar.
- **Recomeçar:** link em todas as páginas (a seta circular no topo). Diz para não preencher o
  passado, ir para hoje e escrever uma coisa só.
- **Dia com menos tarefas:**
  - Top 3, com a linha 1 marcada "se o dia estiver difícil, só esta";
  - primeiro passo, e quando/onde começar;
  - agenda por hora;
  - minutos estimados e reais;
  - espaço para estacionar distrações.
- **Revisão semanal:** "usei o planner em __ de 7 dias (qualquer número conta)", sem sequências.
  Também tem um plano para o obstáculo da semana e uma coisa para tirar da lista.

```bash
./run.sh --edition focus --lang pt --holidays BR
```

| Como vou usar | Recomeçar | Dia | Revisão |
|---|---|---|---|
| ![como vou usar](assets/focus-setup.png) | ![recomeçar](assets/focus-restart.png) | ![dia](assets/focus-day.png) | ![revisão](assets/focus-checkin.png) |

**Cada elemento está ligado à sua fonte,** de ensaios de TCC para adultos com TDAH a pesquisas
sobre hábitos e recomeços; alguns estão marcados como escolha de design. As fontes, o nível de
evidência de cada elemento e as limitações estão em [docs/focus.pt-BR.md](docs/focus.pt-BR.md). É uma edição *inspirada* em pesquisas: não foi testada
como planner e **não é tratamento**.

## Como usar

Você precisa do [Python](https://www.python.org/downloads/) 3.10 ou mais novo. Baixe ou clone
este repositório, abra um terminal na pasta dele e escolha uma das opções abaixo. Na primeira
vez, é criado um ambiente Python próprio (`.venv`) com tudo instalado nele, o que leva cerca
de um minuto. O Python do seu sistema não é alterado.

### Opção 1: a interface (mais fácil)

```bash
./run.sh ui          # Windows: run.bat ui
```

O navegador abre um formulário em que você escolhe ano, idioma, aparelho, layout e feriados.
Ao lado, uma **pré-visualização ao vivo** redesenha a página que você está olhando (índice,
mês, semana, dia…) a cada mudança, sem gerar o PDF inteiro. Clique nela para ampliar, e escolha
uma data para ver um dia específico. Quando estiver do seu gosto, clique em **Gerar PDF** e baixe o arquivo. O formulário também mostra o comando equivalente
para o terminal. Tudo roda só no seu computador; aperte `Ctrl+C` no terminal para encerrar.

![interface](assets/ui.png)

### Opção 2: a linha de comando

```bash
./run.sh --year 2027 --lang pt --holidays BR     # Windows: run.bat --year 2027 --lang pt --holidays BR
./run.sh --help                                  # todas as opções
```

### Opção 3: cuidar do venv você mesmo

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .
eink-planner --year 2027 --lang pt --holidays BR    # linha de comando
eink-planner-ui                                     # interface
```

Dentro do venv, `eink-planner …` e `python -m planner …` também continuam funcionando.

O comando gera `planner-2027-pt.pdf` (ou o nome que você passar em `-o`). Copie para o seu aparelho:
- **reMarkable**: pelo app de desktop ou por my.remarkable.com.
- **Kindle Scribe**: pelo Send to Kindle, mantendo o PDF como está (sem converter).
- **Boox**: pelo app Boox ou por cabo USB.
- **iPad**: abra no GoodNotes, Notability ou Noteshelf e importe como PDF. Os links funcionam lá.
- **Android**: abra em qualquer app de anotação em PDF.

Sem `--year`, o planner é gerado para o ano atual, ou para o próximo ano a partir de outubro.

## Exemplos

Com o venv ativado, use `eink-planner`; sem ativar, use `./run.sh` (ou `run.bat`) no lugar.

```bash
# Português, feriados nacionais do Brasil
eink-planner --year 2027 --lang pt --holidays BR

# Feriados de São Paulo (nacionais + estaduais) + pontos facultativos (Carnaval, Corpus Christi...)
eink-planner --lang pt --holidays BR-SP --holiday-categories public,optional

# Tamanho de iPad, semana começando no domingo
eink-planner --lang pt --holidays BR --size ipad --week-start sun

# reMarkable / Kindle Scribe, só Dia + Notas, pontilhado, agenda das 7h às 21h
eink-planner --lang pt --size eink --day-pages standard --style dots --hours 7-21

# Canhoto, com nome de arquivo personalizado
eink-planner --lang pt --left-handed -o meu-planner.pdf

# Devocional bíblico (versículo no dia + página semanal guiada)
eink-planner --lang pt --reading bible-devotional --reading-style guided

# Leitura contínua da Bíblia (NT + Salmos + Provérbios) com página diária dedicada
eink-planner --lang pt --reading bible-continuous --reading-mode page

# Meditações estoicas diárias e semanais (Marco Aurélio, Sêneca, Epicteto)
eink-planner --lang pt --reading stoic --reading-style guided

# Olhada rápida sem gerar o PDF: PNGs de alguns tipos de página (cerca de 1 segundo)
eink-planner --lang pt --holidays BR --size ipad --preview day,month,week -o preview/
```

## Opções

| Opção | Valores | Padrão |
|---|---|---|
| `--year` | ex.: `2027` | ano atual (próximo ano a partir de outubro) |
| `--lang` | `en`, `pt`, `es` | `en` |
| `--edition` | `classic`, `focus` (veja [Edição Foco](#edição-foco)) | `classic` |
| `--holidays` | código do país, opcionalmente `-ESTADO`, separados por vírgula: `BR`, `BR-SP`, `PT`, `BR,US` | nenhum |
| `--holiday-categories` | ex.: `public`, `public,optional` | `public` |
| `--size` | `letter`, `a4`, `eink`, `ipad`, `ipad-mini`, `android` ou `LARGURAxALTURA` em pontos | `letter` |
| `--week-start` | `mon` (segunda, numeração ISO), `sun` (domingo; a semana com 1º de janeiro é a semana 1) | `mon` |
| `--day-pages` | `full` (dia, notas, 2 reuniões) · `standard` (dia, notas) · `minimal` (só o dia) · ou uma lista como `day,meeting,reading` | `full` (Foco: `minimal`) |
| `--style` | `ruled` (pautado), `dots` (pontilhado), `grid` (quadriculado) | `ruled` |
| `--hours` | ex.: `7-21`: a página do dia ganha uma agenda por hora; `off` desliga | desligado (coluna "plano" livre); Foco: `8-20` |
| `--left-handed` | coloca as abas dos meses na borda esquerda | desligado |
| `--reading` | `off`, `bible-devotional` (versículos curados), `bible-continuous` (NT + Salmos + Provérbios), `stoic` (Marco Aurélio, Sêneca, Epicteto) | `off` |
| `--reading-mode` | `compact` (versículo no dia + página semanal), `page` (página diária + semanal), `weekly` (só página semanal) | `compact` |
| `--reading-style` | `minimal` (reflexão livre), `guided` (3 seções guiadas) | `minimal` |
| `-o`, `--output` | arquivo de saída (com `--preview`: pasta de saída) | `planner-ANO-IDIOMA.pdf` (`preview/`) |
| `--preview` | gera PNGs de tipos de página em vez do PDF: `index`, `month`, `week`, `day`, `notes`, `meeting`, `reading`, `checkin`, `reading_week`, `setup` e `restart` (Foco), uma lista ou `all` | desligado |
| `--preview-date` | data mostrada nas prévias de mês/semana/dia, ex.: `2027-04-21` | primeiro feriado, senão a 2ª semana |

### Tamanhos de página

Os tamanhos de tablet seguem a proporção da tela, então a página ocupa a tela inteira, sem faixas.

| `--size` | Pontos | Indicado para |
|---|---|---|
| `letter` | 612 × 792 | impressão (EUA), genérico |
| `a4` | 595 × 842 | impressão (A4) |
| `eink` | 612 × 816 (3:4) | reMarkable 2 / Paper Pro, Kindle Scribe, Boox Note Air, Supernote, iPad Pro 12,9" |
| `ipad` | 612 × 880 | iPad (10ª geração), iPad Air, iPad Pro 11" |
| `ipad-mini` | 612 × 932 | iPad mini |
| `android` | 612 × 979 (16:10) | Galaxy Tab S e a maioria dos tablets Android |

### Feriados

Os feriados vêm do pacote [`holidays`](https://pypi.org/project/holidays/). Ele é instalado
automaticamente. Use os
[códigos ISO 3166](https://pt.wikipedia.org/wiki/ISO_3166-1_alfa-2), opcionalmente seguidos do
estado: `BR-SP`, `BR-RJ`, `BR-MG`, `PT-11`, `ES-CT`, `US-NY`, ….

Para o Brasil, com `--lang pt`, os nomes aparecem em português (Tiradentes, Natal…). As
categorias são:

- `public`: feriados nacionais (e estaduais, quando você informa o estado).
- `optional`: pontos facultativos (Carnaval, Quarta-feira de Cinzas, Corpus Christi, Dia do
  Servidor Público, vésperas de Natal e Ano-Novo).

Os feriados aparecem destacados no índice (com uma lista por mês), no calendário do mês, no
planejamento da semana, na página do dia e nos marcadores do PDF.

## Estrutura

| Seção | Páginas |
|---|---|
| Índice (visão geral do ano + lista de feriados) | 1 |
| Calendários mensais | 12 |
| Por semana | 1 planejamento + (páginas do dia × cada dia) + 1 revisão |

As semanas cobrem o ano inteiro, inclusive as semanas parciais do começo e do fim. Com
`--week-start mon`, as semanas usam a numeração ISO: em 2027, os dias 1º a 3 de janeiro ficam
na semana 53 de 2026.

```
run.sh / run.bat        atalhos de um passo (criam o .venv na primeira vez)
pyproject.toml          metadados do pacote, dependências, comandos `eink-planner`
build_planner.py        atalho de compatibilidade para a linha de comando
planner/cli.py          linha de comando (eink-planner)
planner/ui.py, ui.html  interface web local (eink-planner-ui); roda a linha de comando
planner/config.py       opções e predefinições de tamanho e de páginas por dia
planner/i18n.py         traduções e formatos de data (EN / PT / ES)
planner/holidays_src.py busca de feriados
planner/weeks.py        semanas, números das semanas, ordem das páginas
planner/draw.py         primitivas de desenho, abas de navegação, estilos de escrita
planner/pages.py        um renderizador por tipo de página
tests/                  testes (pytest)
scripts/render.py       renderiza páginas em PNG (amostra, uma data ou números de página)
scripts/compare.py      comparação antes/depois de dois PDFs (páginas, links, pixels)
scripts/screenshots.py  regenera as imagens acima
AGENTS.md               guia para agentes de código (o CLAUDE.md aponta para ele)
```

## Personalização

- **Novo idioma**: copie um bloco em `planner/i18n.py`, traduza e adicione o código em `LANGS`.
  O texto desenhado precisa estar dentro do Latin-1 (as fontes nativas do PDF não desenham
  outros caracteres). O `pytest` verifica isso.
- **Alterar uma página**: os renderizadores em `planner/pages.py` são funções pequenas e
  independentes. Os links são resolvidos pela ordem das páginas, então você nunca precisa
  controlar números de página na mão.
- **Cores e margens**: veja as constantes no início de `planner/draw.py`.

## Usando um agente de código

O repositório inclui o [`AGENTS.md`](AGENTS.md), um guia para agentes de código como Claude
Code, Codex, Cursor, GitHub Copilot ou Gemini CLI. Ele explica como montar o venv, rodar o
gerador, ver as páginas geradas, testar, e as regras que mantêm o PDF correto. A maioria dos
agentes lê o arquivo sozinha (o Claude Code lê pelo `CLAUDE.md`). O guia está em inglês, o que
é o padrão para agentes, mas você pode conversar com o agente em português.

Abra um terminal na pasta do projeto, inicie o agente e descreva o que quer com suas palavras.
Por exemplo:

- "Gere meu planner de 2027 em português com os feriados de São Paulo, no tamanho do iPad."
- "Adicione uma página de hábitos depois da página de notas de cada dia."
- "Adicione o francês como quarto idioma."
- "Mostre o número da semana ISO em todas as páginas de dia."

O `AGENTS.md` orienta o agente a:
- gerar um PDF de teste;
- renderizar as páginas que mudou e olhar para elas;
- comparar com a versão anterior usando `scripts/compare.py`;
- rodar os testes.

Peça para ele mostrar as páginas renderizadas antes de aceitar a mudança.

## Desenvolvimento

```bash
pip install -e ".[dev]"
pytest                        # ~2 min: calendários 2020–2040, CLI, interface, 5 builds completos
```

Os PDFs gerados são ignorados pelo git. Gere localmente ou anexe a uma release no GitHub.

## Aviso

Este projeto é uma **implementação independente e original** de um layout comum de planner
(mês / semana / dia / reunião). **Não tem afiliação, endosso ou derivação de nenhum produto ou
marca comercial de planner.** Nenhum arquivo de planner de terceiros está incluído neste
repositório.

## Licença

[MIT](LICENSE) © 2026 Leandro Oricchio
