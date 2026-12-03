"""Assemble index.html: candidate visualisations for the seven cases in the
summary-hierarchy proposal. Run from this folder after the gallery's
shoot.mjs and tables.R have produced ../ui-gallery/{manifest,tables}.json and
shots/."""
import base64, json, os
G = "../ui-gallery/"
man = json.load(open(G + "manifest.json"))
tab = json.load(open(G + "tables.json"))

# case -> (pair, what it probes, comparison key)
CASES = [
 ("Pure reorder", "order", "Whether \"nothing else changed\" can be the headline", "id"),
 ("Append", "append", "Early reporting of easy changes", "id"),
 ("Filter", "filter", "Prominence of loss, in count and proportion", "id"),
 ("Derived column", "derived", "Review effort for new material", "id"),
 ("Join fanout", "fanout", "Change of meaning against apparent row additions", "id"),
 ("Type cast", "types", "Separating cosmetic from lossy schema changes", "id"),
 ("Scattered fixes", "scatter", "When to stop composing cells into row or column edits", "id"),
]
U, E, A, D, M = "unchanged", "edited", "added", "dropped", "moved"
# Candidate A (ranked text) and B (bars). "small" is what the tool measures on
# the demo pair. "large" is an illustrative scenario and is NOT tool output.
SPEC = {
 "order": {
  "small": {"total": "3 rows, 3 columns",
   "levels": [("Caveats", "none: key `id` declared"),
              ("Settled facts", "no rows or columns dropped · no values changed · columns reordered (price now first) · rows reordered (1 of 3 moved)")],
   "bars": [("Rows", [(U, 2, "in place"), (M, 1, "moved")]), ("Columns", [(U, 2, "in place"), (M, 1, "moved")])]},
  "large": {"total": "10,000,000 rows, 12 columns",
   "levels": [("Caveats", "none: key `id` declared"),
              ("Settled facts", "no rows or columns dropped · no values changed · rows reordered (9,412,880 of 10,000,000 moved)")],
   "bars": [("Rows", [(U, 587120, "in place"), (M, 9412880, "moved")])]}},
 "append": {
  "small": {"total": "10 rows → 12 rows",
   "levels": [("Caveats", "none: key `id` declared"),
              ("Settled facts", "no rows or columns dropped · no values changed · 2 rows added at the end (+20%)"),
              ("New material to inspect", "2 added rows: ids 11 and 12")],
   "bars": [("Rows", [(U, 10, "unchanged"), (A, 2, "added")])]},
  "large": {"total": "10,000,000 rows → 10,000,200 rows",
   "levels": [("Caveats", "none: key `id` declared"),
              ("Settled facts", "no rows or columns dropped · no values changed · 200 rows added (+0.002%)"),
              ("New material to inspect", "profile of the 200 added rows, 200 sampled below")],
   "bars": [("Rows", [(U, 10000000, "unchanged"), (A, 200, "added")])]}},
 "filter": {
  "small": {"total": "10 rows → 6 rows",
   "levels": [("Caveats", "none: key `id` declared"),
              ("Loss", "4 of 10 rows dropped (40%): ids 3, 5, 7, 10"),
              ("Settled facts", "no columns dropped · no values changed in the 6 kept rows")],
   "bars": [("Rows", [(U, 6, "kept"), (D, 4, "dropped")])]},
  "large": {"total": "10,000,000 rows → 9,999,997 rows",
   "levels": [("Caveats", "none: key `id` declared"),
              ("Loss", "3 of 10,000,000 rows dropped (0.00003%): ids listed below"),
              ("Settled facts", "no columns dropped · no values changed in 9,999,997 kept rows")],
   "bars": [("Rows", [(U, 9999997, "kept"), (D, 3, "dropped")])]}},
 "derived": {
  "small": {"total": "10 rows, 4 → 5 columns",
   "levels": [("Caveats", "none: key `id` declared"),
              ("Settled facts", "no rows dropped or added · no existing values changed"),
              ("New material to inspect", "column `total` (Float64): 10 of 10 values filled, range 10.75 to 92.75")],
   "bars": [("Columns", [(U, 4, "unchanged"), (A, 1, "added")])]},
  "large": {"total": "10,000,000 rows, 4 → 5 columns",
   "levels": [("Caveats", "none: key `id` declared"),
              ("Settled facts", "no rows dropped or added · no existing values changed"),
              ("New material to inspect", "column `total` (Float64): 10,000,000 values filled, a profile and 5 sampled values below")],
   "bars": [("Columns", [(U, 4, "unchanged"), (A, 1, "added")])]}},
 "fanout": {
  "small": {"total": "10 rows → 11 rows",
   "levels": [("Caveats", "none: key `id` declared"),
              ("Changes of meaning", "key 4 now matches 2 rows (4 → [4, 5]): looks like a join fanout, so +1 row is not new data"),
              ("Settled facts", "no rows or columns dropped · other 9 rows unchanged")],
   "bars": [("Rows", [(U, 9, "one-to-one"), (M, 1, "fans out to 2")])]},
  "large": {"total": "10,000,000 rows → 10,040,000 rows",
   "levels": [("Caveats", "none: key `id` declared"),
              ("Changes of meaning", "40,000 keys (0.4%) now match 2 rows each: looks like a join fanout, so +40,000 rows are duplicates, not new data"),
              ("Settled facts", "no rows or columns dropped · 9,960,000 keys unchanged")],
   "bars": [("Keys", [(U, 9960000, "one-to-one"), (M, 40000, "fan out to 2")])]}},
 "types": {
  "small": {"total": "3 rows, 2 columns",
   "levels": [("Caveats", "none: key `id` declared"),
              ("Settled facts", "no rows or columns dropped · no values changed · 2 columns retyped, every value kept exactly (Int32 → Int64, Int32 → Float64)")],
   "bars": [("Columns", [(E, 2, "retyped, values kept")])]},
  "large": {"total": "10,000,000 rows, 2 columns",
   "levels": [("Caveats", "none: key `id` declared"),
              ("Settled facts", "no rows or columns dropped · no values changed · 2 columns widened, all 10,000,000 values kept exactly"),
              ("Loss", "none: a lossy cast such as Float64 → Int32 would be reported here, with the count of values that changed")],
   "bars": [("Columns", [(E, 2, "retyped, values kept")])]}},
 "scatter": {
  "small": {"total": "3 rows, 4 columns",
   "levels": [("Caveats", "none: key `id` declared"),
              ("Patterned edits", "row 1: columns a and b edited · column c edited in rows 2 and 3 (4 cells, one row pattern and one column pattern)"),
              ("Settled facts", "no rows or columns dropped, added, or reordered")],
   "bars": [("Rows", [(E, 3, "with edits")]), ("Cells", [(U, 5, "unchanged"), (E, 4, "edited")])]},
  "large": {"total": "10,000,000 rows, 20 columns",
   "levels": [("Caveats", "none: key `id` declared"),
              ("Sporadic cells", "12 edited cells of 200,000,000 (0.000006%), no row or column pattern: counted and sampled, complete cell diff available"),
              ("Settled facts", "no rows or columns dropped, added, or reordered")],
   "bars": [("Cells", [(U, 199999988, "unchanged"), (E, 12, "edited")])]}},
}

cases = []
for title, pair, probes, key in CASES:
    m = man[pair]
    shots = []
    for s in m["shots"]:
        f = G + "shots/" + s["file"]
        shots.append({"label": s["label"], "img": "data:image/png;base64," + base64.b64encode(open(f, "rb").read()).decode()})
    cases.append({"title": title, "pair": pair, "probes": probes, "key": key, "cmd": m["cmd"],
                  "text": m["text"], "tables": tab[pair], "shots": shots, "spec": SPEC[pair]})

html = open("template.html").read().replace("__DATA__", json.dumps(cases).replace("</", "<\\/"))
open("index.html", "w").write(html)
print(len(html) // 1024, "KB")
