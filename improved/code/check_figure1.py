"""Compare the six groups of Figure 1 with the shares computed here, for each definition of who counts as a worker."""
import sys, os
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from churn import load, shares
c, w = load(sys.argv[1], sys.argv[2]); F = pd.read_csv(sys.argv[3], sep="\t", index_col=0); F.columns = F.columns.astype(int)
F = F[[y for y in F.columns if y in set(c.year)]]      # the extract has no sample of 2012 and 2022
G = {**{g: "Professional" for g in "11 13 15 17 19 21 23 25 27 29".split()}, **{g: "Services" for g in "31 33 35 37 39".split()}, "41": "Sales", "43": "Office", "45": "Farming", **{g: "Blue collar" for g in "47 49 51 53".split()}}
for s in "AB":
    for pop in ("main", "employed", "figure1"):
        sh = shares(c, w, s, list(F.columns), pop=pop); g = sh.groupby(sh.index.map(G)).sum().loc[F.index]
        d = (g - F[g.columns]); print(f"\nseries {s}, {pop}: mean absolute gap by year (share points)\n", (d.abs().mean() * 100).round(2).to_dict(), "all years", round(d.abs().stack().mean() * 100, 2))
        if len(sys.argv) > 4: print((d * 100).round(1).to_string())
