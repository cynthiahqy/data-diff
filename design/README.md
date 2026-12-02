# Design explorations

Material that supports the "Diff summary hierarchy" proposal (issue #57). Nothing here changes the tool or `design.md`.

* `sql-report.qmd`: the 16 demo pairs from `demo/`, each old table beside its new table, with SQL queries (DuckDB) that rebuild the new table from the old one. Every query is run when the report renders and checked against the new file. Render with `quarto render design/sql-report.qmd`; `sql-report.html` is the rendered, self-contained result. Download it and open it locally, because GitHub shows HTML as source.
* `ui-gallery/`: what `data-diff --ui` shows for each demo pair, with the before and after tables and the text output beside it. `index.html` is self-contained, so download it and open it locally. `shoot.mjs` regenerates the screenshots, which need `target/release/data-diff`, a built `ui/dist`, and Chrome. `tables.R` dumps the tables and `build.py` assembles the page. Regenerate in this order: `node design/ui-gallery/shoot.mjs`, `Rscript design/ui-gallery/tables.R`, `python3 design/ui-gallery/build.py` run from `design/ui-gallery/`. The screenshots land in `design/ui-gallery/shots/`, which is not committed.
