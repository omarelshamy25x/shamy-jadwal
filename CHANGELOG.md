# Changelog

## Unreleased

- `write_csv()` now reconciles the `bom` flag with `encoding`: `encoding="utf-8-sig"` writes
  exactly one BOM (the codec's own, never doubled), and legacy code pages like
  `encoding="cp1256"` write none, so a cp1256 file can be written with the default `bom` and
  read back through `read_csv()`. In #15.
- A header list shorter than the data now gets an empty header cell for every column, so the header row and the box border stay aligned (#8). The CLI takes `--max-width N` to cap each table column (#3).
- A line break or a tab inside a cell becomes a space before a table is measured and drawn, so
  one cell cannot split its row or make the columns drift. In #6.
- A line break or a tab inside a header becomes a space before a table is measured and drawn, so a header cannot split its row. In #12.
- `table()` no longer raises `IndexError` when the header row has more columns than the data.
  Headers now count when sizing columns, short rows are padded as before, and a table of headers
  alone renders. In #5.

## 0.1.1

- `table` and `column_widths` accept any iterable of rows, so a generator or a database
  cursor works instead of failing on the second pass. Fix by @Abdulrehman1978 in #2.

## 0.1.0

- `width`, `char_width`, `pad` and `truncate` measure and fill on the cells a terminal draws,
  so the vowel marks and the direction controls stop breaking alignment.
- `table` and `column_widths` render a table with per-column alignment, a plain or boxed style
  and an optional cap that truncates wide cells.
- `write_csv` writes UTF-8 with a byte order mark and `\r\n` line endings, which is what makes
  Excel read Arabic; `read_csv` reads a BOM, plain UTF-8 or the legacy cp1256 code page.
- `detect_encoding`, `has_bom` and `to_csv_text` for the parts of that job you need on their own.
- A command line for all of it.
