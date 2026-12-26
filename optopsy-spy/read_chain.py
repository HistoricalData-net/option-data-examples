"""Read one SPY chain with Optopsy and check it against the original CSV."""
import argparse
import csv
import hashlib
import io
from zipfile import ZipFile

import optopsy as op
import pandas as pd

MEMBER = "day_by_date/2022-08-25_options.csv"
SHA256 = "9f39e69a4d5e9f88c24aae08cd44af13423ef4d1e5f9681b98f9dd7b1ca53ee4"
FIELDS = {
    "underlying_symbol": "underlying",
    "underlying_price": "underlying_close",
    "option_type": "type",
    "expiration": "expiration",
    "quote_date": "quote_date",
    "strike": "strike",
    "bid": "bid",
    "ask": "ask",
    "delta": "delta",
    "implied_volatility": "iv",
    "volume": "volume",
    "open_interest": "open_interest",
}
KEY = ["underlying_symbol", "quote_date", "option_type", "expiration", "strike"]


def import_spy(data):
    """Resolve zero-based positions by name, then check every mapped value."""
    header = next(csv.reader([data.split(b"\n", 1)[0].decode("utf-8-sig")]))
    if len(header) != len(set(header)):
        raise ValueError("Duplicate CSV column name")
    positions = {field: header.index(name) for field, name in FIELDS.items()}
    mapped = op.csv_data(io.BytesIO(data), **positions)
    chain = mapped.loc[mapped.underlying_symbol == "SPY", list(FIELDS)].reset_index(drop=True)

    # Independent, name-based read to catch off-by-one indices and reordered rows.
    source = pd.read_csv(io.BytesIO(data), usecols=list(FIELDS.values()))
    reference = source.loc[source.underlying == "SPY", list(FIELDS.values())].reset_index(drop=True)
    reference.columns = list(FIELDS)
    for name in ("quote_date", "expiration"):
        reference[name] = pd.to_datetime(reference[name], format="%Y-%m-%d")
    pd.testing.assert_frame_equal(chain, reference, check_exact=True)
    if chain.empty or not chain.quote_date.eq(pd.Timestamp("2022-08-25")).all():
        raise ValueError("Expected a SPY snapshot for August 25, 2022")
    if chain[KEY].isna().any().any() or chain.duplicated(KEY).any():
        raise ValueError("Missing or ambiguous contract key")
    if not chain.option_type.isin(["call", "put"]).all():
        raise ValueError("Unexpected option type")
    return chain


def select_quotes(chain):
    """Separate exclusions so a missing quote and delta count only once."""
    quote_ok = chain.bid.gt(0) & chain.ask.ge(chain.bid) & chain.ask.lt(float("inf"))
    delta_ok = chain.delta.between(-1, 1)
    counts = {
        "SPY rows": len(chain),
        "Missing delta (including excluded quotes)": int(chain.delta.isna().sum()),
        "Excluded for quote": int((~quote_ok).sum()),
        "Excluded for delta after quote check": int((quote_ok & ~delta_ok).sum()),
        "Selected": int((quote_ok & delta_ok).sum()),
    }
    return chain.loc[quote_ok & delta_ok].copy(), counts


def load_spy(archive):
    with ZipFile(archive) as z:
        if z.getinfo(MEMBER).file_size > 32 * 1024**2:
            raise ValueError("Unexpectedly large sample member")
        data = z.read(MEMBER)
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError(f"Unexpected sample version for {MEMBER}")
    return import_spy(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    chain = load_spy(parser.parse_args().archive)
    selected, counts = select_quotes(chain)
    for label, n in counts.items():
        print(f"{label}: {n:,}")
    example = selected.loc[
        (selected.option_type == "call") & (selected.strike == 420)
        & (selected.expiration == pd.Timestamp("2022-09-16")),
        ["bid", "ask", "delta"],
    ]
    if len(example) != 1:
        raise ValueError("Expected one SPY September 16, 2022 420 call")
    print("SPY 2022-09-16 420 call")
    print(example.to_string(index=False))


if __name__ == "__main__":
    main()
