"""Where the misses against Figure 3 can come from. Nothing here changes the result: it only measures.

  python3 check_misses.py <Dorn folder> <out folder>        (after from_extract.py)

1. The 1990s bar with 2000 also coded through occ1990dd, the reading of "overlapping years" in the paper's footnote 2.
2. The moves of codes from 2000 on, left out one at a time, two personnel codes that could be moved too, and two pairs of moves.
3. The literal reading of who counts as a worker, and the two readings of the claim about 1990 to 2017.
"""
import sys, os, collections
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crosswalk as X
from churn import load, shares, churn, YEARS, BARS, PAPER
DORN, OUT = sys.argv[1:3]
c, w = load(f"{OUT}/counts_extract.tsv", f"{OUT}/crosswalk_soc2.tsv"); S = shares(c, w, "B", YEARS)
bar = lambda a, b: float(a.sub(b, fill_value=0).abs().sum())
bars = lambda s: " ".join(f"{v:.3f}" for v in churn(s))
print("bars  ", " ".join(BARS)); print("paper ", " ".join(f"{v:.3f}" for v in PAPER)); print("here  ", bars(S))

# 1. 2000 through occ1990dd
dd = {y: dict(X.dorn(y, DORN).values.tolist()) for y in (1990, 2000)}
q = pd.read_csv(f"{OUT}/pums_2000_extract.tsv", sep="\t", dtype=str, keep_default_na=False); q = q[~q.soc.str[:2].isin(["55", "99", "00", "0", ""])]
split = collections.defaultdict(collections.Counter)
for o, s, v in q[q.population == "main"][["occ", "soc", "weighted"]].values: split[dd[2000][int(o)]][X.soc2(s)] += float(v)
printed = collections.defaultdict(set)
for k, g in w[w.system == "occ1990"][["code", "soc2"]].values: printed[dd[1990].get(k)].add(g)
z = collections.Counter()
for o, v in q[q.population == "employed"][["occ", "weighted"]].values:
    d = dd[2000][int(o)]; k = {g: n for g, n in split[d].items() if g in printed[d]} or split[d]
    for g, n in k.items(): z[g] += float(v) * n / sum(k.values())
z = pd.Series(z); z /= z.sum()
print(f"\n1. 1990s bar with 2000 coded through occ1990dd too: {bar(z, S[1990]):.3f} (paper {PAPER[10]:.3f}, here {bar(S[2000], S[1990]):.3f})")

# 2. moves
def soc(moves, sup):
    out = S.copy()
    for y in (2000, 2010, 2019):
        d = c[(c.year == y) & (c.system == "soc") & (c.population == "employed")]
        g = d.n.groupby([moves.get(k, sup.get(k, k[:2])) for k in d.code]).sum(); out[y] = g / g.sum()
    return out.fillna(0)
print("\n2. bars of the 1990s, 2000s and 2010s, paper", " ".join(f"{v:.3f}" for v in PAPER[10:]))
def show(n, s): v = churn(s); print(f"   {n}: " + " ".join(f"{x:.3f}" for x in v[10:]) + f" | within 4 percent: {sum(abs(x / y - 1) <= .04 for x, y in zip(v, PAPER))} of 13")
show("as in the result", soc(X.MOVES, X.SUPERVISORS)); show("no move at all", soc({}, {})); show("without the supervisors", soc(X.MOVES, {}))
for g, ks in (("farm owners and managers", ("11901",)), ("personnel specialists", ("13107",)), ("transportation supervisors", ("5310",)), ("attendants, 2010 and 2019", ("532031", "536061")), ("market researchers", ("19302",)), ("computer operators", ("439011",)), ("personal care aides, 2018", ("311122",)), ("stock clerks, 2018", ("537065",))):
    show(f"without the move of {g}", soc({k: v for k, v in X.MOVES.items() if not k.startswith(ks)}, X.SUPERVISORS))
show("with 13-1141 and 13-1151, split off from the personnel code after 2000, moved like it", soc({**X.MOVES, "131141": "45", "131151": "45"}, X.SUPERVISORS))

print("   Two moves left out together, tried only after the result was seen, not adopted:")
for g, ks, sup in (("farm owners and managers, and personnel specialists", ("11901", "13107"), X.SUPERVISORS), ("food service and lodging managers, and personnel specialists", ("13107",), {})):
    show(f"without {g}", soc({k: v for k, v in X.MOVES.items() if not k.startswith(ks)}, sup))

# 3. the literal reading and the claim
L = shares(c, w, "B", YEARS, pop="literal"); print("\n3. everybody with an occupation in every year:", bars(L), "| within 4 percent:", sum(abs(x / y - 1) <= .04 for x, y in zip(churn(L), PAPER)), "of 13")
for n, x in (("paper", PAPER), ("literal reading", churn(L)), ("result", churn(S))):
    m = [sum(x[i:i + 3]) / 3 for i in range(11)]
    print(f"   {n}: rule of the plan, the last three bars below every earlier one: {max(x[10:]) < min(x[:10])} (highest of the three {max(x[10:]):.3f}, their average {m[-1]:.3f}, lowest earlier {min(x[:10]):.3f}); average of the last three the lowest of any three in a row: {m[-1] == min(m)} ({m[-1]:.3f}, next {sorted(m)[1]:.3f})")
