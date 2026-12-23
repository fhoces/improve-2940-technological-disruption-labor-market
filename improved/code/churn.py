"""Shares of employment by two-digit group and churn by decade, from a table of counts.

  python3 churn.py <counts.tsv> <crosswalk_soc2.tsv> <out folder> <name>

Series (the authors describe both; data appendix pages 7 and 14, paper footnote 2):
  B  occ1950 to 1950, the census's own codes through occ1990dd for 1960 to 1990, SOC from 2000    (the default: Figure 3's note)
  A  occ1950 in every year                                                                       (appendix, "Figures 1 and 3")
Churn between two years = sum over groups of the absolute change of the share (paper, section 2).
"""
import sys, os
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crosswalk import soc2

YEARS = [1880, 1900, 1910, 1920, 1930, 1940, 1950, 1960, 1970, 1980, 1990, 2000, 2010, 2019]
BARS = ["1880-1900", "1900s", "1910s", "1920s", "1930s", "1940s", "1950s", "1960s", "1970s", "1980s", "1990s", "2000s", "2010s"]
# Bar heights read from the vector drawing of Figure 3 (page 12 of the paper's PDF): the axis has 0 at y = 444.775 and 0.25 at 289.17.
TOPS = [332.50, 378.12, 365.72, 350.85, 358.78, 313.16, 346.14, 321.09, 355.31, 352.21, 375.02, 370.43, 384.81]
PAPER = [(444.775 - t) / (444.775 - 289.17) * 0.25 for t in TOPS]


def system(series, y):
    if series.startswith("A") or y <= 1950: return "occ1950"
    return f"occ{y}" if y <= 1990 else "soc"


def shares(c, w, series, years, pop="figure1", raw=False, supervisors=True, sales=False, moves=True):
    out = {}
    for y in years:
        s = system(series, y); d = c[(c.year == y) & (c.system == s)]
        have = set(d.population); p = pop
        # figure1: who counts as a worker, as Figure 1 of the paper shows it: everybody with an occupation to 1930, the employed
        # from 1940 (see check_figure1.py). literal: everybody with an occupation in every year, the words of the figure's note.
        if pop == "figure1": p = "main" if y <= 1930 else "employed"
        if pop == "literal": p = "main"
        assert not (pop == "figure1" and y >= 1940 and "employed" not in have), f"no counts of the employed in {y}"
        if p not in have: p = "main"                      # 1880, 1900 and 1920 do not record who is employed
        d = d[d.population == p]
        if d.empty: continue
        if s == "soc":
            g = d.n.groupby([soc2(k, supervisors, sales, moves) for k in d.code]).sum()
        else:
            m = d.assign(code=d.code.astype(int)).merge(w[w.system == s + ("_raw" if raw else "")], on="code", how="left")
            miss = m[m.soc2.isna()].n.sum() / d.n.sum()
            assert miss < 0.002, (y, s, miss, m[m.soc2.isna()].code.tolist()[:9])
            g = (m.n * m.weight).groupby(m.soc2.astype(str)).sum()
        out[y] = g / g.sum()
    return pd.DataFrame(out).fillna(0).sort_index()


def churn(sh): return [float((sh[b] - sh[a]).abs().sum()) for a, b in zip(sh.columns[:-1], sh.columns[1:])]


def load(counts, cross):
    return pd.read_csv(counts, sep="\t", dtype={"code": str}), pd.read_csv(cross, sep="\t", dtype={"soc2": str})


if __name__ == "__main__":
    c, w = load(sys.argv[1], sys.argv[2]); out, name = sys.argv[3], sys.argv[4]
    V = {"B": dict(series="B"), "A": dict(series="A")}
    if name == "variants":
        V.update({"B literal": dict(series="B", pop="literal"), "A literal": dict(series="A", pop="literal"),
                  "B, supervisors not moved from 2000": dict(series="B", supervisors=False),
                  "B, sales managers moved in 2019": dict(series="B", sales=True),
                  "B, printed groups not used": dict(series="B", raw=True)})
    T = pd.DataFrame({"bar": BARS, "paper": PAPER})
    for k, a in V.items():
        s = shares(c, w, years=YEARS, **a); T[k] = churn(s)
        if k in "AB" and name != "variants": s.round(5).to_csv(f"{out}/shares_{name}_{k}.tsv", sep="\t")
    T.round(4).to_csv(f"{out}/churn_{name}.tsv", sep="\t", index=False)
    print(T.round(4).to_string())
    for k in V: print(f"{k}: within 4 percent {sum(abs(a / b - 1) <= 0.04 for a, b in zip(T[k], T.paper))} of 13; ratios", [round(a / b, 3) for a, b in zip(T[k], T.paper)])
