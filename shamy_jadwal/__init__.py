"""shamy-jadwal: tables that line up with Arabic in them, and CSV files Excel can open.

Two problems that only show up once the text is Arabic. A table built by counting characters
drifts, because the vowel marks take no room on screen but one code point each. A CSV written
as plain UTF-8 shows Arabic as noise in Excel on Windows, because Excel reads the system code
page unless the file starts with a byte order mark.

    >>> from shamy_jadwal import width, table
    >>> width("\u0645\u064f\u062d\u064e\u0645\u064e\u0651\u062f")
    4
    >>> print(table([["\u0645\u062d\u0645\u062f", "3"]], headers=["name", "n"]))
    name  n
    ────  ─
    محمد  3
"""

from __future__ import annotations

from ._csv import BOM, LEGACY, detect_encoding, has_bom, read_csv, to_csv_text, write_csv
from ._table import column_widths, table
from ._width import char_width, pad, truncate, width

__version__ = "0.1.2"

__all__ = [
    "table",
    "column_widths",
    "width",
    "pad",
    "truncate",
    "char_width",
    "write_csv",
    "read_csv",
    "to_csv_text",
    "detect_encoding",
    "has_bom",
    "BOM",
    "LEGACY",
]
