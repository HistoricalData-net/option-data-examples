# Historical US options data in Python

**How different are midpoint IV and fitted IV for the same SPY call?** On August 25, 2022, the median absolute difference was **0.0276 percentage points** for the 41 calls in the strike range below. Both fields were populated for all 41. Across the entire sample that day, only 26,901 of 32,418 contracts had both values.

[Download the free options sample](https://historicaldata.net/file/us_options_sample_2022H2.zip) (250 MB) · [Field guide](https://historicaldata.net/midpoint-iv-vs-fitted-iv.html) · [Options coverage](https://historicaldata.net/options.html)

## Reproduce the comparison

Download [spy_iv.py](spy_iv.py) and the ZIP above into the same folder. Run this command in that folder with Python 3.10 or newer. No packages, API key or extraction are required.

```bash
python spy_iv.py us_options_sample_2022H2.zip
```

The script checks the SHA-256 of `day_by_date/2022-08-25_options.csv` against the value in [the code](spy_iv.py). It reads that file only and never runs code from the archive.

### 1. Check availability before filtering

| Values in the row | Contract rows |
| --- | ---: |
| Both `iv` and `iv_surface` | 26,901 |
| Midpoint only | 838 |
| Fitted only | 1,884 |
| Neither | 2,795 |
| **Total for this file** | **32,418** |

A filter that requires a midpoint estimate would discard 1,884 rows with a fitted estimate. `iv_flag` describes the midpoint calculation. Check `iv_surface` for missing values separately. A blank field stays missing.

### 2. Hold expiration and option type constant

Select SPY calls expiring September 16, 2022, with strikes from 400 through 440 inclusive. For each pair of annualized decimal IVs, compute `100 × abs(iv_surface − iv)`. Take the median over the 41 paired rows. The result is in percentage points of volatility.

The fitted surface and the individual contract's quoted midpoint answer different questions. This comparison measures their gap on one date. It cannot establish pricing accuracy or tell you which estimate will perform better in a backtest.

[More Python examples](https://historicaldata.net/options-python-research.html) · [Options quality report](https://historicaldata.net/options-data-quality-report.html) · [All samples](https://historicaldata.net/samples.html)

## Tests and licensing

Run `python -m unittest -v` for offline tests with synthetic records. The [MIT license](LICENSE) covers the example code. Data is downloaded separately and remains subject to the [HistoricalData.net terms](https://historicaldata.net/terms.html#license).
