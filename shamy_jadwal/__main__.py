"""Command line entry point.

    shamy-jadwal --table data.csv            render a CSV as an aligned table
    shamy-jadwal --table data.csv --max-width 20  cap each column at 20 cells
    shamy-jadwal --width "مُحَمَّد"          how many cells the text takes
    shamy-jadwal --check-csv data.csv        the encoding and whether it has a BOM
    shamy-jadwal --fix-csv in.csv out.csv    rewrite it so Excel opens it
"""

from __future__ import annotations

import argparse
import os
import sys

from . import (
    __version__,
    detect_encoding,
    has_bom,
    read_csv,
    table,
    width,
    write_csv,
)


def _require_csv_path(option: str, path: str) -> None:
    """Refuse paths the CLI cannot use as a CSV file, in the CLI's own voice."""
    if os.path.isdir(path):
        raise ValueError("%s: expected a file, got a directory: '%s'" % (option, path))
    if not os.path.exists(path):
        raise ValueError("%s: no such file: '%s'" % (option, path))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="shamy_jadwal",
        description="Render Arabic-aware tables and write CSV files Excel can open.",
    )
    parser.add_argument("text", nargs="*", help="text to measure; reads standard input when empty")
    parser.add_argument("--table", metavar="CSV", help="render this CSV as a table")
    parser.add_argument("--style", default="plain", choices=["plain", "box"], help="table style")
    parser.add_argument("--headers", action="store_true", help="treat the first CSV row as headers")
    parser.add_argument("--max-width", type=int, metavar="N", help="cap each table column at N cells")
    parser.add_argument("--align", metavar="ALIGN",
                        help="left, right or center for every column, or a comma-separated list in column order")
    parser.add_argument("--width", action="store_true", help="print the display width of the text")
    parser.add_argument("--check-csv", metavar="CSV", help="report the encoding and the byte order mark")
    parser.add_argument("--fix-csv", nargs=2, metavar=("IN", "OUT"), help="rewrite a CSV with a byte order mark")
    parser.add_argument("--version", action="version", version="shamy-jadwal " + __version__)
    args = parser.parse_args(argv)
    if args.max_width is not None and args.max_width < 1:
        parser.error("--max-width must be a positive integer")

    aligns = None
    if args.align is not None:
        if not args.table:
            parser.error("--align only applies to --table")
        parts = [part.strip() for part in args.align.split(",")]
        for part in parts:
            if part not in ("left", "right", "center"):
                parser.error("--align takes left, right or center, got '%s'" % part)
        aligns = parts[0] if len(parts) == 1 else parts

    try:
        if args.table:
            _require_csv_path("--table", args.table)
            rows = read_csv(args.table)
            headers = rows[0] if args.headers and rows else None
            body = rows[1:] if headers else rows
            sys.stdout.write(
                table(body, headers=headers, style=args.style, max_width=args.max_width, aligns=aligns) + "\n"
            )
            return 0
        if args.check_csv:
            _require_csv_path("--check-csv", args.check_csv)
            with open(args.check_csv, "rb") as handle:
                raw = handle.read()
            sys.stdout.write(
                "encoding: %s\nbom: %s\n" % (detect_encoding(raw), "yes" if has_bom(args.check_csv) else "no")
            )
            return 0
        if args.fix_csv:
            source, target = args.fix_csv
            _require_csv_path("--fix-csv", source)
            rows = read_csv(source)
            write_csv(target, rows)
            sys.stdout.write("wrote %s with a byte order mark\n" % target)
            return 0
        if args.width:
            text = " ".join(args.text) if args.text else sys.stdin.read().rstrip("\n")
            sys.stdout.write("%d\n" % width(text))
            return 0
    except (OSError, TypeError, ValueError) as error:
        sys.stderr.write("error: %s\n" % error)
        return 1

    parser.error("nothing to do: pass --table, --width, --check-csv or --fix-csv")
    return 2  # pragma: no cover - parser.error exits


if __name__ == "__main__":
    raise SystemExit(main())
