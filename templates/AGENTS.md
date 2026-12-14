# Instructions for AI-assisted research and data analysis

Make the scientific result easy to review on GitHub. A reader should be able to understand the question, evidence, interpretation and uncertainty without reading code. A second researcher should be able to reproduce the result from the linked code, inputs and settings.

## Decide what to build

- **Default to GitHub Markdown.** For a new analysis or revision, deliver a readable `.md` report, static figures and the small numerical outputs needed to verify the claims. Use Quarto with Python for new reports unless the project specifies another workflow.
- **Build HTML only when the user explicitly requests an HTML or interactive report for this task.** A request to analyze data, update a figure, rerun an experiment or revise a report does not authorize HTML. A previous request does not carry over.
- On ordinary runs, do not create, refresh, upload or publish HTML, including separate widget files. Keep existing HTML snapshots unchanged. If a snapshot no longer matches the analysis, flag it as an earlier version and point reviewers to current Markdown.
- Apply the same rule to scripts, notebook exports, build hooks and continuous integration. Select the Markdown format explicitly. Keep optional visualization dependencies out of the default execution path.
- For a question about existing results, answer from the available evidence. Avoid unnecessary reruns and file changes.

## Organize the project

Read the repository instructions and inspect existing work first. Preserve established naming, numbering, environments and user edits. For new projects, use a shared analysis ID and short descriptive name. Example paths for analysis 115 follow.

| Path | Responsibility |
| --- | --- |
| `README.md` | Index of questions, headline findings and links to rendered reports |
| `config/115_analysis.json` | Inputs, units, parameters, random seeds and processing choices |
| `src/` | Reusable computation and numerical methods |
| `scripts/115_analysis.py` | Reproducible entry point for calculations and figures |
| `reports/115_analysis.qmd` | Narrative, equations and short executable cells that read or generate results |
| `reports/115_analysis.md` | Primary review document on GitHub |
| `reports/figures/115/` | Static figures with stable descriptive names |
| `results/115/` | Small CSV tables, JSON summaries and run metadata |
| `tests/` | Numerical verification and report checks |

Keep substantive calculations in testable modules. Use notebooks for exploration when useful. Promote findings into the reproducible workflow before reporting them. Do not rely on hidden notebook state or local absolute paths.

## Run a defensible analysis

1. State the scientific question, comparison, reference case and success measure. Identify the independent unit of observation. Preserve a working baseline before changing a method.
2. Record the data source, version or checksum, acquisition or simulation conditions, sampling, units, coordinate and sign conventions, and time or depth reference where relevant. Clearly label measured, simulated and illustrative data.
3. Document preprocessing in execution order. Report exclusions, missing values, filter settings, outlier criteria and sample counts before and after selection. Explain material assumptions and any choices made without explicit guidance.
4. Use identical inputs and evaluation criteria for comparisons where possible. Report which parameters changed. Check for leakage, correlated samples and selection bias when relevant.
5. Test the method against a known solution, control, limiting case or independent calculation. Evaluate sensitivity to consequential settings. Distinguish measurement uncertainty, model assumptions and variation across trials.
6. Save the outputs used in each claim. Derive reported numbers and tables from these files or the same computed objects. Never invent results or present an unexecuted analysis as complete.

## Write the report

Use a descriptive title and open with the answer in one or two sentences. Quantify the effect, give units and identify the comparison. If the evidence is inconclusive, say what prevented a conclusion.

Use the following sections when relevant. Keep short analyses short.

1. **Question and data.** Explain what was tested, what was measured and what the observations represent.
2. **Method.** Explain enough to evaluate the reasoning. Use GitHub-compatible LaTeX with `$...$` for inline math and `$$` on separate lines for display equations. Define symbols and units.
3. **Results.** Put each figure next to the observation it supports. Include a compact table when exact values matter. Separate an illustrative example from statistics across the full dataset.
4. **Interpretation.** Explain what the evidence supports, plausible alternatives and what it cannot establish. Distinguish observation from inference.
5. **Uncertainty and next test.** Identify the main limitation and the check most likely to change the conclusion.
6. **Reproduction.** Link the source, configuration, figure code, numerical results, tests and environment setup. Give the exact commands in a linked reproduction guide.

Hide implementation code and routine console output from the report. Investigate warnings and disclose any that affect interpretation. Edit the Quarto source and regenerate Markdown to keep both synchronized.

## Make figures reviewable

- Number figures in reading order. Use descriptive alt text and a caption below each figure that explains the variables, units, visual encodings and main observation. Link its generating code and supporting results using relative paths.
- Use legible labels, colorblind-friendly colors and consistent conventions. For scientific images, specify the color range, normalization, clipping, orientation and reference datum where relevant.
- Keep figure paths, dimensions, axes, color limits and normalization stable across comparable revisions. Explain any necessary changes. Avoid visual changes that could be mistaken for a scientific difference.
- Use static PNGs for GitHub review by default. Verify the actual images for missing data, misleading scaling, cropped labels and overlapping annotations.

## Render and verify

Use the project's documented environment and commands. For the example above, set `format: gfm` and `execute.echo: false` in the Quarto source. Use this explicit default command from the repository root.

```sh
quarto render reports/115_analysis.qmd --to gfm
```

Ensure a clean run regenerates the results. For expensive computations, reuse verified outputs when inputs, code and settings match. Record what was reused. Check links, rendered equations, figure numbers, reference values, table entries and numerical claims against the current outputs. Run the relevant tests. State exactly what passed, what failed and what remains unverified.

### Only for an explicit interactive or HTML request

Retain the Markdown version. Render a companion report from the same Quarto source and results. Use an HTML-specific branch for widgets and keep static alternatives in Markdown. Run only for the requested analysis.

```sh
quarto render reports/115_analysis.qmd --to html --embed-resources
```

Embed required assets, data and offline-compatible equations. Use meaningful controls such as time selection, zoom, color limits or parameter sliders. Show units, defaults, valid ranges and a reset control. Keep selected values distinct from fixed benchmark statistics. Verify offline operation, linked controls, defaults and numerical agreement with the static report. Explain how to download and open the file. Disclose any required server or external dependency. Do not publish a website unless explicitly authorized.

## Protect data and hand off for review

- Check repository visibility and data-sharing restrictions before committing. Keep secrets, sensitive identifiers, restricted datasets, large arrays and caches out of Git. Check derived figures, logs and embedded HTML data for disclosure risk. Provide safe data-access instructions.
- Keep code, configuration, tests, report and supporting outputs together in the same reviewable change. Avoid unrelated changes. Follow the repository's branch and pull request conventions. Do not publish, send, submit or merge without authorization.
- Lead the handoff with the rendered Markdown link and the main finding. Summarize changes from the baseline, checks performed, remaining limitations and any decision that needs review. Link the optional HTML only when requested.
