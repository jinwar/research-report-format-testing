# Cross-well strain | Research review

A synthetic experiment for trying out scientific review on GitHub. All signals are simulated. No field measurements or external data are used.

**[Read the report →](reports/115_strain.md)**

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

The [agent instructions](AGENTS.md) describe how to keep code, figures and reported numbers together in each revision.
