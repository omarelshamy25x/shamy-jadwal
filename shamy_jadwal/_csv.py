"""CSV files that Excel opens without turning Arabic into noise.

Excel on Windows reads a CSV in the system code page unless the file starts with a UTF-8 byte
order mark. Without it, Arabic arrives as question marks or mojibake, and the person opening the
file concludes the data is broken. With it, everything works, and the file is still plain UTF-8
for every other program.

This module writes that file, and reads whatever you have: a BOM, plain UTF-8, or the legacy
Arabic code page cp1256 that older exports use.
"""

from __future__ import annotations

import csv
import io

#: The UTF-8 byte order mark, which is what tells Excel the file is UTF-8.
BOM = "\ufeff"

#: The legacy Windows Arabic code page, still found in exports from older systems.
LEGACY = "cp1256"

#: Encodings that write a byte order mark of their own at the start of the stream, so a
#: manually written BOM would double it.
_SELF_BOM_ENCODINGS = frozenset({"utf-8-sig", "utf-16", "utf-32"})


def _write_bom(handle, bom: bool, encoding: str) -> None:
    """Write the UTF-8 BOM unless the encoding already writes one, or cannot carry one.

    ``bom`` is the caller's wish; the encoding decides what the bytes can physically
    carry. ``utf-8-sig``, ``utf-16`` and ``utf-32`` write their own BOM, so a manual one
    would double it, and the legacy single-byte code pages (cp1256) cannot encode
    ``U+FEFF`` at all, so a manual one would raise instead of writing.
    """
    if not bom:
        return
    if encoding.lower().replace("_", "-") in _SELF_BOM_ENCODINGS:
        return
    try:
        BOM.encode(encoding)
    except UnicodeEncodeError:
        return
    handle.write(BOM)


def write_csv(path, rows, headers=None, bom: bool = True, encoding: str = "utf-8", newline: str = "\r\n") -> str:
    """Write ``rows`` to ``path`` as a CSV Excel will open correctly.

    With ``bom`` (the default) the file starts with the UTF-8 byte order mark, which is the one
    thing that makes Excel read Arabic instead of the system code page. ``newline`` defaults to
    ``\r\n`` because that is what the spreadsheet programs expect. ``encoding`` is passed
    straight to ``open()``: with ``encoding="utf-8-sig"`` the codec writes the single BOM itself
    (no second one is added), and with a legacy code page like ``encoding="cp1256"`` no BOM is
    written at all, because the code page has no such character. Returns the path.
    """
    with open(path, "w", encoding=encoding, newline="") as handle:
        _write_bom(handle, bom, encoding)
        writer = csv.writer(handle, lineterminator=newline)
        if headers:
            writer.writerow(headers)
        for row in rows:
            writer.writerow(row)
    return path


def to_csv_text(rows, headers=None, bom: bool = False, newline: str = "\r\n") -> str:
    """The same file as a string, for an HTTP response or a test."""
    buffer = io.StringIO()
    if bom:
        buffer.write(BOM)
    writer = csv.writer(buffer, lineterminator=newline)
    if headers:
        writer.writerow(headers)
    for row in rows:
        writer.writerow(row)
    return buffer.getvalue()


def detect_encoding(data: bytes) -> str:
    """Name the encoding of a CSV's bytes: ``"utf-8-sig"``, ``"utf-8"`` or ``"cp1256"``.

    A byte order mark settles it. Without one, UTF-8 is tried first, because a valid UTF-8
    sequence of Arabic bytes is not valid cp1256 and the other way round is not true often
    enough to matter.
    """
    if data.startswith(b"\xef\xbb\xbf"):
        return "utf-8-sig"
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return LEGACY
    return "utf-8"


def read_csv(path):
    """Read a CSV written by anyone: BOM, UTF-8 or cp1256. Returns a list of rows."""
    with open(path, "rb") as handle:
        raw = handle.read()
    encoding = detect_encoding(raw)
    text = raw.decode(encoding, errors="replace")
    if text.startswith(BOM):
        text = text[1:]
    return [row for row in csv.reader(io.StringIO(text, newline=""))]


def has_bom(path) -> bool:
    """True when the file starts with the UTF-8 byte order mark."""
    with open(path, "rb") as handle:
        return handle.read(3) == b"\xef\xbb\xbf"
