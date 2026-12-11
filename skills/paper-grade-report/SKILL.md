---
name: paper-grade-report
description: Produce a paper-grade technical report or paper draft from data in any field - experiments, benchmarks, ML/RL training runs, simulations, field or lab trials, user studies, data analyses - with figures generated from the raw data, LaTeX source, a paper-style web page (artifact) and a rendered PDF, every number traceable to its source. Use this whenever the user wants something "paper-grade", "publication-quality", "for the paper", "for my thesis", a "technical report", "nice figures/diagrams" for results, or says a writeup looks like a business report or dashboard and should look like a paper - even if they never mention LaTeX. Also use it when planning experiments or measurements whose results will be written up, to check that the evidence will hold up before anything is written.
---

# Paper-grade report

A paper-grade report is one a skeptical reviewer could check: every number traceable to raw data, figures that are
honest and readable in print, claims no larger than the evidence, and limitations stated by the authors before a
reviewer finds them. It is not a dashboard: no KPI tiles, no "executive summary", no marketing voice.

The work has five phases. The first one is the one people skip and regret: a beautiful paper built on evidence
that does not support its claim is the failure this skill exists to prevent.

## Phase 0 - Frame

Settle, from the conversation and the files (ask only what you cannot infer):
- **Reader and venue**: conference/journal paper, workshop, thesis chapter, internal technical report. This sets
  length, layout (two-column IEEE-like by default; single column for reports and theses, `twocolumn=False`; the
  venue's own class file if the user has one) and tone.
- **The claims**: the 2-4 statements the paper must support. Every figure and table should serve one of them.
- **The evidence on hand**: raw data files, logs, scripts, configs, and where they live.

## Phase 1 - Audit the evidence (and fill the gaps)

For each claim ask: was this measured under the conditions the claim is about, against a meaningful reference,
often enough to know the spread? General principles that apply everywhere:

- **Conditions match the claim.** If the claim is about deployment, the field, real users or held-out data,
  evidence from warm loops, the training set, a simulator or a convenient proxy is not enough - either get the
  real condition or narrow the claim and say "proxy" in the limitations.
- **A reference to compare against**: a baseline, the original implementation, an ablation, a control group.
  When you replace or reimplement something, show equivalence on identical inputs (max |difference| next to the
  size of the effect itself).
- **Variability**: repetitions, seeds, trials; report a spread (median + p95/IQR, mean +- std or a CI), not a
  single run. If one run shows something surprising (a leak, an outlier, a big gain), repeat it before it becomes
  a finding.
- **Full accounting**: costs that occur around the main event (startup, teardown, tails, data preparation) belong
  in totals; a stacked chart's segments must sum to the stated total.
- **Reproducibility**: versions, hardware, seeds, configs and exact commands, recorded next to the data.
- **Durability**: copy scripts and raw data out of temporary folders into the project (e.g.
  `results/<study>/{scripts,data}`) before writing; run long jobs in the background, and restore any system state
  you change automatically (`trap ... EXIT`).

Domain checklists - read the section(s) that match the project: `references/checklists.md` (systems and hardware
benchmarks; ML and RL experiments; robotics, field and lab trials; simulation studies; data analyses and user
studies). Platform specifics (Jetson power rails and clocks, PyTorch GPU timing, ROS 2 isolation):
`references/platform-notes.md`.

When new measurements contradict something said earlier in the conversation, say so plainly and let the
regenerated paper follow the new data.

## Phase 2 - One source for every number

Never type a result into the paper by hand. Two small generators read the raw data:

- `make_figures.py` - every figure as vector PDF (for LaTeX) and SVG (for the web page), plus derived statistics
  (fits, integrals, medians, CIs) written to `figures/stats.json`. Use `scripts/figstyle.py`.
- `make_paper.py` - text, tables and numbers, built with `scripts/paper_builder.py` (add the skill's `scripts/`
  to `sys.path` or copy the two files next to the generators).

`paper_builder.Paper(title, abstract, authors=..., date=..., twocolumn=True)` takes figures (`P.fig`), tables
(`P.table`), references (`P.ref`) and sections (`P.section(title, label, blocks)` with blocks `('p', text)`,
`('h', subsection)`, `('list', items)`, `('eq', latex, mathtext)`, `('fig', key)`, `('tab', key)`). Text is a
small LaTeX subset (see the module docstring). Write text as f-strings over the data (`f'{median_ms:.0f}\\,ms'`);
`write()` warns if an un-formatted `{f0(...)}` or raw LaTeX leaks into the HTML - the classic bug when one piece
of a concatenated string misses its `f` prefix.

## Phase 3 - Figures

Pick each figure by the message it must carry:

| Message | Form |
|---|---|
| How the system/method works | Diagram (matplotlib patches), annotated with measured values pulled from the data |
| Why something happens | Mechanism plot: the explaining variable on x, regimes labelled (log axes when it spans decades) |
| A beats B | Grouped bars or dot plot with spread (error bars/CI), one shared axis for all methods |
| Where the time/cost/error goes | Stacked horizontal bars, one per condition, segments summing to the stated total |
| Behaviour over time | Line/trace with the event window shaded and any integration window marked |
| Stability over many runs | Per-run scatter + trend; axis range wide enough not to exaggerate noise |
| Distribution | Histogram, ECDF or box/violin with the raw points when n is small |
| Scaling | Measured points + fitted trend, both axes labelled with units |

Rules that matter in review:
- Use `figstyle.py` (serif STIX fonts, Okabe-Ito colorblind-safe palette, 3.45 in / 7.1 in column widths, PDF + SVG).
- **Look at every figure after rendering** (read the PDF or PNG): overlapping labels, text overflowing boxes,
  legends covering data, clipped ticks.
- Honest axes: no zooming that turns noise into a trend; units on every axis; zero-based bars.
- Figure, table and text must agree; derived numbers come from `stats.json`.

## Phase 4 - Write

Default structure (rename to fit the field): Title; Abstract with the key numbers; I Introduction (context, the
question, contributions as a short list, what is *not* evaluated); II Method/System (diagram, equations);
III Implementation or Materials; IV Experimental setup (a setup table: hardware/software/versions/data/protocol/
metrics); V Results (one subsection per claim, each figure followed by a paragraph stating the numbers and what
they mean); VI Discussion (implications, recommendations, limitations); VII Conclusion; References.

Voice: plain academic prose - "takes 232 ms", "improves success from 61% to 78% (5 seeds)", never "blazing fast"
or "game-changing"; claims bounded by what was measured; limitations written by the authors. Cite only
references you are certain exist (authors, title, venue, year) and never invent one. Leave the author line as a
placeholder unless the user gives names.

## Phase 5 - Produce and verify outputs

1. `paper.tex` + `figures/*.pdf`. Compile with `pdflatex` (twice) if available. If TeX Live is missing and an
   install is not allowed, do not work around it: say the source is uncompiled and builds on Overleaf.
2. `paper.html` - the same paper as a light "paper sheet" page (inline SVG figures, equations as SVG).
3. `paper.pdf` - from `pdflatex`, or `python3 scripts/html_to_pdf.py paper.html paper.pdf` (headless Firefox
   via geckodriver).
4. **Read every page of the PDF** before delivering and fix what you see: literal LaTeX in the text, tables
   running off the page, oversized equations, mismatched numbering.
5. If an Artifact tool is available, publish `paper.html` and attach `paper.pdf`, `paper.tex` (contentType
   `text/plain`) and each `figures/*.pdf` under `figures/` (zip archives cannot be attached). Otherwise give paths.
6. Tell the user what is measured, what is a proxy and what is still open, in that order of confidence.

## Pitfalls seen in practice

- Numbers from steady-state or idealized conditions differ from the real case (an isolated run after idle was
  31% slower than back-to-back; energy integrated only over the busy window missed most of it).
- A single run "showed" a memory leak that a repeat did not reproduce.
- `pkill -f <pattern>` inside a shell command can kill that shell; kill by PID. Snap-confined helpers may refuse
  signals even from root - reuse them instead (the PDF script does).
- LaTeX-to-HTML: `\,` in running text, `\hat` followed by a space, `P_\mathrm{idle}` subscripts, accents in
  author names; number tables in order of appearance as LaTeX does (the builder handles these).
- Text-heavy tables overflow the page unless they use `tabularx` / wrapping columns (put an `X` in the spec).
