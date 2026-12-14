# Scientific review protocol

- Use synthetic data only in this public demonstration. Keep input parameters and the random seed in version control.
- Put computational methods in Python modules. Keep the narrative and executable reporting cells in Quarto. Hide code in the GitHub report.
- Separate observations from interpretation. State assumptions and limitations, include units, and identify what would change the conclusion.
- Give every figure a caption, descriptive alt text and links to its generating code and numerical output. Preserve image dimensions, axes, color scales and paths between comparable runs.
- Regenerate the Markdown, figures, interactive example and machine-readable results after changing the analysis. Verify reported values with tests.
- Open a pull request with a link to the rendered report, a short account of what changed and a question for the reviewer. Leave merging to the repository owner.
