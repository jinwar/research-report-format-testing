# Reproduce analysis 115

Use Python 3.12 or 3.13. Run from the repository root in a fresh environment.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export QUARTO_PYTHON="$(which python)"
quarto render reports/115_strain.qmd
python -m unittest discover -s tests -v
```

The first cell calls [run_115.py](scripts/run_115.py), which creates the synthetic data, plots, CSVs, JSON and a standalone [interactive profile](reports/window.html). The remaining cells read these results. Quarto writes [115_strain.md](reports/115_strain.md) with code hidden. Rendering requires no field data, API keys or publishing service.

For just the numerical pipeline and figures, run `python scripts/run_115.py`. Render the report after any changes so that the prose and numbers stay in sync.

## Repeat the review exercise

In [115.json](config/115.json), change `samples` between 1 and 21 and render again. Keep all other settings fixed. Compare the two copies of Figure 2 and the highlighted row. The record and the full distribution of errors should stay unchanged.

## Signal model

Two Gaussian lobes of width 15 m (one standard deviation) are centered at −60 and +60 m. Both have an 80 nanostrain peak amplitude and a Gaussian time envelope centered at 60 s with an 18 s standard deviation. The grid covers −150 to +150 m and 0 to 120 s. Noise is independent across channels and time. The example record uses seed 115. The paired simulations use seed 116. In a tie the first maximum wins. The picker excludes the central channel.

All five windows use the same underlying samples within a trial. The CSV records signed errors. The mean and 90th percentile are calculated from absolute errors using NumPy's default linear quantile interpolation. Small plotting and Markdown formatting differences can occur across systems.
