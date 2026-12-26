# Import a SPY option chain into Optopsy

On August 25, 2022, **7,112 of 8,392** SPY contract rows in this sample passed a two-sided quote and delta check. The order of those checks matters if you want to explain the exclusions. This example imports the full chain first so you can change the filters.

## Run it

Use Python 3.12 in a fresh virtual environment. Download the [free options ZIP](https://historicaldata.net/file/us_options_sample_2022H2.zip) and run these commands from this directory, using your local ZIP path.

~~~bash
python -m pip install optopsy==2.4.2 pandas==2.3.3
python -m unittest -v
python read_chain.py /path/to/us_options_sample_2022H2.zip
~~~

[read_chain.py](read_chain.py) verifies the SHA-256 of `day_by_date/2022-08-25_options.csv` in memory. The script resolves column positions from the header and calls [Optopsy 2.4.2](https://github.com/goldspanlabs/optopsy/tree/v2.4.2) via `csv_data`. A separate read by column name checks all 12 resulting fields, including missing values, in row order.

| Source column | Optopsy field |
| --- | --- |
| `underlying` | `underlying_symbol` |
| `underlying_close` | `underlying_price` |
| `type` | `option_type` |
| `iv` | `implied_volatility` |
| `expiration`, `quote_date` | Same names, converted to dates |
| `strike`, `bid`, `ask`, `delta`, `volume`, `open_interest` | Same names and values |

A fitted `iv_surface` is a separate estimate. We leave a missing midpoint IV or delta blank. The example rejects ambiguous symbol/date/type/expiration/strike keys. Check contract identifiers and adjustments separately before generalizing that key to a larger universe.

## Inspect the exclusions

| Step | Removed at this step | Remaining |
| --- | ---: | ---: |
| Select SPY on the pinned date | — | 8,392 |
| Require a positive bid and a finite ask at least as high as the bid | 725 | 7,667 |
| Require a delta between −1 and 1, inclusive | 555 | 7,112 |

Across the original 8,392 rows, 1,280 lack delta. All 725 rejected quotes are already in that group. The script also prints the bid, ask and delta for the September 16, 2022 SPY 420 call for a manual cross-check.

~~~python
from read_chain import load_spy, select_quotes

chain = load_spy("us_options_sample_2022H2.zip")
selected, counts = select_quotes(chain)
print(selected.groupby("option_type").size())
~~~

This snapshot tests the import. A strategy study needs additional trading dates, a consistent contract key, execution assumptions and treatment of gaps. The filter can change the mix of strikes and expirations. It cannot establish executable prices or returns.

This independent example was added after v1.0.0. The [MIT license](../LICENSE) covers the code. The [data terms](https://historicaldata.net/terms.html#license) apply separately to the sample.
