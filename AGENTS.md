# Scientific review protocol

Read and follow the [reusable research instructions](templates/AGENTS.md). This repository adds the following project-specific rules.

- Use synthetic data only in this public demonstration. Preserve the input seed and record.
- The default report is `reports/115_strain.md`. Run `quarto render reports/115_strain.qmd --to gfm` and `python -m unittest discover -s tests -v`. Neither command should write an HTML file.
- Only an explicit user request for interactive or HTML output permits the optional render in [REPRODUCE.md](REPRODUCE.md). Preserve existing HTML snapshots during ordinary analysis and review.
- Keep fixed 60 s Monte Carlo statistics separate from the selected time slice. Preserve PNG paths and scales for visual comparison.
- For authorized GitHub changes, use a draft pull request with the report link, the comparison and a scientific review question. Leave merging to the repository owner.
