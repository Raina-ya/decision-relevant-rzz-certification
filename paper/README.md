# Paper build

`main.tex` is an unlocked development manuscript (two-column `article`,
`abbrvnat` bibliography from `../docs/literature/references.bib`).

Figures are generated from repository data (read-only with respect to
`results/`), then the paper is compiled from the repository root:

```text
python -m paper.figures.generate_figures      # needs matplotlib
cd paper && latexmk -pdf main.tex             # or pdflatex, bibtex, pdflatex x2
```

Compilation and visual inspection are separate acceptance gates. The compiled
PDF and LaTeX intermediates are build products and are not committed.
