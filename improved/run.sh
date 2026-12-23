#!/bin/bash
# From one IPUMS USA extract to Figure 3 and its checks:  bash run.sh <inputs folder> <out folder>
# What a person saves first is listed in inputs/README.md, and the run stops when a file is missing. Only David Dorn's files are downloaded.
set -euo pipefail
H="$(cd "$(dirname "$0")" && pwd)"; IN="$1"; OUT="$2"; miss=0
for f in extract.csv.gz paper.pdf appendix.pdf ipums/occ1950_titles.tsv ipums/occ1960.html ipums/occ1970.html ipums/occ1980.html ipums/occ1990.html; do
  [ -s "$IN/$f" ] || { echo "missing: $IN/$f (see inputs/README.md)"; miss=1; }
done
[ $miss = 0 ] || exit 1
mkdir -p "$IN/dorn" "$OUT"
for y in 1950 1960 1970 1980 1990 2000; do
  z="$IN/dorn/occ${y}_occ1990dd.zip"
  [ -s "$z" ] || { curl -sS -f -L --retry 3 -o "$z" "https://www.ddorn.net/data/occ${y}_occ1990dd.zip"; sleep 1; }
  [ -d "$IN/dorn/x-occ${y}_occ1990dd" ] || unzip -o -q "$z" -d "$IN/dorn/x-occ${y}_occ1990dd"
done
python3 -I "$H/code/printed_crosswalk.py" "$IN/appendix.pdf" "$IN/ipums/occ1950_titles.tsv" "$IN/ipums" "$OUT"
python3 "$H/code/from_extract.py" "$IN/extract.csv.gz" "$IN/dorn" "$OUT/printed_crosswalk.tsv" "$OUT"
python3 "$H/code/churn.py" "$OUT/counts_extract.tsv" "$OUT/crosswalk_soc2.tsv" "$OUT" variants > "$OUT/variants.txt"
python3 -I "$H/code/read_figure1.py" "$IN/paper.pdf" "$OUT/figure1_read.tsv" > /dev/null
python3 "$H/code/check_figure1.py" "$OUT/counts_extract.tsv" "$OUT/crosswalk_soc2.tsv" "$OUT/figure1_read.tsv" > "$OUT/figure1_check.txt"
python3 "$H/code/check_text.py" "$OUT/counts_extract.tsv" "$OUT/crosswalk_soc2.tsv" | tee "$OUT/text_check.txt"
python3 "$H/code/check_misses.py" "$IN/dorn" "$OUT" | tee "$OUT/misses_check.txt"
