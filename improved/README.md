# Technological Disruption in the Labor Market: code for Figure 3 (churn by decade, 1880 to 2020)

Code written from the paper of Deming, Ong and Summers (NBER Working Paper 33323) and its data appendix. The authors published neither code nor data. What was done, how it was checked and where it falls short: [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

Python 3.11 with numpy, pandas and PyMuPDF.

| Script | What it does |
|---|---|
| `run.sh` | the whole chain, from the saved inputs to the checks, in about one minute |
| `code/printed_crosswalk.py` | reads the crosswalk tables printed in the data appendix and finds the code of every title |
| `code/from_extract.py` | reads the IPUMS extract, counts workers by occupation and runs the next two scripts |
| `code/crosswalk.py` | the crosswalks to two-digit occupation groups, checked against the printed ones |
| `code/churn.py` | shares, churn and the comparison with Figure 3; variants |
| `code/read_figure1.py`, `code/check_figure1.py`, `code/check_text.py` | checks against Figure 1 and the numbers in the text |
| `code/check_misses.py` | where the two misses against Figure 3 can come from |

Results: `out/checks.txt` first, then `out/churn_extract.tsv` (the 13 bars beside those of the paper), `out/variants.txt` and `out/misses_check.txt`. Choices: `out/choices.tsv`.

## The extract to order

IPUMS USA gives extracts after a free registration (https://usa.ipums.org). Order one rectangular extract, format CSV:

- Samples: 1880 10% (us1880d), 1900 5% (us1900j), 1910 1% (us1910k), 1920 1% (us1920a), 1930 5% (us1930b), 1940 1% (us1940a), 1950 1% (us1950a), 1960 5% (us1960b), 1970 1% state form 2 (us1970b), 1980 5% state (us1980a), 1990 5% state (us1990a), 2000 5% (us2000a), ACS 2010 (us2010a), ACS 2019 (us2019a).
- Variables: YEAR, PERWT, AGE, GQ, EMPSTAT, OCC, OCC1950, OCCSOC.
- Case selection: AGE 18 to 64. The extract used here has 44,745,663 persons.

## Run

Save the files named in `inputs/README.md`, then:

    bash run.sh inputs out
    python3 test/run_test.py inputs/dorn out/printed_crosswalk.tsv

The test uses made-up persons, for execution only. Its result is `test/RESULT.txt`.

## What is not here

The extract, and tables that repeat it or the authors' printed crosswalk: `out/counts_extract.tsv`, `out/pums_2000_extract.tsv`, `out/printed_crosswalk.tsv`, `out/printed_unmatched.tsv`, `out/occ_lists.tsv` and `out/crosswalk_soc2.tsv`. The scripts write them on your machine. Do not publish them.
