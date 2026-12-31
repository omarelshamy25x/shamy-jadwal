"""Print rows with Arabic in them as a table that lines up.

Run: python examples/terminal_table.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from shamy_jadwal import table  # noqa: E402

rows = [
    ["محمد", "3", "١٢٠٠"],
    ["Ali", "12", "300"],
    ["عبد الرحمن", "7", "45"],
]

print(table(rows, headers=["name", "orders", "total"], aligns=["left", "right", "right"]))
print()
print(table(rows, headers=["name", "orders", "total"], style="box", max_width=8))
