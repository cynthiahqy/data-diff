# Fixtures for the summary-hierarchy cases that the demo/ pairs do not cover.
# Run from the repository root: Rscript design/cases/make_cases.R
library(duckdb)
con <- dbConnect(duckdb(shared_home = FALSE))
dbExecute(con, "CREATE TABLE base AS SELECT i::BIGINT AS id,
  ['bolt','nut','screw','washer','gear','spring','clip','pin','rivet','cam'][i] AS item,
  (i * 3 % 7 + 1)::BIGINT AS qty, (i * 1.25 + 2)::DOUBLE AS price FROM range(1, 11) t(i)")
copy <- function(sql, file) dbExecute(con, sprintf("COPY (%s) TO 'design/cases/%s' (FORMAT parquet)", sql, file))
for (side in c("old")) for (n in c("append", "filter", "derived")) copy("SELECT * FROM base ORDER BY id", sprintf("%s-old.parquet", n))
# Append: two new rows at the end.
copy("SELECT * FROM base UNION ALL SELECT 11, 'stud', 4, 16.0 UNION ALL SELECT 12, 'bush', 2, 17.25 ORDER BY id", "append-new.parquet")
# Filter: keep only rows with qty >= 4.
copy("SELECT * FROM base WHERE qty >= 4 ORDER BY id", "filter-new.parquet")
# Derived column: total = qty * price.
copy("SELECT *, qty * price AS total FROM base ORDER BY id", "derived-new.parquet")
cat("ok\n")
