"""How wide a string is on a terminal, when some of its characters have no width.

A table only lines up if every cell is measured the way the terminal draws it. Arabic vowel
marks, the tatweel and the zero-width joiner take no space at all, so counting characters
over-pads every cell that carries them and the columns drift. This module measures the width a
reader sees, not the number of code points.
"""

from __future__ import annotations

import unicodedata
from functools import lru_cache

#: Characters that occupy no cell: the Arabic vowel marks and the Quranic annotation marks.
#: The signs in the same block that draw on their own are left out, because a terminal gives
#: them a cell: the end of ayah U+06DD, the rub el hizb U+06DE, the small waw U+06E5, the small
#: yeh U+06E6 and the place of sajdah U+06E9.
_ZERO_WIDTH = set(
    "\u0610\u0611\u0612\u0613\u0614\u0615\u0616\u0617\u0618\u0619\u061a"
    "\u064b\u064c\u064d\u064e\u064f\u0650\u0651\u0652\u0653\u0654\u0655\u0656\u0657"
    "\u0658\u0659\u065a\u065b\u065c\u065d\u065e\u065f\u0670\u06d6\u06d7\u06d8\u06d9"
    "\u06da\u06db\u06dc\u06df\u06e0\u06e1\u06e2\u06e3\u06e4"
    "\u06e7\u06e8\u06ea\u06eb\u06ec\u06ed\u0640\u200b\u200c\u200d\u200e\u200f"
    "\u061c\ufeff"
)

#: The direction controls that embed, override or isolate a run (U+202A to U+202E and
#: U+2066 to U+2069), and the variation selectors (U+FE00 to U+FE0F). None of them draws a
#: glyph. They are listed rather than taken from the whole ``Cf`` category, because ``Cf`` also
#: holds Arabic signs that do draw, such as the number sign U+0600.
_ZERO_WIDTH.update(chr(code) for code in range(0x202A, 0x202F))
_ZERO_WIDTH.update(chr(code) for code in range(0x2066, 0x206A))
_ZERO_WIDTH.update(chr(code) for code in range(0xFE00, 0xFE10))

@lru_cache(maxsize=None)
def char_width(char: str) -> int:
    """The number of cells ``char`` occupies: 0, 1 or 2.

    A combining mark and a direction control take none. A CJK or emoji character takes two,
    which is what a terminal does with it.
    """
    if char in _ZERO_WIDTH:
        return 0
    if unicodedata.combining(char):
        return 0
    if unicodedata.east_asian_width(char) in ("W", "F"):
        return 2
    return 1


#: VARIATION SELECTOR-16 asks for emoji presentation: a narrow symbol such as U+2764 (heart)
#: followed by it is drawn as a two-cell emoji. On its own it takes no cell.
_EMOJI_PRESENTATION = "\ufe0f"


def _sizes(text: str):
    """Yield ``(char, cells)`` for each character of ``text``, as a terminal draws them."""
    previous = 0
    for char in text:
        size = char_width(char)
        if char == _EMOJI_PRESENTATION and previous == 1:
            size = 1  # widens the narrow symbol before it to two cells
        yield char, size
        previous = size if size else previous


def width(text: str) -> int:
    """The number of cells ``text`` occupies when a terminal draws it.

    ``مُحَمَّد`` is four cells, not eight: the marks ride on the letters. A narrow symbol
    followed by VARIATION SELECTOR-16, such as a heart emoji, is two cells.
    """
    if not isinstance(text, str):
        raise TypeError("width() expects a str, got %s" % type(text).__name__)
    return sum(size for _char, size in _sizes(text))


def truncate(text: str, limit: int, ellipsis: str = "\u2026") -> str:
    """Cut ``text`` to ``limit`` cells, ending with an ellipsis when something was cut.

    The cut is made on cells, so a string of Arabic with marks is not cut in the middle of a
    letter's marks. If ``limit`` is too small for the ellipsis, the text is cut with no
    ellipsis rather than overflowing.
    """
    if limit <= 0:
        return ""
    if width(text) <= limit:
        return text
    room = limit - width(ellipsis)
    if room <= 0:
        return _cut(text, limit)
    return _cut(text, room) + ellipsis


def _cut(text: str, limit: int) -> str:
    total = 0
    out = []
    for char, size in _sizes(text):
        if total + size > limit:
            break
        out.append(char)
        total += size
    return "".join(out)


def pad(text: str, limit: int, align: str = "left", fill: str = " ") -> str:
    """Pad ``text`` to ``limit`` cells.

    ``align`` is ``"left"``, ``"right"`` or ``"center"``. For Arabic text the alignment that
    reads best depends on the column: a number is right-aligned, a word is left-aligned, and a
    mixed cell is the caller's decision, so it is a parameter rather than a guess.
    """
    if align not in ("left", "right", "center"):
        raise ValueError("align must be left, right or center, got %r" % align)
    missing = limit - width(text)
    if missing <= 0:
        return text
    if align == "right":
        return fill * missing + text
    if align == "center":
        left = missing // 2
        return fill * left + text + fill * (missing - left)
    return text + fill * missing
