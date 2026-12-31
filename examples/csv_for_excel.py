"""Write a CSV that Excel opens without mangling the Arabic, then read it back.

Run: python examples/csv_for_excel.py
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from shamy_jadwal import detect_encoding, has_bom, read_csv, write_csv  # noqa: E402

rows = [["الاسم", "المبلغ"], ["محمد", "١٢٠٠"], ["Ali", "300"]]
path = os.path.join(tempfile.gettempdir(), "shamy-jadwal-example.csv")

# A byte order mark by default, which is what Excel on Windows needs to read UTF-8.
write_csv(path, rows)
print("written:", path)
print("has BOM:", has_bom(path))
with open(path, "rb") as handle:
    print("detected encoding:", detect_encoding(handle.read()))
print("read back:", read_csv(path))
