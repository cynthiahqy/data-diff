library(duckdb); library(jsonlite)
con <- dbConnect(duckdb(shared_home = FALSE))
pairs <- sub("-old.parquet$", "", list.files("demo", pattern = "-old.parquet$"))
side <- function(f) {
  q <- sprintf("read_parquet('%s')", f)
  ty <- dbGetQuery(con, sprintf("DESCRIBE SELECT * FROM %s", q))
  df <- dbGetQuery(con, sprintf("SELECT COLUMNS(*)::VARCHAR FROM %s", q))
  list(cols = ty$column_name, types = ty$column_type,
       rows = unname(lapply(seq_len(nrow(df)), function(i) lapply(df[i, ], function(x) if (is.na(x)) NULL else x))))
}
out <- setNames(lapply(pairs, function(p) list(
  old = side(sprintf("demo/%s-old.parquet", p)),
  new = side(sprintf("demo/%s-new.parquet", p)))), pairs)
write(toJSON(out, auto_unbox = TRUE, null = "null"), "design/ui-gallery/tables.json")
cat(length(out), "pairs\n")
