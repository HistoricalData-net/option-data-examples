# Historical US options data in Python

**How different are midpoint IV and fitted IV for the same SPY call?** On August 25, 2022, the median absolute difference was **0.0276 percentage points** for the 41 calls in the strike range below. Both fields were populated for all 41. Across the entire sample that day, only 26,901 of 32,418 contracts had both values.

[Cite this release](CITATION.md) · [BibTeX](citation.bib) · [Version 1.0.0](https://github.com/HistoricalData-net/option-data-examples/releases/tag/v1.0.0) · [DOI 10.5281/zenodo.25645712](https://doi.org/10.5281/zenodo.25645712)

[Download the free options sample](https://historicaldata.net/file/us_options_sample_2022H2.zip) (250 MB) · [Field guide](https://historicaldata.net/midpoint-iv-vs-fitted-iv.html) · [Options coverage](https://historicaldata.net/options.html)

**Using Optopsy?** [Import a SPY chain with Python](optopsy-spy/). Check all 8,392 rows and see where missing deltas overlap with unavailable quotes. Added after v1.0.0.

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

## Reproducing an older notebook

This example uses [us_options_sample_2022H2.zip](https://historicaldata.net/file/us_options_sample_2022H2.zip), which includes `iv_surface`. Some older tutorials use [options_sample_2022H2.zip](https://historicaldata.net/file/options_sample_2022H2.zip), which includes `quote_time`. The two fields serve different purposes. Check the CSV header and verify the hash for the exact version you used. Keep an existing pinned input unchanged when reproducing an older result.

For example, the SHA-256 of `day_by_date/2022-09-15_options.csv` is `054acc61106b15a21a2b166e975a506fb0559b9a8d7ec896817ab5e6eb8c208a` in the older sample and `29a0e27975ef684e9dfe3e8a1474622687eafa9c23644f7d8552d8f50ef6d011` in the current sample. These are hashes of the uncompressed daily CSVs.

[See how to interpret midpoint IV, its status and fitted IV](https://github.com/HistoricalData-net/option-volatility-research/tree/main/iv-fields).
