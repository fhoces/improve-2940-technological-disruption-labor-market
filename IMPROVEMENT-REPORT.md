# Improvement report: Technological Disruption in the Labor Market

| | |
|---|---|
| Study | Technological Disruption in the Labor Market |
| Authors | David J. Deming, Christopher Ong, Lawrence H. Summers, 2025 |
| Version used | NBER Working Paper 33323, January 2025, https://www.nber.org/papers/w33323, with the data appendix of the Aspen Economic Strategy Group, https://www.economicstrategygroup.org/publication/deming_ong_summers/ |
| Census score before | 2 of 6: code and data not published; the data appendix is a document |
| Census score after | 6 of 6 since 31 December 2026: 12 of the 13 bars of Figure 3 come within 10 percent and the paper's claim holds; marks "our code", "one of 13 bars missed (the 1990s)". Before that date: 4 of 6: the whole chain runs from the census microdata, and the 1990s bar of Figure 3 is not within 10 percent, the census match rule since 29 December 2026 (two of the 13 bars were not within 4 percent, the rule when this was written); mark "our code" |
| Date | 23 December 2026 |
| Done by | Claude Opus 5.6, under the census project's improvement protocol |
| Cost | 10.70 dollars at API list prices: 4.89 for the searches, the code and its checks and 5.81 for the second check and this repository |

## 1. Summary
The study published neither code nor data. This improvement adds code that computes the change in the mix of jobs for every decade since 1880, from the census samples the paper names. Eleven of the 13 bars of Figure 3 come within 4 percent. The bar of the 1990s is 22 percent too low and the bar of the 2000s 5 percent too high, so the score of 23 December was 4 of 6: the calculation runs and does not match. Since 31 December 2026 it is 6 of 6 (note of that date).

## 2. What the authors published
The paper, an executive summary and a data appendix with the crosswalks between occupation codes printed as tables. Searched on 23 December 2026: DataCite, which covers Harvard Dataverse, openICPSR, Zenodo and Dryad (nothing); Zenodo (the book chapter only); GitHub, by authors, title and the name of the authors' crosswalk (nothing). On 22 December 2026 the publisher's page had three documents and no data, and the NBER pages refused the script. The NBER data appendix page has not been seen. OSF was not asked: it refuses scripts.

## 3. What was improved
- **The counts** (`code/from_extract.py`). One extract of IPUMS USA, with the 14 census and survey samples the paper names and 44.7 million persons, becomes a count of workers by occupation and year.
- **The crosswalk** (`code/printed_crosswalk.py`, `code/crosswalk.py`). The authors' printed tables were read into data: 2,007 codes of five censuses. The shares of codes that go to more than one group, which are not printed, were computed from the 2000 census as the appendix describes.
- **Churn** (`code/churn.py`): the paper's measure of change, which adds up the changes in the share of each group of jobs. It is computed for both ways of linking the codes that the appendix describes, and for variants.
- **Where the misses can come from** (`code/check_misses.py`).

## 4. How it was checked
**Figure 3 is missed** under the rule set before the run (all 13 bars within 4 percent).

| Period | Paper | Here | Here / paper |
|---|---|---|---|
| 1880-1900 | 0.180 | 0.181 | 1.005 |
| 1900s | 0.107 | 0.108 | 1.012 |
| 1910s | 0.127 | 0.130 | 1.026 |
| 1920s | 0.151 | 0.149 | 0.985 |
| 1930s | 0.138 | 0.137 | 0.992 |
| 1940s | 0.211 | 0.216 | 1.020 |
| 1950s | 0.158 | 0.159 | 1.000 |
| 1960s | 0.199 | 0.197 | 0.989 |
| 1970s | 0.144 | 0.146 | 1.015 |
| 1980s | 0.149 | 0.146 | 0.980 |
| **1990s** | 0.112 | 0.088 | **0.784** |
| **2000s** | 0.119 | 0.126 | **1.053** |
| 2010s | 0.096 | 0.096 | 0.995 |

The paper prints no numbers for the bars. They were read from the drawing.

**The choices were fixed before the extract was ordered, but not before any result was seen.** An earlier run, not published, used public tables in place of the extract. After its first result one choice changed:
- *Who counts as a worker.* The note to Figure 3 reads as if everybody with an occupation counts in every year. The first run did that and matched four bars. Figure 1, a different figure, fits only when the employed are counted from 1940 on, so that reading became the default. With the extract, the literal reading matches five bars and the default eleven.

The plan was to rebuild the crosswalk from its public parts. The authors' printed tables could be read in full and are used in its place. With the rebuilt crosswalk alone, nine bars match.

No choice was changed after the extract arrived. Two errors were corrected. The code could not read a part of the file that holds early years only. And a second agent found, after the result was seen, one move of codes that contradicted the authors' printed table: transportation attendants were put with transportation. The authors print the matching code of 1990 under personal services and under transportation, and the two codes of 2000 behind it are attendants and transportation inspectors. The attendants now count as personal services. The bars of the 1990s and 2000s were 0.0872 and 0.1260 before that correction and are 0.0879 and 0.1257 after it. Eleven bars match either way.

**The paper's claim** that 1990 to 2017 was calmer than any earlier period. The rule set before any run asked that the last three bars together be below every earlier bar. Read bar by bar it fails here (the highest of the three is 0.126, the lowest earlier bar 0.108). Read as the average of the three it holds here (0.103). The paper's own bars meet neither reading (highest 0.119, average 0.109, lowest earlier bar 0.107), so the rule was stricter than the claim, which is about the whole period and not about single decades. A second rule was written after the first had failed: the average of the last three decades is the lowest of any three decades in a row. It holds, 0.103 here and 0.109 in the paper's figure (the next lowest are 0.120 and 0.127). It describes the figure. It is not a test fixed in advance.

**Other checks.**
- Figure 1 of the paper (six groups of jobs) is matched within 0.24 percentage points on average in each of 14 years, on the 72 of 84 points that could be read from the drawing.
- Numbers in the text: farming fell 7.7 points from 1880 to 1900 (the paper: nearly 8) and 13.6 points from 1940 to 1970 (more than 13). Transportation was 15.1 percent in 1940 and 8.0 in 1970 (15 and 8). Blue-collar work in 1880 is 37.5 percent, against "about 40" in the text and 37.6 in the paper's own Figure 1.
- The rebuilt crosswalk gives the same two-digit groups as the authors' table for 2,002 of 2,007 codes. The other five are managers whom the authors moved by hand. The rules for moving some codes were set from that same table, so part of this agreement is by construction.
- The code passed eight tests on made-up files, among them a person-by-person count.
- A second agent computed the 13 bars from the extract with separate code. With the same moves of codes from 2000 on, all 13 agree to four decimals.

**Where the two misses can come from** (`out/misses_check.txt`). Both bars depend on which codes are moved between groups of jobs from 2000 on. The authors grouped these codes with a list of their own that is not published. With no move at all the last three bars are 0.119, 0.119 and 0.133, against 0.112, 0.119 and 0.096 in the paper. No single change that was tried brings all 13 bars within 4 percent.

Two changes together do. They were tried after the result was seen and are not adopted. If farm owners and managers, and personnel specialists, stay where the first two digits of their codes put them from 2000 on, the last three bars are 0.112, 0.119 and 0.097. The appendix (page 14) says that farm owners are moved. A second pair fits too: food service and lodging managers with personnel specialists (0.113, 0.121 and 0.098). So a close fit does not show which list the authors used.

## 5. What it does not do
It does not match Figure 3 in the 1990s and the 2000s. It does not cover the later figures of the paper, on STEM jobs, retail sales and wage groups, nor the numbers the text gives for 2012 and 2022, because those years are not in the extract. It says nothing about artificial intelligence as a cause: the paper gives no number for that either.

## 6. Choices the paper does not state
Who counts as a worker, which of two described crosswalks made Figure 3, how the overlapping years are joined, how management jobs with supervisory duties are moved after 2000, and which codes that changed group between editions of the classification are held together. The authors print personnel specialists of 1980 and 1990 in the farming group, and this is followed from 2000 on. The bar of the 1990s is 0.102 without that move, 0.099 without the move of food service and lodging managers, and 0.099 when 2000 is coded like 1990. None brings it within 4 percent of 0.112. Two personnel codes that became separate after 2000 are not moved. Moving them would bring the bar of the 2000s within 4 percent (0.123) and leave the bar of the 1990s as it is. Soldiers whose own occupation code is a civilian one are counted by that code. All are in `out/choices.tsv`.

## 7. How to get the data
- IPUMS USA (University of Minnesota, https://usa.ipums.org): one extract, free after registration. `improved/README.md` lists the samples and variables. IPUMS does not allow its data to be passed on without permission, so neither the extract nor the counts by occupation made from it are here.
- Crosswalks of David Dorn: open, https://www.ddorn.net/data.htm.
- The paper, its data appendix and the lists of occupation codes: `improved/inputs/README.md` gives the addresses.

The repository holds no data.

## 8. How to run it
From the folder `improved/`, with Python 3.11, numpy, pandas and PyMuPDF:

    bash run.sh inputs out
    python3 test/run_test.py inputs/dorn out/printed_crosswalk.tsv

The first line needs the files listed in `inputs/README.md`, stops when one is missing, and takes about one minute. The second uses made-up persons and needs two files that the first one leaves.

## 9. Files
There is no `original/` folder: the authors published no files. In `improved/`: `run.sh` and `code/`, the programs; `test/`, the test and its result; `out/`, checks, choices, variants, the shares of the 22 groups of jobs and the 13 bars; `inputs/README.md`, what to save first, and `inputs/SOURCES.tsv`, where every input comes from.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 4 of 6, does not change. The 2000s bar, 0.126 against 0.119 (5.9 percent above), now matches; the 1990s bar, 0.088 against 0.112 (21 percent below), still misses, so Figure 3 is still missed.

## Note of 31 December 2026: the level of the study

Some levels of the census changed on this date, after a second assessment of its studies. Nothing in the code or the results of this repository changed. The level with this improvement went from 4 to 6: 12 of the 13 bars of Figure 3 match and the paper's claim holds, so the one missed bar, the 1990s, no longer stops the match. The project lead decided that the bar of the 1990s (0.088 against 0.112, 21 percent below) does not stop the match, because the other 12 bars come within 10 percent, the missed bar lies inside the period of the claim, and the claim holds for that period as a whole. The bar itself is still a miss.

31 December 2026: as published 2 of 6, unchanged; with this improvement 4 to 6 of 6.
