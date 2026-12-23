"""Test of the extract chain on made-up files with a known answer. Prints passed or failed only (no number of a made-up file).

  python3 run_test.py <Dorn folder> <printed_crosswalk.tsv>
"""
import sys, os, subprocess, tempfile
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); CODE = os.path.join(HERE, "..", "code"); sys.path.insert(0, CODE)
import churn as C
from crosswalk import soc2, dorn
DORN, PRINTED = sys.argv[1:3]; res = []
ok = lambda n, t: res.append(f"{'passed' if t else 'FAILED'}  {n}")

# 1. the paper's worked example: 100 occupations, half at 0.5 percent and half at 1.5, and the shares flip: churn is 1 ... in
#    the paper's own words; the sum of absolute changes of its example is 100 x 1 point = 1
a = pd.Series([.005] * 50 + [.015] * 50); ok("worked example of the paper gives a churn of 1", abs(C.churn(pd.DataFrame({0: a, 1: a[::-1].values}))[0] - 1) < 1e-12)
ok("equal shares give a churn of 0", C.churn(pd.DataFrame({0: a, 1: a}))[0] == 0)

# 1b. the groups printed for the attendants of 1990 (code 463) are those of the two SOC codes behind it, 39-6030 and 53-6051, and
#     the codes the attendants have from 2010 on stay with them
pr = pd.read_csv(PRINTED, sep="\t", dtype={"soc3": str}); pr = set(pr[(pr.table == "B") & (pr.year == 1990) & (pr.code == 463)].soc3.str[:2])
ok("transportation attendants are in the groups the authors print", {soc2("396030"), soc2("536051")} == pr and soc2("532031") == soc2("536061") == soc2("396030"))

# 2. a made-up extract
r = np.random.default_rng(1); x = pd.read_csv(PRINTED, sep="\t", dtype={"soc3": str}); x = x[x.table == "B"]
codes = {y: sorted(set(x[x.year == y].code)) for y in (1950, 1960, 1970, 1980, 1990)}
o2000 = dorn(2000, DORN).code.values; socs = [f"{g}{r.integers(1000, 9999)}" for g in "11 13 15 17 19 21 23 25 27 29 31 33 35 37 39 41 43 45 47 49 51 53".split() for _ in range(12)] + ["119011", "439011", "531000", "119051", "131070"]
soc_of = {o: s for o, s in zip(o2000, r.permutation(np.resize(socs, len(o2000))))}
rows = []
for y in C.YEARS:
    n = 6000; o50 = r.choice(codes[1950], n, p=(lambda p: p / p.sum())(r.gamma(.7, size=len(codes[1950]))))
    if y in codes and y >= 1960: occ = r.choice(codes[y], n, p=(lambda p: p / p.sum())(r.gamma(.7, size=len(codes[y]))))
    elif y >= 2000: occ = r.choice(o2000, n, p=(lambda p: p / p.sum())(r.gamma(.7, size=len(o2000))))
    else: occ = np.zeros(n, int)
    d = pd.DataFrame(dict(YEAR=y, SAMPLE=1, PERWT=r.integers(1, 300, n), AGE=r.integers(10, 90, n), GQ=r.choice([1, 2, 3, 4], n), EMPSTAT=r.integers(1, 4, n), OCC=occ, OCC1950=o50))
    if y < 1910 or y == 1920: d["EMPSTAT"] = 0
    d["OCCSOC"] = [soc_of[o] for o in occ] if y >= 2000 else ""
    bad = d.sample(400, random_state=y).copy(); bad["OCC1950"] = 595; bad["OCC"] = {1960: 555, 1970: 580, 1980: 905, 1990: 903}.get(y, 0); bad["OCCSOC"] = "551010" if y >= 2000 else ""
    na = d.sample(400, random_state=y + 1).copy(); na["OCC1950"] = 999; na["OCC"] = {1960: 990}.get(y, 0); na["OCCSOC"] = "0" if y >= 2000 else ""
    rows += [d, bad, na]
E_ = pd.concat(rows, ignore_index=True).sample(frac=1, random_state=3)
T = tempfile.mkdtemp(); f = f"{T}/made_up_for_execution_only.csv"; E_.to_csv(f, index=False)
p = subprocess.run([sys.executable, f"{CODE}/from_extract.py", f, DORN, PRINTED, T], capture_output=True, text=True)
ok("the one command runs from the extract to Figure 3", p.returncode == 0)
if p.returncode: print(p.stderr[-2000:])

# 3. the same bars worked out person by person, without the code under test (own loop, own split)
got = pd.read_csv(f"{T}/churn_extract.tsv", sep="\t")
K = E_[(E_.AGE.between(18, 64)) & (E_.GQ != 3) & (E_.OCC1950 != 595) & (E_.OCC1950 != 999)]
K = K[(K.YEAR < 1940) | (K.EMPSTAT == 1)]
k2 = E_[(E_.YEAR == 2000) & E_.AGE.between(18, 64) & (E_.GQ != 3) & (E_.OCC > 0) & (E_.OCCSOC != "551010")]
d2 = dict(dorn(2000, DORN).values.tolist()); split = {}
for o, s, w in zip(k2.OCC, k2.OCCSOC, k2.PERWT):
    t = split.setdefault(d2[o], {}); t[soc2(s)] = t.get(soc2(s), 0) + w
allowed = {(y, c): sorted({s[:2] for s in g}) for (y, c), g in x.groupby(["year", "code"]).soc3}
dd = {y: dict(dorn(y, DORN).values.tolist()) for y in (1950, 1960, 1970, 1980, 1990)}
def person(y, series, r):
    if series == "B" and y >= 2000: return {soc2(r.OCCSOC, True): 1}
    s, c = (y, r.OCC) if series == "B" and y >= 1960 else (1950, r.OCC1950)
    al = allowed[s, c]
    if len(al) == 1: return {al[0]: 1}
    t = {g: v for g, v in split.get(dd[s].get(c), {}).items() if g in al}
    return {g: v / sum(t.values()) for g, v in t.items()} if t else {g: 1 / len(al) for g in al}
for series in "BA":
    S = {}
    for y, g in K.groupby("YEAR"):
        t = {}
        for r_ in g.itertuples():
            for q, v in person(y, series, r_).items(): t[q] = t.get(q, 0) + v * r_.PERWT
        z = sum(t.values()); S[y] = {q: v / z for q, v in t.items()}
    ys = sorted(S); want = [sum(abs(S[b].get(q, 0) - S[a].get(q, 0)) for q in set(S[a]) | set(S[b])) for a, b in zip(ys, ys[1:])]
    ok(f"series {series}: 13 bars equal to a person-by-person count", np.allclose(got[series], want, atol=2e-4))
# 3b. a real extract is sorted by year, so a piece can hold early years only, or one year only
T2 = tempfile.mkdtemp(); f2 = f"{T2}/made_up_for_execution_only.csv"; E_.sort_values("YEAR", kind="stable").to_csv(f2, index=False)
p = subprocess.run([sys.executable, f"{CODE}/from_extract.py", f2, DORN, PRINTED, T2, "3000"], capture_output=True, text=True)
ok("a file sorted by year and read in small pieces gives the same bars", p.returncode == 0 and np.allclose(pd.read_csv(f"{T2}/churn_extract.tsv", sep="\t")[["A", "B"]], got[["A", "B"]], atol=1e-9))
# 4. persons who must be left out change nothing when they are taken out of the file
E_[E_.AGE.between(18, 64) & (E_.GQ != 3) & (E_.OCC1950 != 595) & (E_.OCC1950 != 999)].to_csv(f, index=False)
subprocess.run([sys.executable, f"{CODE}/from_extract.py", f, DORN, PRINTED, T], capture_output=True)
ok("persons outside the restriction do not count", pd.read_csv(f"{T}/churn_extract.tsv", sep="\t").equals(got))
open(f"{HERE}/RESULT.txt", "w").write("\n".join(res) + "\n"); print("\n".join(res))
