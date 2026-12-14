# Reproduce analysis 115

Use Python 3.12 or 3.13. Run from the repository root in a fresh environment.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export QUARTO_PYTHON="$(which python)"
quarto render reports/115_strain.qmd --to gfm
python -m unittest discover -s tests -v
```

The first cell calls [run_115.py](scripts/run_115.py), which creates the synthetic data, static plots, CSVs and JSON. The remaining cells read these results. Quarto writes [115_strain.md](reports/115_strain.md) with code hidden. Rendering requires no field data, API keys or publishing service.

For just the numerical pipeline and figures, run `python scripts/run_115.py`. Render the report after any changes so that the prose and numbers stay in sync.

## Optional HTML build

Only when the user requests HTML or an interactive report, run this separate command after the Markdown build.

```sh
quarto render reports/115_strain.qmd --to html
```

This also refreshes the standalone [interactive profile](reports/window.html). Routine analysis, Markdown builds and push checks leave both HTML snapshots untouched. Do not use an all-formats build for routine review.

Open [115_strain.html](reports/115_strain.html) locally. The Quarto cells select PNG figures for GitHub Markdown and embed the data, [linked charts](reports/assets/linked.js), styles and MathML equations in HTML. No external data are fetched. The source links point to the demonstration branch on GitHub.

The time control covers 10–110 s so every window fits. Selecting a time recomputes the profile and both picks from the raw synthetic record. The summary, table and Monte Carlo statistics remain anchored at 60 s. The window controls and table selection are linked. Changing the color scale affects only the display.

On Linux with Google Chrome installed, run `python tests/browser.py reports/115_strain.html` to check the controls offline. Run this browser check after an explicitly requested HTML render. The normal workflow verifies Markdown and numerical outputs only.

## Repeat the review exercise

In [115.json](config/115.json), change `samples` between 1 and 21 and render again. Keep all other settings fixed. Compare the two copies of Figure 2 and the highlighted row. The record and the full distribution of errors should stay unchanged.

## Signal model

Two Gaussian lobes of width 15 m (one standard deviation) are centered at −60 and +60 m. Both have an 80 nanostrain peak amplitude and a Gaussian time envelope centered at 60 s with an 18 s standard deviation. The grid covers −150 to +150 m and 0 to 120 s. Noise is independent across channels and time. The example record uses seed 115. The paired simulations use seed 116. In a tie the first maximum wins. The picker excludes the central channel.

All five windows use the same underlying samples within a trial. The CSV records signed errors. The mean and 90th percentile are calculated from absolute errors using NumPy's default linear quantile interpolation. Small plotting and Markdown formatting differences can occur across systems.
