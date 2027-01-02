# shamy-jadwal

[![PyPI version](https://img.shields.io/pypi/v/shamy-jadwal.svg)](https://pypi.org/project/shamy-jadwal/)
[![Python versions](https://img.shields.io/pypi/pyversions/shamy-jadwal.svg)](https://pypi.org/project/shamy-jadwal/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![tests](https://github.com/omarelshamy25x/shamy-jadwal/actions/workflows/tests.yml/badge.svg)](https://github.com/omarelshamy25x/shamy-jadwal/actions/workflows/tests.yml)
[![API reference](https://img.shields.io/badge/docs-API%20reference-d7613c)](https://omarelshamy25x.github.io/shamy-jadwal/)
[![family hub](https://img.shields.io/badge/docs-family%20hub-555)](https://omarelshamy25x.github.io/shamy/)

Tables that line up when the text is Arabic, and CSV files Excel opens without turning it into noise.

جداول تصطف فيها الأعمدة العربية، وملفات CSV يفتحها Excel بدون رموز غريبة.

Two problems that only show up once the text is Arabic. A table built by counting characters
drifts, because a vowel mark takes no room on screen but one code point each. A CSV written as
plain UTF-8 shows Arabic as question marks in Excel on Windows, because Excel reads the system
code page unless the file starts with a byte order mark.

```python
>>> from shamy_jadwal import width, table
>>> width("مُحَمَّد")
4
>>> print(table([["محمد", "3"], ["علي", "12"]], headers=["name", "n"], aligns=["left", "right"]))
name   n
────  ──
محمد   3
علي   12
```

Pure Python, no dependencies, no network. Python 3.8 and up.

## Install

```
pip install shamy-jadwal
```

Or clone it and `pip install -e .` if you want to work on it.

The other libraries in this family: shamy-arabic-nlp (normalization and Arabizi), shamy-huruf (spelling folding), shamy-tashkeel (vowel marks), shamy-tashih (typo repair), shamy-tarqim (punctuation), shamy-taqsim (clitics), shamy-arqam (digits and numbers), shamy-hijri (Umm al-Qura dates), shamy-waqt (relative time).

## What it does

- `width(text)` is how many terminal cells a string takes: Arabic vowel marks, the tatweel, the
  zero-width joiner, the direction marks and controls (including the embedding, override and
  isolate controls) and the variation selectors count as zero, and a CJK or emoji character
  counts as two, including a narrow symbol that U+FE0F turns into an emoji. `char_width(char)` is the same question for one character.
- `pad(text, limit, align)` and `truncate(text, limit)` fill or cut to a width in cells, so a
  string with marks is never cut in the middle of a letter's marks.
- `table(rows, headers=None, aligns=None, style="plain", max_width=None)` renders an aligned
  table, `style="box"` for a border, and `column_widths()` gives the widths it used.
- `write_csv(path, rows, headers=None, bom=True, encoding="utf-8")` writes the file Excel
  needs, starting with the UTF-8 byte order mark and ending lines with `\r\n`. `encoding` picks
  the codec: `utf-8-sig` writes exactly one BOM, and `cp1256` is written without one because
  that code page cannot carry a UTF-8 BOM (`bom=False` with `utf-8-sig` is an error).
  `read_csv(path)` reads that, plain UTF-8, or the legacy Arabic code page `cp1256` that older
  exports use. `detect_encoding()` and `has_bom()` answer what a file is.

## Command line

```
$ shamy-jadwal --width "مُحَمَّد"
4

$ shamy-jadwal --table data.csv --headers
name  n
────  ──
محمد  3
علي   12

$ shamy-jadwal --table data.csv --headers --style box
┌──────┬────┐
│ name │ n  │
├──────┼────┤
│ محمد │ 3  │
│ علي  │ 12 │
└──────┴────┘

$ shamy-jadwal --table data.csv --headers --max-width 3
na…  n
───  ──
مح…  3
علي  12

$ shamy-jadwal --table data.csv --headers --align left,right
name   n
────  ──
محمد   3
علي   12

$ shamy-jadwal --check-csv export.csv
encoding: utf-8-sig
bom: yes

$ shamy-jadwal --fix-csv old.csv new.csv
wrote new.csv with a byte order mark
```

`--align` takes `left`, `right` or `center` for every column, or a comma-separated list in column
order, which is what a numeric column usually wants. `--max-width` takes a positive integer: `0`
and negative values are refused rather than quietly rendered. The exit code is `0` when it worked, `1` when the file is missing or the input cannot be
read (`error: ...` on standard error, no traceback), and `2` for a usage mistake such as an unknown
flag or a mode that was left out.

## Examples

Runnable scripts live in [`examples/`](examples/):

- `terminal_table.py` — the same rows as a plain table and as a boxed one, with the numbers
  right-aligned and a column capped.
- `csv_for_excel.py` — write a CSV Excel can open, check its byte order mark, and read it back.

Run any of them with `python examples/terminal_table.py` from the repo root.

## What it does not do

- **It measures, it does not reorder.** Bidirectional text is the terminal's job. `width()` tells
  you how much room a string takes; it does not reverse anything, insert direction marks, or make
  a mixed Arabic/Latin line read correctly in a program that does not support bidi.
- **The width table is a rule, not the Unicode data file.** A character is wide when
  `unicodedata.east_asian_width()` says `W` or `F`, which is right for terminals and wrong for
  the few emoji sequences a terminal renders as one wide glyph. Ambiguous-width characters are
  counted as one cell, which is the common setting and not the only one.
- **It does not justify Arabic text.** No kashida insertion, no stretching, no line breaking by
  Arabic rules.
- **CSV means the `csv` module.** The delimiter, quote character and dialect are the defaults;
  there is no sniffing and no schema. A file that needs something else needs `csv` directly.
- **The byte order mark is a Windows-Excel fix, not a standard.** Some tools dislike a BOM in a
  CSV. `bom=False` writes without it.

## How it compares

`benchmarks/compare.py` measures `width()` against [wcwidth](https://github.com/jquast/wcwidth)'s
`wcswidth()`:

| task | shamy-jadwal | wcwidth | ratio |
| --- | ---: | ---: | ---: |
| measure a string | 396,000/s | 8,585,000/s | 0.05x |

Measured on a shared container on 2026-12-10; rerun the script for your own, and it prints the
version of wcwidth it measured against. wcwidth is a
precomputed table, which is why it wins, and it is the right choice if measuring strings is the
only thing you need. `width()` answers the Arabic cases itself, needs no data file, and comes with
the alignment and the CSV side. In absolute terms the difference is about 2 ms on a 1,000-cell
table, once.

## Contributing

Contributions are welcome, including small ones. You do not need to ask first.

1. Pick an issue labelled [`good first issue`](https://github.com/omarelshamy25x/shamy-jadwal/labels/good%20first%20issue) and comment that you are taking it. One account holds at most three claimed issues at a time; the rest stay open until those are done.
2. Fork the repo, run `python -m pip install -e .[test]`, then `pytest -q`.
3. Make one focused change with a test, and open a pull request that says what it changes and why.

Details are in [CONTRIBUTING.md](CONTRIBUTING.md). Arabic and English are both fine in issues and pull requests. What changed between versions is in [CHANGELOG.md](CHANGELOG.md).

## Tests

```
python -m pip install -e .[test]
pytest -q
```

On Python 3.8 to 3.15 and Windows. The suite covers every line of the package, the command
line included (the CLI tests run it as a subprocess); `pytest --cov` fails under 98%.

## License

MIT.
