# Cross-well strain | Research review

A synthetic experiment for trying out scientific review on GitHub. All signals are simulated. No field measurements or external data are used.

**[Read the current Markdown report](reports/115_strain.md)** · [Reusable AGENTS.md for future projects](templates/AGENTS.md)

Markdown is the default. Scripts and routine checks leave existing HTML files untouched. The [interactive report](reports/115_strain.html) is a previously requested snapshot. See [reproduction instructions](REPRODUCE.md) for an explicit HTML build.

For the interactive version, use **Download raw file** in the HTML file toolbar, then open the downloaded file in your browser. It includes the full text, equations, three linked plots and the synthetic data. No server or installation is needed. Source links open on GitHub.

Choose a time in the waterfall, then change the averaging window in Figure 2. At 60 s, compare 5 and 11 samples. Which gives the better spacing estimate for this record? Figure 3 shows the corresponding error across 500 trials.

The report contains the figures, equations, interpretation and uncertainty. To check a result, follow the links below each figure.

| Review task | Open |
| --- | --- |
| Inspect the narrative and executable cells | [Quarto source](reports/115_strain.qmd) |
| Check channel spacing, noise and picking window | [Parameters](config/115.json) |
| Trace a peak pick | [Signal model](src/strain.py) · [Analysis and figures](scripts/run_115.py) |
| Examine the numbers | [Picks](results/picks.csv) · [Sensitivity](results/sensitivity.csv) · [Summary](results/summary.json) |
| Check the calculations | [Tests](tests/test_strain.py) · [Reproduction instructions](REPRODUCE.md) |
| Try changing the averaging window | [Download the interactive figure](reports/window.html?raw=true) and open the file locally |

## How to review a revision

1. Open the pull request and follow its report link to read the proposed interpretation.
2. Under **Files changed**, open `reports/figures/profile.png`. Try **Swipe** to compare the two picks on identical axes.
3. Leave a comment on the relevant line of the report or its Quarto source. The next revision can address that question in the same pull request.

## Reuse this workflow

Copy [templates/AGENTS.md](templates/AGENTS.md) into the root of a new project as `AGENTS.md`, or combine it with existing instructions. An AI assistant can also read the file as an attachment. The [local instructions](AGENTS.md) add rules specific to this synthetic example.
