library(duckdb); library(jsonlite)
con <- dbConnect(duckdb(shared_home = FALSE))
dirs <- c("demo", "design/cases")
found <- unlist(lapply(dirs, function(d) file.path(d, sub("-old.parquet$", "", list.files(d, pattern = "-old.parquet$")))))
pairs <- basename(found)
side <- function(f) {
  q <- sprintf("read_parquet('%s')", f)
  ty <- dbGetQuery(con, sprintf("DESCRIBE SELECT * FROM %s", q))
  df <- dbGetQuery(con, sprintf("SELECT COLUMNS(*)::VARCHAR FROM %s", q))
  list(cols = ty$column_name, types = ty$column_type,
       rows = unname(lapply(seq_len(nrow(df)), function(i) lapply(df[i, ], function(x) if (is.na(x)) NULL else x))))
}
out <- setNames(lapply(pairs, function(p) list(
  old = side(sprintf("%s-old.parquet", found[basename(found) == p])),
  new = side(sprintf("%s-new.parquet", found[basename(found) == p])))), pairs)
# Gallery entries that rerun another pair with different arguments.
out[["fanout-nokey"]] <- out[["fanout"]]
write(toJSON(out, auto_unbox = TRUE, null = "null"), "design/ui-gallery/tables.json")
cat(length(out), "pairs\n")
