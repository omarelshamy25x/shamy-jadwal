# Changelog

## Unreleased

- `width()` counts the Quranic signs that draw on their own as one cell instead of zero: the end
  of ayah, the rub el hizb, the small waw, the small yeh and the place of sajdah. A cell that
  held one was over-padded and its row drifted by a cell.
- `table()` validates `max_width` instead of silently emptying the table: `None` or a positive
  `int` is accepted, `0` and negative values raise `ValueError`, and `bool` or any other
  non-`int` raises `TypeError`, with the argument named in the message. The command line already
  refused anything below 1, so the two surfaces now agree. **Behaviour change:** `max_width=0`
  used to mean "no cap" and now raises, because the library and the CLI should not disagree
  about what is valid (#11).

### Added

- Two runnable examples in `examples/`: a terminal table with the numbers right-aligned, and a
  CSV written so Excel opens the Arabic correctly, read back with its encoding detected. They run
  from a clone without installing anything, and the sdist now carries them.

### Packaging

- The sdist now carries the tests, the benchmark, the changelog, CONTRIBUTING and CITATION.cff,
  so a reader who builds from source can run the suite and read what changed. The build backend
  is `uv_build`, the same one the other libraries in the family use, which is what makes the
  include list possible. This needs the next release to reach PyPI.
- Tested on Python 3.14 and 3.15. Both are in the CI matrix and in the classifiers, so the
  PyPI sidebar and the badge list stop claiming 3.13 is the newest version this runs on.
  The suite passes on both unchanged.

## 0.2.0 - 2026-12-25

### Added

- The command line takes `--align`, which exposes the alignment `table()` already had: one value
  for every column, or a comma-separated list in column order. A numeric column rendered from a
  CSV is the case it exists for.

## 0.1.3 - 2026-12-11

- Building from the sdist no longer asks for setuptools 77, which does not run on Python 3.8.
  The build requirement is setuptools 61 again and the license is the classic field plus the MIT
  classifier, so a Python 3.8 machine can build this release from source; 0.1.2 could not.
- The API reference is published at https://omarelshamy25x.github.io/shamy-jadwal/ and rebuilt on
  every push and every release.
- The examples in the README run as doctests in CI, on every supported Python.
- The suite covers every line of the package, the command line included, and the build fails
  under 98%.

## 0.1.2 - 2026-12-10

- `char_width()` is memoised, so measuring a table no longer asks `unicodedata` about the same
  letter once per cell: `width()` is about 4x faster (104,000 to 396,000 short strings a second
  on the benchmark machine).
- The package ships `py.typed`, so a type checker reads the annotations instead of ignoring them,
  and CI runs `mypy` on the package (one missing annotation and one unused table removed).
- `__version__` now matches the released version; it had stayed at 0.1.0 while 0.1.1 shipped.
- The README said "36 tests" long after the suite had grown; it now says 75.
- `benchmarks/compare.py` measures `width()` against wcwidth, and the README section
  "How it compares" reports what it printed.
- The PyPI page now carries the full trove classifiers (development status, Python 3.8 to 3.13,
  `Typing :: Typed`, Arabic, text processing, console), a PEP 639 `MIT` license expression, and
  Documentation, Changelog and Issues links.

- `width()` counts the embedding, override and isolate controls (U+202A to U+202E,
  U+2066 to U+2069) and the variation selectors (U+FE00 to U+FE0F) as zero, so a cell wrapped
  in direction controls measures what it draws. A narrow symbol followed by U+FE0F (emoji
  presentation, such as a heart) still measures two cells, as terminals draw it; an emoji that is
  already wide no longer gains a third cell from the selector.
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
