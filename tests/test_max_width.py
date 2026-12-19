"""max_width must agree with the CLI: None or a positive int, nothing else (#11).

`0` used to mean "no cap" and a negative value silently emptied every cell.
The command line already refuses anything below 1, so the library follows it
and says so with a message that names the argument.
"""

import pytest

from shamy_jadwal import table, width

ROWS = [["محمد", "3"], ["علي", "12"]]
HEADERS = ["name", "n"]


def test_none_and_a_positive_cap_are_unchanged():
    assert table(ROWS, headers=HEADERS) == table(ROWS, headers=HEADERS, max_width=None)
    # One column here is wider than the cap, so the cap must bite.
    capped = table([["الإسكندرية"]], max_width=6)
    assert all(width(line) <= 6 for line in capped.splitlines())


@pytest.mark.parametrize("value", [0, -3])
def test_a_non_positive_max_width_is_rejected(value):
    with pytest.raises(ValueError) as excinfo:
        table(ROWS, headers=HEADERS, max_width=value)
    assert "max_width" in str(excinfo.value)


@pytest.mark.parametrize("value", [True, False, "6", 6.0])
def test_a_non_integer_max_width_is_a_type_error(value):
    with pytest.raises(TypeError) as excinfo:
        table(ROWS, headers=HEADERS, max_width=value)
    assert "max_width" in str(excinfo.value)


def test_a_negative_max_width_never_renders_a_blank_table():
    with pytest.raises(ValueError):
        table([["a", "b"]], max_width=-3)


def test_boxed_style_is_guarded_too():
    with pytest.raises(ValueError):
        table(ROWS, headers=HEADERS, style="box", max_width=-1)
