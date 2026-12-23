"""The exact chain, from one IPUMS USA extract (free account; the samples and variables are in README.md).

  python3 from_extract.py <extract.csv or .csv.gz> <Dorn folder> <printed_crosswalk.tsv> <out folder> [rows read at a time]

Reads the extract in pieces, keeps ages 18 to 64 outside institutions with a civilian occupation, and writes
  pums_2000_extract.tsv   workers of 2000 by OCC and OCCSOC (the split of codes that go to more than one group)
  counts_extract.tsv      weighted persons by year, system of codes, code and population
and prints how many persons each step leaves out, by year (the employed only from 1940 on, as in churn.py);
then runs crosswalk.py and churn.py: churn_extract.tsv, shares_extract_A.tsv, shares_extract_B.tsv.
"""
import sys, os, subprocess
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); X, DORN, PRINTED, OUT = sys.argv[1:5]; os.makedirs(OUT, exist_ok=True)
CHUNK = int(sys.argv[5]) if len(sys.argv) > 5 else 2_000_000   # rows read at a time; the test uses a small number
NOT_AN_OCCUPATION = {1960: {555, 990, 995}, 1970: {0, 580, 991, 995}, 1980: {0, 905, 909}, 1990: set(range(900, 1000)) | {0}}
VARS = ["YEAR", "PERWT", "AGE", "GQ", "EMPSTAT", "OCC", "OCC1950", "OCCSOC"]
if __name__ == "__main__":
    parts, split, left = [], [], []
    for d in pd.read_csv(X, usecols=lambda c: c.upper() in VARS, dtype={"OCCSOC": str, "occsoc": str}, chunksize=CHUNK):
        d.columns = [c.upper() for c in d.columns]; assert set(VARS) == set(d.columns), sorted(set(VARS) - set(d.columns))
        d["OCCSOC"] = d.OCCSOC.fillna("0").str.strip().str.replace("-", "")
        a = (d.AGE >= 18) & (d.AGE <= 64); h = a & ~d.GQ.isin([0, 3]); w = h & ((d.YEAR < 1940) | (d.EMPSTAT == 1))
        none = (d.OCC1950 >= 979) | (d.OCC1950 == 595)
        left.append(pd.DataFrame({"read": 1, "other age": ~a, "institution": a & ~h, "not employed": h & ~w, "no civilian occupation": w & none, "counted": w & ~none}).astype(int).groupby(d.YEAR).sum())
        d = d[h].copy()
        for pop, k in (("main", d.PERWT > 0), ("employed", d.EMPSTAT == 1)):
            e = d[k]; f = e[(e.OCC1950 < 979) & (e.OCC1950 != 595)]
            parts.append(f.groupby(["YEAR", "OCC1950"]).PERWT.sum().rename("n").reset_index().rename(columns={"OCC1950": "code"}).assign(system="occ1950", population=pop))
            f = e[e.YEAR.isin(NOT_AN_OCCUPATION)]; f = f[np.array([o not in NOT_AN_OCCUPATION[y] for y, o in zip(f.YEAR, f.OCC)], dtype=bool)]   # a plain empty list would drop the columns
            g = f.groupby(["YEAR", "OCC"]).PERWT.sum().rename("n").reset_index().rename(columns={"OCC": "code"}).assign(population=pop)
            parts.append(g.assign(system="occ" + g.YEAR.astype(str)))
            f = e[(e.YEAR >= 2000) & ~e.OCCSOC.str[:2].isin(["55", "99", "00", "0", ""])]
            parts.append(f.groupby(["YEAR", "OCCSOC"]).PERWT.sum().rename("n").reset_index().rename(columns={"OCCSOC": "code"}).assign(system="soc", population=pop))
        s = d[(d.YEAR == 2000) & (d.OCC > 0) & (d.PERWT > 0)]
        for pop, e in (("main", s), ("employed", s[s.EMPSTAT == 1])):     # the split uses "main"; "employed" serves check_misses.py
            split.append(e.groupby(["OCC", "OCCSOC"]).PERWT.agg(["size", "sum"]).reset_index().assign(population=pop))
    left = pd.concat(left).groupby(level=0).sum(); print("persons, by OCC1950\n" + left.to_string())
    assert (left["read"] == left.drop(columns="read").sum(axis=1)).all()
    c = pd.concat(parts); c["code"] = c.code.astype(str)
    c = c.groupby(["YEAR", "system", "code", "population"]).n.sum().reset_index().rename(columns={"YEAR": "year"})
    c.to_csv(f"{OUT}/counts_extract.tsv", sep="\t", index=False)
    s = pd.concat(split).groupby(["population", "OCC", "OCCSOC"]).sum().reset_index()
    # OCC of 2000 has four digits in some extracts (the census code times ten): Dorn's file has three
    if s.OCC.max() > 999: s = s.assign(OCC=s.OCC // 10)
    s.columns = ["population", "occ", "soc", "persons", "weighted"]
    s.to_csv(f"{OUT}/pums_2000_extract.tsv", sep="\t", index=False)
    run = lambda *a: subprocess.run([sys.executable, *a], check=True)
    run(f"{HERE}/crosswalk.py", DORN, f"{OUT}/pums_2000_extract.tsv", PRINTED, OUT)
    run(f"{HERE}/churn.py", f"{OUT}/counts_extract.tsv", f"{OUT}/crosswalk_soc2.tsv", OUT, "extract")
