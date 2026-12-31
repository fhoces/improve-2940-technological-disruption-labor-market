# Improvement of "Technological Disruption in the Labor Market" (Deming, Ong and Summers)

NBER Working Paper 33323, January 2025.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

**Level since 31 December 2026.** The study as published: 2 of 6. With this improvement: 6 of 6. The level with this improvement went from 4 to 6: 12 of the 13 bars of Figure 3 match and the paper's claim holds, so the one missed bar, the 1990s, no longer stops the match. See the note of that date at the end of the report.

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written by the census
project from the paper and its data appendix, that computes the change in the mix of jobs for every decade since 1880 (Figure 3 of the paper)
from census microdata. Eleven of the 13 bars come within 4 percent of the figure, and the 2000s (0.126 against 0.119) within 10 percent, the census match rule
since 29 December 2026. The 1990s bar (0.088 against 0.112) misses. Everything is in `improved/`.
The repository holds none of the authors' materials and no data of IPUMS. It is not a product of the authors, the NBER or IPUMS.

## Where to get the original materials

- **The paper**: https://www.nber.org/papers/w33323.
- **The data appendix**: https://www.economicstrategygroup.org/publication/deming_ong_summers/, "Data Appendix". We found no code and no data of
  the authors. Section 2 of the report lists the places searched.
- **The census samples**: IPUMS USA, https://usa.ipums.org, one extract, free after registration. IPUMS does not allow its data to be passed on
  without permission. [improved/README.md](improved/README.md) lists the samples and variables to order.
- **The crosswalks of David Dorn**: https://www.ddorn.net/data.htm. The code downloads them.
- **The lists of occupation codes**: pages of IPUMS USA, with their addresses in [improved/inputs/README.md](improved/inputs/README.md).

## Running

Python 3.11 with numpy, pandas and PyMuPDF. From `improved/`, with the files of `inputs/README.md` saved:

    bash run.sh inputs out                                          # from the extract to the 13 bars and the checks
    python3 test/run_test.py inputs/dorn out/printed_crosswalk.tsv  # made-up persons; needs files the first line leaves

Details are in [improved/README.md](improved/README.md).
