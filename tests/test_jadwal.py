"""Tests for the display width, the table rendering and the CSV handling."""

import os
import subprocess
import sys

import pytest

import shamy_jadwal
from shamy_jadwal import (
    BOM,
    char_width,
    column_widths,
    detect_encoding,
    has_bom,
    pad,
    read_csv,
    table,
    to_csv_text,
    truncate,
    width,
    write_csv,
)

ENV = dict(os.environ, PYTHONIOENCODING="utf-8")
VOCALISED = "\u0645\u064f\u062d\u064e\u0645\u064e\u0651\u062f"  # مُحَمَّد
BARE = "\u0645\u062d\u0645\u062f"  # محمد


def _run(*args, **kwargs):
    """Run the CLI as UTF-8 in both directions, whatever the platform default is."""
    kwargs.pop("text", None)
    return subprocess.run(*args, env=ENV, encoding="utf-8", errors="replace", **kwargs)


# --- width -----------------------------------------------------------------


def test_arabic_letters_take_one_cell_each():
    assert width(BARE) == 4


def test_the_vowel_marks_take_no_cell():
    assert width(VOCALISED) == 4


def test_a_direction_control_takes_no_cell():
    assert width("\u200f") == 0
    assert char_width("\u200f") == 0


@pytest.mark.parametrize(
    "control",
    ["\u202a", "\u202b", "\u202c", "\u202d", "\u202e", "\u2066", "\u2067", "\u2068", "\u2069"],
)
def test_the_embedding_override_and_isolate_controls_take_no_cell(control):
    assert char_width(control) == 0


def test_a_cell_that_forces_a_direction_measures_what_it_draws():
    assert width("\u202b\u0645\u0631\u062d\u0628\u0627\u202c") == 5
    assert width("\u2067\u0639\u0644\u064a\u2069") == 3


def test_a_variation_selector_takes_no_cell():
    assert char_width("\ufe0e") == 0
    assert char_width("\ufe0f") == 0
    assert width("\U0001f600\ufe0f") == 2


def test_quranic_signs_that_draw_take_one_cell():
    # end of ayah, rub el hizb, small waw, small yeh, place of sajdah
    for sign in ("\u06dd", "\u06de", "\u06e5", "\u06e6", "\u06e9"):
        assert char_width(sign) == 1, "U+%04X" % ord(sign)
    # the annotation marks around them still ride on a letter
    for mark in ("\u06d6", "\u06dc", "\u06df", "\u06e4", "\u06e7", "\u06e8", "\u06ea"):
        assert char_width(mark) == 0, "U+%04X" % ord(mark)


def test_a_quranic_sign_does_not_push_a_column():
    lines = table([["\u06de", "x"], ["ab", "y"]]).split("\n")
    assert lines == ["\u06de   x", "ab  y"]


def test_emoji_presentation_keeps_a_narrow_symbol_at_two_cells():
    # a heart, a sun and a check mark are narrow to unicodedata but drawn as emoji with U+FE0F
    for symbol in ("\u2764", "\u2600", "\u2714"):
        assert width(symbol + "\ufe0f") == 2
        assert width(symbol) == 1
    assert width("\u2764\ufe0e") == 1
    assert width("\ufe0f") == 0


def test_a_drawn_arabic_sign_still_takes_a_cell():
    assert char_width("\u0600") == 1


def test_column_widths_ignore_the_direction_controls():
    wrapped = column_widths(
        [["\u202b\u0645\u062d\u0645\u062f\u202c", "3"], ["\u0639\u0644\u064a", "12"]],
        headers=["name", "n"],
    )
    bare = column_widths(
        [["\u0645\u062d\u0645\u062f", "3"], ["\u0639\u0644\u064a", "12"]], headers=["name", "n"]
    )
    assert wrapped == bare == [4, 2]


def test_a_cjk_character_takes_two_cells():
    assert char_width("\u4e2d") == 2


def test_latin_text_is_measured_normally():
    assert width("hello") == 5


def test_width_rejects_a_non_string():
    with pytest.raises(TypeError):
        width(5)


def test_padding_fills_to_the_requested_width():
    assert width(pad(BARE, 10)) == 10
    assert pad(BARE, 10).startswith(BARE)


def test_padding_can_go_to_the_right_or_the_centre():
    assert pad(BARE, 6, "right") == "  " + BARE
    assert pad(BARE, 6, "center") == " " + BARE + " "


def test_padding_an_unknown_alignment_is_an_error():
    with pytest.raises(ValueError):
        pad(BARE, 6, "middle")


def test_padding_a_longer_string_changes_nothing():
    assert pad("hello", 2) == "hello"


def test_truncating_cuts_on_cells_and_marks_the_cut():
    cut = truncate("\u0645\u062d\u0645\u062f \u0639\u0644\u064a \u062d\u0633\u0646", 8)
    assert width(cut) <= 8
    assert cut.endswith("\u2026")


def test_truncating_a_string_that_fits_changes_nothing():
    assert truncate(BARE, 8) == BARE


def test_truncating_to_zero_or_less_gives_nothing():
    assert truncate(BARE, 0) == ""
    assert truncate(BARE, -3) == ""


# --- the table -------------------------------------------------------------


ROWS = [["محمد", "٣", "القاهرة"], ["أحمد", "١٢", "الإسكندرية"]]


def test_every_line_of_a_plain_table_is_the_same_width():
    rendered = table(ROWS, headers=["الاسم", "العدد", "المدينة"])
    lengths = {width(line) for line in rendered.splitlines()}
    assert len(lengths) == 1, rendered


def test_a_cell_with_a_newline_stays_on_one_line():
    # header + rule + two data rows; the issue's suggested "three" omits the rule.
    rendered = table([["a\nb", "1"], ["c", "2"]], headers=["h1", "h2"])
    lines = rendered.splitlines()
    assert len(lines) == 4, rendered
    assert len({width(line) for line in lines}) == 1, rendered


def test_a_cell_with_a_carriage_return_is_handled_the_same_way():
    rendered = table([["a\r\nb", "1"], ["c", "2"]], headers=["h1", "h2"])
    lines = rendered.splitlines()
    assert len(lines) == 4, rendered
    assert len({width(line) for line in lines}) == 1, rendered


def test_a_cell_with_a_tab_stays_on_one_line():
    rendered = table([["a\tb", "1"], ["c", "2"]], headers=["h1", "h2"])
    lines = rendered.splitlines()
    assert len(lines) == 4, rendered
    assert len({width(line) for line in lines}) == 1, rendered
    assert "\t" not in rendered, rendered


def test_a_header_with_a_line_break_stays_on_one_line():
    # #12: a header must be flattened exactly like a cell, or the header row
    # splits and the rule under it no longer lines up.
    rendered = table([["a", "2"]], headers=["x\r\ny", "n"])
    assert rendered == "x y  n\n───  ─\na    2"


def test_a_header_with_a_tab_stays_on_one_line():
    rendered = table([["a", "2"]], headers=["x\ty", "n"])
    assert rendered == "x y  n\n───  ─\na    2"


def test_column_widths_measure_a_flattened_header():
    # The caller who sizes the table before drawing it must see the same
    # widths the renderer uses.
    assert column_widths([["a", "2"]], headers=["x\r\ny", "n"]) == [3, 1]
    assert column_widths([["a", "2"]], headers=["x\ty", "n"]) == [3, 1]


def test_a_boxed_table_has_a_border():
    rendered = table(ROWS, style="box")
    assert rendered.splitlines()[0].startswith("\u250c")
    assert rendered.splitlines()[-1].startswith("\u2514")


def test_a_number_can_be_right_aligned_and_a_word_left():
    rendered = table(ROWS, aligns=["left", "right", "left"])
    second_line = rendered.splitlines()[1]
    assert second_line.index("١٢") > second_line.index("أحمد")


def test_the_columns_are_as_wide_as_their_widest_cell():
    assert column_widths(ROWS) == [4, 2, 10]


def test_max_width_caps_a_column():
    rendered = table([["\u0627\u0644\u0625\u0633\u0643\u0646\u062f\u0631\u064a\u0629"]], max_width=6)
    assert width(rendered) <= 6


def test_a_table_with_no_rows_is_empty():
    assert table([]) == ""


def test_table_accepts_one_shot_row_iterators():
    rows = (tuple(row) for row in ROWS)
    assert table(rows, headers=["الاسم", "العدد", "المدينة"]) == table(
        ROWS, headers=["الاسم", "العدد", "المدينة"]
    )


def test_column_widths_accepts_one_shot_row_iterators():
    assert column_widths(tuple(row) for row in ROWS) == column_widths(ROWS)


def test_an_unknown_style_is_an_error():
    with pytest.raises(ValueError):
        table(ROWS, style="fancy")


def test_the_wrong_number_of_alignments_is_an_error():
    with pytest.raises(ValueError):
        table(ROWS, aligns=["left", "right"])


def test_short_rows_are_padded_to_the_widest_row():
    rendered = table([["a", "b"], ["c"]])
    assert len(rendered.splitlines()) == 2


def test_a_header_wider_than_the_rows_renders_every_column():
    rendered = table([["a"]], headers=["x", "y"])
    assert "x" in rendered and "y" in rendered
    assert len({width(line) for line in rendered.splitlines()}) == 1


@pytest.mark.parametrize("style", ["plain", "box"])
def test_a_header_shorter_than_the_rows_spans_every_column(style):
    rendered = table([["a", "b"]], headers=["name"], style=style)
    assert len({width(line) for line in rendered.splitlines()}) == 1, rendered
    if style == "box":
        assert rendered.splitlines()[1].endswith("│"), rendered


def test_headers_alone_render_a_header_row():
    rendered = table([], headers=["x", "y"])
    assert "x" in rendered and "y" in rendered
    assert len({width(line) for line in rendered.splitlines()}) == 1


# --- csv -------------------------------------------------------------------


def test_a_written_csv_starts_with_a_byte_order_mark(tmp_path):
    path = tmp_path / "out.csv"
    write_csv(path, ROWS)
    assert has_bom(path)
    assert path.read_bytes().startswith(b"\xef\xbb\xbf")


def test_a_written_csv_reads_back_the_same(tmp_path):
    path = tmp_path / "out.csv"
    write_csv(path, ROWS, headers=["الاسم", "العدد", "المدينة"])
    rows = read_csv(path)
    assert rows[0] == ["الاسم", "العدد", "المدينة"]
    assert rows[1] == ["محمد", "٣", "القاهرة"]


def test_the_default_file_is_one_utf8_bom_and_crlf_line_endings(tmp_path):
    # The file Excel needs must not change: one UTF-8 BOM, then CRLF rows.
    path = tmp_path / "out.csv"
    write_csv(path, [["محمد", "1"]], headers=["الاسم", "n"])
    assert path.read_bytes() == (
        b"\xef\xbb\xbf" + "الاسم,n\r\nمحمد,1\r\n".encode("utf-8")
    )


def test_cp1256_is_written_at_the_default_bom_and_reads_back(tmp_path):
    # #15: the legacy code page cannot carry a UTF-8 BOM, but asking for it must
    # write the file rather than raise, and read_csv must give the same rows back.
    path = tmp_path / "legacy_out.csv"
    rows = [["محمد", "1"], ["أحمد", "2"]]
    write_csv(path, rows, headers=["الاسم", "n"], encoding="cp1256")
    raw = path.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")
    assert detect_encoding(raw) == "cp1256"
    assert read_csv(path) == [["الاسم", "n"], ["محمد", "1"], ["أحمد", "2"]]


def test_utf8_sig_writes_exactly_one_bom(tmp_path):
    # #15: utf-8-sig already writes a BOM; bom=True must not write a second one.
    path = tmp_path / "sig.csv"
    write_csv(path, [["a", "b"]], encoding="utf-8-sig")
    raw = path.read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf")
    assert not raw.startswith(b"\xef\xbb\xbf\xef\xbb\xbf")
    assert raw.count(b"\xef\xbb\xbf") == 1


def test_utf8_sig_without_a_bom_is_rejected(tmp_path):
    # #15: encoding and bom contradict each other; reject the pair by name.
    path = tmp_path / "sig_no_bom.csv"
    with pytest.raises(ValueError, match="utf-8-sig.*byte order mark"):
        write_csv(path, [["a"]], encoding="utf-8-sig", bom=False)
    assert not path.exists()


def test_the_bom_can_be_left_off(tmp_path):
    path = tmp_path / "out.csv"
    write_csv(path, ROWS, bom=False)
    assert not has_bom(path)


def test_a_utf8_file_without_a_bom_is_detected(tmp_path):
    path = tmp_path / "plain.csv"
    path.write_text("a,b\n1,2\n", encoding="utf-8")
    assert detect_encoding(path.read_bytes()) == "utf-8"


def test_a_file_with_a_bom_is_named_as_such():
    assert detect_encoding(BOM.encode("utf-8") + b"a,b\n") == "utf-8-sig"


def test_the_legacy_arabic_code_page_is_detected_and_read(tmp_path):
    path = tmp_path / "legacy.csv"
    path.write_bytes("\u0645\u062d\u0645\u062f,\u0623\u062d\u0645\u062f\n".encode("cp1256"))
    assert detect_encoding(path.read_bytes()) == "cp1256"
    assert read_csv(path)[0] == ["محمد", "أحمد"]


def test_csv_text_can_be_produced_without_a_file():
    text = to_csv_text([["a", "b"]], bom=True)
    assert text.startswith(BOM)
    assert text.endswith("\r\n")


def test_a_csv_with_a_quoted_comma_survives(tmp_path):
    path = tmp_path / "q.csv"
    write_csv(path, [["a,b", "c"]])
    assert read_csv(path)[0] == ["a,b", "c"]


# --- the package -----------------------------------------------------------


def test_the_docstring_examples_run():
    import doctest

    failures = doctest.testmod(shamy_jadwal)
    assert failures.failed == 0


def test_the_version_is_declared():
    assert shamy_jadwal.__version__ == "0.2.0"


# --- command line ----------------------------------------------------------


def test_the_cli_measures_width():
    out = _run([sys.executable, "-m", "shamy_jadwal", "--width", VOCALISED], capture_output=True, check=True)
    assert out.stdout.strip() == "4"


def test_the_cli_renders_a_csv_as_a_table(tmp_path):
    path = tmp_path / "data.csv"
    write_csv(path, ROWS, headers=["الاسم", "العدد", "المدينة"])
    out = _run([sys.executable, "-m", "shamy_jadwal", "--table", str(path), "--headers"], capture_output=True, check=True)
    assert "محمد" in out.stdout
    assert len({width(line) for line in out.stdout.strip().splitlines()}) == 1


def test_the_cli_can_cap_a_table_column_width(tmp_path):
    path = tmp_path / "wide.csv"
    write_csv(path, [["هذا نص طويل جدا يحتاج الى قص"]])
    uncapped = _run([sys.executable, "-m", "shamy_jadwal", "--table", str(path)],
                    capture_output=True, check=True)
    capped = _run([sys.executable, "-m", "shamy_jadwal", "--table", str(path), "--max-width", "20"],
                  capture_output=True, check=True)
    assert uncapped.stdout == table(read_csv(path)) + "\n"
    assert width(capped.stdout.rstrip("\n")) <= 20
    assert "…" in capped.stdout


def test_the_cli_aligns_every_column(tmp_path):
    path = tmp_path / "data.csv"
    write_csv(path, [["محمد", "3"], ["علي", "12"]], headers=["name", "n"])
    out = _run([sys.executable, "-m", "shamy_jadwal", "--table", str(path), "--headers", "--align", "right"],
               capture_output=True, check=True)
    assert out.stdout == table([["محمد", "3"], ["علي", "12"]], headers=["name", "n"], aligns="right") + "\n"


def test_the_cli_aligns_columns_one_by_one(tmp_path):
    path = tmp_path / "data.csv"
    write_csv(path, [["محمد", "3"], ["علي", "12"]], headers=["name", "n"])
    out = _run([sys.executable, "-m", "shamy_jadwal", "--table", str(path), "--headers",
                "--align", "left,right"], capture_output=True, check=True)
    assert out.stdout == table([["محمد", "3"], ["علي", "12"]], headers=["name", "n"],
                               aligns=["left", "right"]) + "\n"


def test_the_cli_rejects_an_alignment_it_does_not_have(tmp_path):
    path = tmp_path / "data.csv"
    write_csv(path, [["a", "1"]])
    out = _run([sys.executable, "-m", "shamy_jadwal", "--table", str(path), "--align", "middle"],
               capture_output=True)
    assert out.returncode == 2
    assert "left, right or center" in out.stderr


def test_the_cli_keeps_align_to_the_table_mode():
    out = _run([sys.executable, "-m", "shamy_jadwal", "--align", "right", "--width", "محمد"],
               capture_output=True)
    assert out.returncode == 2
    assert "--align only applies to --table" in out.stderr


def test_the_cli_reports_more_alignments_than_columns(tmp_path):
    path = tmp_path / "data.csv"
    write_csv(path, [["a", "1"]])
    out = _run([sys.executable, "-m", "shamy_jadwal", "--table", str(path), "--align", "left,right,center"],
               capture_output=True)
    assert out.returncode == 1
    assert out.stderr.startswith("error:")
    assert "3 entries for 2 columns" in out.stderr


@pytest.mark.parametrize("value", ["0", "-1"])
def test_the_cli_rejects_nonpositive_max_width(tmp_path, value):
    path = tmp_path / "data.csv"
    write_csv(path, [["value"]])
    out = _run([sys.executable, "-m", "shamy_jadwal", "--table", str(path), "--max-width", value],
               capture_output=True)
    assert out.returncode == 2
    assert "--max-width" in out.stderr


def test_the_cli_renders_a_header_wider_than_its_data(tmp_path):
    path = tmp_path / "data.csv"
    write_csv(path, [["a", "1"]], headers=["name", "number", "note"])
    out = _run([sys.executable, "-m", "shamy_jadwal", "--table", str(path), "--headers"], capture_output=True, check=True)
    assert "note" in out.stdout


def test_the_cli_reports_the_encoding(tmp_path):
    path = tmp_path / "data.csv"
    write_csv(path, ROWS)
    out = _run([sys.executable, "-m", "shamy_jadwal", "--check-csv", str(path)], capture_output=True, check=True)
    assert "utf-8-sig" in out.stdout
    assert "bom: yes" in out.stdout


def test_the_cli_fixes_a_csv(tmp_path):
    source = tmp_path / "plain.csv"
    target = tmp_path / "fixed.csv"
    source.write_text("محمد,3\n", encoding="utf-8")
    out = _run([sys.executable, "-m", "shamy_jadwal", "--fix-csv", str(source), str(target)], capture_output=True, check=True)
    assert "byte order mark" in out.stdout
    assert has_bom(target)


@pytest.mark.parametrize("option", ["--table", "--check-csv"])
def test_the_cli_names_the_option_for_a_missing_csv(tmp_path, option):
    missing = tmp_path / "missing.csv"
    out = _run([sys.executable, "-m", "shamy_jadwal", option, str(missing)], capture_output=True)
    assert out.returncode == 1
    assert option in out.stderr
    assert "no such file" in out.stderr
    assert str(missing) in out.stderr
    assert "[Errno" not in out.stderr


def test_the_cli_names_the_missing_fix_csv_source(tmp_path):
    missing = tmp_path / "missing.csv"
    target = tmp_path / "out.csv"
    out = _run([sys.executable, "-m", "shamy_jadwal", "--fix-csv", str(missing), str(target)], capture_output=True)
    assert out.returncode == 1
    assert "--fix-csv" in out.stderr
    assert "no such file" in out.stderr
    assert str(missing) in out.stderr
    assert "[Errno" not in out.stderr


@pytest.mark.parametrize("option", ["--table", "--check-csv"])
def test_the_cli_names_the_option_for_a_directory(tmp_path, option):
    out = _run([sys.executable, "-m", "shamy_jadwal", option, str(tmp_path)], capture_output=True)
    assert out.returncode == 1
    assert option in out.stderr
    assert "directory" in out.stderr
    assert str(tmp_path) in out.stderr
    assert "[Errno" not in out.stderr


def test_the_cli_asks_for_a_mode():
    out = _run([sys.executable, "-m", "shamy_jadwal"], input="", capture_output=True)
    assert out.returncode == 2
    assert "nothing to do" in out.stderr
    assert out.stdout == ""


def test_the_cli_reports_an_unwritable_target_as_an_error(tmp_path):
    source = tmp_path / "in.csv"
    source.write_text("name\nمحمد\n", encoding="utf-8")
    target = tmp_path / "missing-directory" / "out.csv"
    out = _run([sys.executable, "-m", "shamy_jadwal", "--fix-csv", str(source), str(target)], capture_output=True)
    assert out.returncode == 1
    assert out.stderr.startswith("error: ")
    assert out.stdout == ""


def test_to_csv_text_puts_the_header_row_first_after_the_mark():
    text = to_csv_text([["محمد", "3"]], headers=["name", "n"], bom=True)
    assert text.startswith(BOM)
    assert text.splitlines()[1:] == ["محمد,3"]


def test_read_csv_drops_the_byte_order_mark_from_the_first_cell(tmp_path):
    path = tmp_path / "marked.csv"
    path.write_bytes(BOM.encode("utf-8") + "name\nمحمد\n".encode("utf-8"))
    assert read_csv(path) == [["name"], ["محمد"]]


def test_a_table_refuses_aligns_that_do_not_match_its_columns():
    with pytest.raises(ValueError, match="aligns has 1 entries for 2 columns"):
        table([["محمد", "3"]], aligns=["left"])


def test_a_wide_character_takes_two_cells():
    assert char_width("日") == 2
    assert width("محمد日") == 6


def test_truncate_cuts_without_an_ellipsis_when_the_limit_is_too_small_for_one():
    assert truncate("محمد", 1) == "م"
    assert truncate("محمد", 0) == ""


def test_a_table_takes_one_alignment_for_every_column():
    assert table([["محمد", "3"], ["علي", "12"]], aligns="right") == "محمد   3\n علي  12"


def test_a_combining_mark_takes_no_cell():
    assert char_width("\u064e") == 0
    assert char_width("\u0301") == 0
    assert width("مُ") == 1
