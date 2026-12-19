"""A table that lines up, with Arabic in it.

Every cell is measured with :func:`shamy_jadwal.width`, so the vowel marks and the direction
controls do not push a column out of line. Alignment is per column and explicit, because a
number reads best right-aligned and a word left-aligned, and no library can guess that for the
caller.
"""

from __future__ import annotations

from ._width import pad, truncate, width

#: The characters each style draws with, as (top, middle, bottom, vertical, horizontal).
STYLES = {
    "plain": None,
    "box": {
        "top": ("\u250c", "\u252c", "\u2510", "\u2500"),
        "middle": ("\u251c", "\u253c", "\u2524", "\u2500"),
        "bottom": ("\u2514", "\u2534", "\u2518", "\u2500"),
        "vertical": "\u2502",
    },
}


def _one_line(cell) -> str:
    """A cell never carries a line break: it would split the row while drawing it."""
    return (str(cell).replace("\r\n", " ").replace("\n", " ")
            .replace("\r", " ").replace("\t", " "))


def _cells(rows, headers=None):
    """Every row as a list of strings, and the number of columns.

    Materialize first because finding the maximum row length and converting rows both traverse
    the input.
    """
    rows = list(rows)  # Width calculation and rendering both need to traverse the rows.
    width_count = max(max((len(row) for row in rows), default=0), len(headers or []))
    return [[_one_line(cell) for cell in row] + [""] * (width_count - len(row)) for row in rows], width_count


def column_widths(rows, headers=None):
    """The widest cell in each column, headers included."""
    cells, count = _cells(rows, headers)
    widths = [0] * count
    for row in cells:
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], width(cell))
    if headers:
        for index, header in enumerate(headers):
            widths[index] = max(widths[index], width(_one_line(header)))
    return widths


def table(rows, headers=None, aligns=None, style="plain", max_width=None, fill=" ") -> str:
    """Render ``rows`` as a table.

    ``rows`` may be any iterable of row sequences; it is materialized so it can be measured and
    rendered. ``headers`` adds a header row with a rule under it.
    ``aligns`` is one of ``"left"``, ``"right"``, ``"center"`` or a list of them, one per
    column; the default is left. ``max_width`` caps a column and truncates the cells in it with
    an ellipsis, which is what keeps a wide terminal table readable. ``style`` is ``"plain"``
    for two spaces between columns, or ``"box"`` for a drawn border.
    A line break (``\\r\\n``, ``\\n`` or ``\\r``) or a tab inside a cell becomes a space before
    measuring and drawing, so a cell cannot split its row or make a column drift.
    """
    if style not in STYLES:
        raise ValueError("unknown style %r; use %s" % (style, ", ".join(sorted(STYLES))))
    # The CLI already refuses anything below 1, so the library agrees with it
    # instead of silently emptying the table (#11). bool is an int subclass and
    # `True` would cap every column at one cell, so it is refused too.
    if max_width is not None:
        if isinstance(max_width, bool) or not isinstance(max_width, int):
            raise TypeError(f"max_width must be a positive int or None, got {max_width!r}")
        if max_width < 1:
            raise ValueError(f"max_width must be a positive int or None, got {max_width}")
    rows = list(rows)  # Materialize because column sizing and rendering both traverse it.
    cells, count = _cells(rows, headers)
    if not count:
        return ""
    widths = column_widths(rows, headers)
    if max_width:
        widths = [min(column, max_width) for column in widths]
    if aligns is None:
        aligns = ["left"] * count
    elif isinstance(aligns, str):
        aligns = [aligns] * count
    elif len(aligns) != count:
        raise ValueError("aligns has %d entries for %d columns" % (len(aligns), count))

    def render(row, bold=False):
        parts = []
        for index, cell in enumerate(row):
            text = truncate(str(cell), widths[index]) if max_width else str(cell)
            parts.append(pad(text, widths[index], aligns[index], fill))
        return parts

    lines = []
    box = STYLES[style]
    if box:
        lines.append(_rule(box["top"], widths, fill))
    if headers:
        parts = []
        for index in range(count):
            header = _one_line(headers[index] if index < len(headers) else "")
            text = truncate(header, widths[index]) if max_width else header
            parts.append(pad(text, widths[index], aligns[index] if index < len(aligns) else "left", fill))
        lines.append(_row(parts, box, fill))
        if box:
            lines.append(_rule(box["middle"], widths, fill))
        else:
            lines.append("  ".join("\u2500" * column for column in widths))
    for row in cells:
        lines.append(_row(render(row), box, fill))
    if box:
        lines.append(_rule(box["bottom"], widths, fill))
    return "\n".join(lines)


def _row(parts, box, fill):
    if box:
        return box["vertical"] + box["vertical"].join(" %s " % part for part in parts) + box["vertical"]
    return "  ".join(parts)


def _rule(parts, widths, fill):
    left, middle, right, horizontal = parts
    drawn = [horizontal * (column + 2) for column in widths]
    return left + middle.join(drawn) + right
