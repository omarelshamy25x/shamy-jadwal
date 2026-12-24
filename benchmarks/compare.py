"""shamy-jadwal against wcwidth on the same measurement.

    python -m pip install wcwidth
    python benchmarks/compare.py

`width()` counts the Arabic marks and the direction controls the way a terminal draws them;
`wcswidth()` is a precomputed table and does the same for most text. Each number is strings
per second, best of five runs, on the machine you run it on.
"""

import sys
import time
from importlib.metadata import version

import wcwidth

from shamy_jadwal import width

STRINGS = ["مُحَمَّد", "اللَّهُ أَكْبَرُ", "name محمد 3", "مدرسة الأطفال"] * 400


def rate(func, repeat=5):
    best = float("inf")
    for _ in range(repeat):
        start = time.perf_counter()
        for text in STRINGS:
            func(text)
        best = min(best, time.perf_counter() - start)
    return len(STRINGS) / best


def main():
    ours = rate(width)
    theirs = rate(wcwidth.wcswidth)
    print("| task | shamy-jadwal | wcwidth | ratio |")
    print("| --- | ---: | ---: | ---: |")
    print(f"| measure a string | {ours:,.0f}/s | {theirs:,.0f}/s | {ours / theirs:.2f}x |")
    print("\nMeasured against wcwidth %s." % version("wcwidth"))


if __name__ == "__main__":
    sys.exit(main())
