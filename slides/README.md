# Governor's Challenge slides

## Editable export-risk and ETR appendix deck

The [consolidated executed notebook](../notebooks/2026-10-15_export_risk_and_ETR_appendix.ipynb)
contains the CPI main slide and all appendix evidence. The separate
two-page PowerPoint consists of the CPI main slide followed by
one appendix page. That appendix places all five primary ETR macro responses
beside GDP forecasts under Baseline, -5% and -10% export levels. A separate
appendix-only file contains exactly one slide. The main deck's chosen page 23
and the distinct oil baseline remain unchanged. CPI is the selected main
export-risk outcome. GDP appears in the single appendix page.

Export presentation charts end at 2028Q2. The main CPI/GDP sidebars identify
"Initial impact: 2026Q4", with a vertical marker on the same quarter. The
eight-quarter shock and imposed 2028Q4 recovery remain in the full notebook
evidence. Cropping the displayed horizon does not change the model scenario.

The editable export presentation follows the supplied oil-slide reference:
title/subtitle placement, larger chart and legend, and a taller scenario box.
Chart axes, ticks and legends use **Verdana Bold**. Other slide text uses
the Verdana family. The separate appendix keeps its six panels and uses the
same chart face. Shared fonts for unrelated team slides are unchanged.

`build_export_appendix.mjs` reads `data/export_ETR_appendix_2026-10-15.json`.
The notebook's public `risk_appendix.slide_packet(saved)` regenerates that
literal chart packet from its hash-checked evidence. Charts, text and speaker
notes are editable. Each native chart has its own embedded workbook snapshot.
Native dashed 5th/95th-percentile curves represent the notebook's shaded 90%
intervals. Every primary ETR macro outcome is included. The notebook also
contains all three orderings, both ETR measures and the finite growth
alternative that is separate from the export-amount cases.

The PowerPoint builder uses the Codex presentation runtime, separate from
the Python PDF builder. In that runtime, place the `.mjs` in a private build
directory linked to the bundled Node dependencies and run:

```text
node build_export_appendix.mjs <absolute-data-json> <output-workspace> <presentation-skill-dir> <runtime-python> <Verdana-font-dir>
```

Add `--appendix-only` for the standalone one-slide appendix. Detailed duration,
prior and lag/ordering checks remain in the notebook. Set `RUNTIME_NODE_MODULES`
to the bundled dependency directory. The builder
writes draft previews and a private validation receipt under `build/`, and
the validated PPTX under `output/`. It requires a fresh output filename and
workspace. It does not fetch data or estimate a model. Ordinary readers need
only the delivered PPTX or the executed notebook. Local generated PDF/PNG
outputs remain outside the committed `slides/output/` directory.

The presentation, its graphs and its style guide, all generated from a few small files.
Change a style file or the deck text, run one command (or push to GitHub), get a fresh deck.

![Deck preview](output/preview_contact_sheet.png)

| Read this | What it is |
|---|---|
| [`output/BoC_Style_Guide.pdf`](output/BoC_Style_Guide.pdf) | **For people.** Colours, fonts, layout and blocking, progress bar, graph style, how to edit |
| [`output/BoC_Presentation.pdf`](output/BoC_Presentation.pdf) | The whole deck (26 slides) |
| [`output/slide_plan.md`](output/slide_plan.md) | Every slide, its section, working title, owner and status |
| [`output/preview/`](output/preview) | One PNG per slide |
| [`output/charts/`](output/charts) | Every graph on its own, PNG and PDF, standalone titles |

Style: **Layout B** (headline, progress bar of sections, plain text box), **Vintage Hues** palette, **DejaVu Sans**.

## Run it

Nothing to install as a package: `build.py` finds `src/` itself, and this folder does not touch the repo's `pyproject.toml`.

```
pip install -r requirements.txt        # Python 3.10+ (on Windows use `py -3.12` if `python` is the Store stub)
python build.py                        # the whole deck -> output/BoC_Presentation.pdf, preview/, slide_plan.md
python build.py --palette fiery_ocean  # try another palette without editing any file
python build_guide.py                  # the style guide -> output/BoC_Style_Guide.pdf
python build_guide.py --charts         # every graph on its own -> output/charts/
```

`build.py` does one thing: it rebuilds the entire deck from `content/deck.toml`.

## The deck

`content/deck.toml` is the outline: 26 slides in 6 sections (Overview, Global, Domestic, VAR forecast, Risks, Conclusion),
each with an owner. The sections are the progress bar at the top of every slide. Where a graph is not built yet the slide is a
marked **placeholder** (dashed box, what goes there, who owns it). `output/slide_plan.md` lists all 26 with their status
(built, needs text, placeholder). To turn a placeholder into a real slide, write the graph (below) and replace
`type = "placeholder"` + `note = ...` with `type = "chart"` + `chart = "name"`.

## Which file do I edit?

| I want to change | Edit | |
|---|---|---|
| Colours | `style/palette.toml` | `palette_library.toml` holds every palette tried |
| Font, any text size | `style/fonts.toml` | |
| Line thickness, grid, axes, bars, legend, graph size | `style/graphs.toml` | **the one file for graph format** |
| Where a block sits on a slide, the progress bar | `style/layout.toml` | zones in inches, `[x, y, width, height]` |
| Slide order, headlines, text, sections, owners | `content/deck.toml` | one of each slide type: `content/examples.toml` |
| A graph, or add one | `charts/<topic>.py` | copy `charts/_template.py` |
| A number quoted in slide text | `charts/facts.py` | |

Everything else reads those files, so one edit restyles every slide and graph, and the style guide.

## Add a graph and put it on a slide

1. Put the data in `data/`.
2. Copy `charts/_template.py` to `charts/<topic>.py`, rename the function and `@chart("name")`.
3. Add to `content/deck.toml`:

```toml
[[slide]]
type = "chart"
section = 2
chart = "name"
text = "One or two sentences saying what the chart cannot."
```

4. `python build_guide.py --charts name` previews the graph alone; `python build.py` rebuilds the deck.

Slide types: `title divider chart chart_full chart_sidebar two_charts numbers table text placeholder closing` (and `agenda`), described at the top of `content/deck.toml`; common examples are in `content/examples.toml`.
A graph takes its headline, descriptor and source from its own function, so they are written once.

## Layout of the repo

```
style/        palette.toml  fonts.toml  graphs.toml  layout.toml  palette_library.toml     <- the look
content/      deck.toml (the 26-slide outline)  examples.toml (one of each slide type)      <- the story
charts/       one .py per topic (graphs, tables, facts)                                    <- the analysis
data/         CSV files behind the graphs
src/boc_deck/ the engine: style.py graphs.py slides.py layout_b.py deck.py guide.py (reads the style, hard-codes nothing)
build.py      builds the whole deck       build_guide.py  builds the style guide, or previews graphs
output/       generated PDFs and previews (written by CI; do not edit by hand)
docs/archive/ the three layout options and the palette comparison considered before choosing B and Vintage Hues
ci/slides.yml the GitHub Actions workflow (lives at .github/workflows/slides.yml in the team repo)
```

## On GitHub

The **Build slides** workflow runs on every push or pull request that touches `slides/`, and from the Actions tab
(*Run workflow*). It builds the deck and the style guide, and attaches them to the run as **slides-output**
(download from the run page). On `main` it also commits the refreshed PDFs and previews to `slides/output/`, which GitHub
displays in the browser. Don't commit `output/` by hand; local builds differ slightly from CI in font rendering.

## When a build stops

The build stops with a message instead of producing a bad slide.

- `text overflows its ... box`: shorten the text, or enlarge the zone in `style/layout.toml`.
- `event labels overlap`: shorten the labels or change `align` on one of them.
- `style problems`: a colour is not `#RRGGBB`, a zone runs off the slide, or a size is under the minimum.
- `chart '...' is not defined`: the name in `deck.toml` does not match any `@chart("...")`.
- `'section' must be a number from 1 to 6`: the slide's section is not one of the `[[section]]` entries.

## Notes

- The VAR forecast slides (18 and 19, `charts/var.py`) read `data/var_forecast.csv` and `data/var_policy_paths.csv`,
  which `notebooks/2026-10-06_sbvar_cpi_trim.ipynb` and `notebooks/2026-10-11_sbvar_policy_paths.ipynb` write on every
  run. Rerun those notebooks to update them; do not edit the CSVs by hand.
- The tariff-risk page (22, `charts/tariff_risk.py`) uses the frozen paired p8
  responses in `data/tariff_risk_p8_2026-10-14.csv`, with provenance, units,
  calibration changes and the normalized file hash in its adjacent JSON.
  The source is the executed `notebooks/2026-10-14_BoC_inspired_tariff_risk.ipynb`.
  It shows GDP growth and CPI inflation under escalation/easing, retaining 90%
  posterior intervals. Building the page neither refits nor downloads data.
  The original forecast and Global exposure pages are unchanged.
- The US-export CPI page (23, `charts/export_levels.py`) places the baseline,
  5% lower export level and 10% lower export level on one CPI chart, with
  legend labels `Baseline`, `-5%` and `-10%` and a shaded forecast period.
  These are Canadian nominal merchandise exports to the United States,
  held below baseline for eight quarters from 2026Q4 through 2028Q3, with full
  level recovery in 2028Q4. It reads the frozen CSVs and provenance JSON named
  `data/export_level_cpi*_2026-10-14.*`, written from
  `notebooks/2026-10-14_US_export_levels_CPI.ipynb`. CPI is headline y/y percent.
  Baseline and scenarios share the 46-quarter export-extended p8 posterior,
  distinct from the full-history main forecast. The notebook also retains
  two- and four-quarter level cases. Building the page never fits a model or
  downloads data. The slide shows posterior medians; the notebook retains
  the 90% forecast intervals in its detailed comparison figures.
- The export page uses `chart_sidebar`: a graph beside a scenario text box.
  The box reads its 2026Q4 Baseline, -5% and -10% forecast values from the same
  frozen data as the plotted lines. Its positions and fonts come from
  `style/layout.toml` and `style/fonts.toml`.
- A GDP alternative is registered as `export_level_gdp`. To choose it for
  page 23, replace `chart = "export_level_cpi"` with
  `chart = "export_level_gdp"` in `content/deck.toml` and rebuild. Its frozen
  data are `data/export_level_gdp*_2026-10-14.*`. GDP is real GDP growth at
  annualized quarterly rates, not the GDP level. Each absolute GDP forecast
  adds its saved conditional effect to the matching original baseline draw,
  then pools quantiles. The original baseline and saved paired effects were
  reproduced. All draws remain. The final-quarter growth jump reflects the
  imposed full export-level recovery in 2028Q4. CPI remains the default page.
- Sample charts use project data copied into `data/` (EIA, Statistics Canada, FRED). Deck subtitle, section 4 and closing
  are placeholders; chart wording is draft.
- Fonts: slides and graphs use the installed family named in `fonts.toml` (DejaVu Sans ships with matplotlib).
  For hand-building in PowerPoint use DejaVu Sans, or Verdana if it is not installed.
- No Bank of Canada logo is used.
