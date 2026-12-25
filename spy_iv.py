"""Compare midpoint and fitted IV in one session of the free options sample."""

import argparse
import csv
import hashlib
import io
from collections import Counter
from decimal import Decimal
from statistics import median
from zipfile import ZipFile

MEMBER = "day_by_date/2022-08-25_options.csv"
EXPECTED = "9f39e69a4d5e9f88c24aae08cd44af13423ef4d1e5f9681b98f9dd7b1ca53ee4"


def read_sample(archive):
    with ZipFile(archive) as source:
        data = source.read(MEMBER)
    if hashlib.sha256(data).hexdigest() != EXPECTED:
        raise ValueError(f"{MEMBER} differs from the documented sample. Check its version.")
    return csv.DictReader(io.StringIO(data.decode("utf-8-sig")))


def analyze(rows):
    """Return availability counts, selected calls and paired absolute IV gaps."""
    availability = Counter()
    selected = 0
    gaps = []
    for row in rows:
        midpoint = row["iv"].strip()
        surface = row["iv_surface"].strip()
        availability[bool(midpoint), bool(surface)] += 1
        if not (
            row["underlying"] == "SPY" and row["type"] == "call"
            and row["expiration"] == "2022-09-16"
            and 400 <= Decimal(row["strike"]) <= 440
        ):
            continue
        selected += 1
        if midpoint and surface:
            # A difference of 0.01 in annualized decimal IV is one percentage point.
            gaps.append(abs(Decimal(surface) - Decimal(midpoint)) * 100)
    return availability, selected, gaps


def report(archive):
    counts, selected, gaps = analyze(read_sample(archive))
    print(f"2022-08-25 | all sample contracts: {sum(counts.values()):,}")
    print(f"Both IV fields: {counts[True, True]:,}")
    print(f"Midpoint only:  {counts[True, False]:,}")
    print(f"Fitted only:    {counts[False, True]:,}")
    print(f"Neither:        {counts[False, False]:,}")
    print(f"SPY calls | 2022-09-16 | strikes 400-440 | paired: {len(gaps)}/{selected}")
    if gaps:
        print(f"Median absolute IV gap: {median(gaps):.4f} percentage points")
    else:
        print("Median absolute IV gap: unavailable")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", help="Path to us_options_sample_2022H2.zip")
    report(parser.parse_args().archive)
