"""Build the crosswalks to two-digit SOC groups.

  python3 crosswalk.py <folder with Dorn's files> <counts of the 2000 census file> <printed_crosswalk.tsv> <out folder>

  occ1950, occ1960, occ1970, occ1980, occ1990 -> occ1990dd (Dorn's files) -> SOC (the 2000 census file, where every worker has
  both codes). When a code goes to more than one group, the split is the share of workers of 2000 (the authors' third to fifth
  steps, data appendix pages 7 and 8). The split is kept inside the groups the authors print for that code (their tables,
  appendix pages 9 to 13 and 15 to 42), so it follows their choices, the moves of supervisors included.

Out: crosswalk_soc2.tsv (system, code, soc2, weight, source); crosswalk_check.txt (our groups against the printed ones)
"""
import sys, re, collections
import pandas as pd

# Groups of the SOC codes from 2000 on (the authors' "occsoc_dso" is printed only through its result). First two digits, except:
# Each move below is read off the authors' printed table: the group they print for the codes that the 2000 sample ties to it.
# The comment gives the printed group and the code that shows it. A code that a later edition of the classification puts in
# another group stays with the code it comes from.
MOVES = {
    "119011": "45", "119012": "45", "119013": "45", "11901X": "45",   # farm owners and managers: appendix page 7, step 5
    "193020": "13", "193021": "13",                                  # market researchers: 131 (1990 code 166)
    # transportation attendants: 1990 code 463 is printed under 396 and 536, which is 39-6030 and 53-6051 (inspectors) left where
    # their first two digits put them. From 2010 the attendants are 53-2031 and 53-6061: held in 39 with the code they come from.
    "532031": "39", "536061": "39",
    "394031": "11",                                                  # funeral directors: 119 (1990 code 19)
    "439011": "15",                                                  # computer operators: 151 (1990 code 308)
    "432099": "27",                                                  # other communications operators: 274 (1990 code 353)
    "475040": "53", "475041": "53", "475042": "53", "475043": "53",  # mining machine operators: 537 (1990 code 616)
    "131070": "45", "13107X": "45", "131071": "45", "131075": "45",  # personnel specialists: 451 (1990 code 27), as printed
    "531000": "39",                                                  # supervisors in transportation: 391 (1990 code 803)
    "311122": "39",                                                  # personal care aides, SOC 2018: 399 (1990 code 447)
    "537065": "43",                                                  # stock clerks, SOC 2018: 435 (1990 code 365)
}
# "whenever possible we reallocate supervisory roles out of 11": the second manual change (appendix page 14). It is not in
# the 2000 split (the 1990 code 22 is printed under 11 and 13 only), and it is printed for 1970 (230, 233) and 1990 (17, 21).
SUPERVISORS = {"119051": "35", "119081": "35"}
SALES_MANAGERS = {"112022": "41"}                # can be told apart only in the ACS from 2018 on: a variant, not the default


def soc2(s, supervisors=False, sales=False, moves=True):
    s = re.sub(r"[^0-9X]", "", str(s).upper().replace("Y", "X"))
    if moves and s in MOVES: return MOVES[s]
    if supervisors and s in SUPERVISORS: return SUPERVISORS[s]
    if sales and s in SALES_MANAGERS: return SALES_MANAGERS[s]
    return s[:2]


def dorn(y, folder):
    d = pd.read_stata(f"{folder}/x-occ{y}_occ1990dd/occ{y}_occ1990dd.dta")
    d = d.astype(float).astype(int); d.columns = ["code", "dd"]
    return d


if __name__ == "__main__":
    DORN, C2000, PRINTED, OUT = sys.argv[1:5]
    dorn_ = lambda y: dorn(y, DORN)
    p = pd.read_csv(C2000, sep="\t", dtype=str); p = p[p.population == "main"]
    p["n"] = p.weighted.astype(float); p["code"] = p.occ.astype(int)
    p["soc2"] = [soc2(s) for s in p.soc]
    p = p[~p.soc2.isin(["55", "99", "00"])]
    m = p.merge(dorn_(2000), on="code", how="left")
    lost = m[m.dd.isna() | (m.dd == 999)]
    ros = m[m.dd.notna() & (m.dd != 999)].groupby(["dd", "soc2"]).n.sum()
    ros = {int(d): (g.droplevel(0) / g.sum()).to_dict() for d, g in ros.groupby(level=0)}
    x = pd.read_csv(PRINTED, sep="\t", dtype={"soc3": str}); x["s2"] = x.soc3.str[:2]
    rows, log = [], [f"2000 codes with no occ1990dd: {sorted(lost.code.unique())}, share of workers {lost.n.sum() / m.n.sum():.4f}"]
    tot = collections.Counter()
    for y in (1950, 1960, 1970, 1980, 1990):
        dd = dict(dorn_(y).values.tolist()); pr = x[(x.table == "B") & (x.year == y)].groupby("code").s2.apply(lambda s: sorted(set(s)))
        ti = x[x.year == y].drop_duplicates("code").set_index("code").title
        for c, groups in pr.items():
            r = ros.get(dd.get(c), {}); ours = {k for k, v in r.items()}
            k = {g: r[g] for g in groups if g in r}
            if len(groups) == 1: w, src = {groups[0]: 1.0}, "printed"
            elif k: w, src = {g: v / sum(k.values()) for g, v in k.items()}, "printed groups, 2000 split"
            else: w, src = {g: 1 / len(groups) for g in groups}, "printed groups, equal split"
            tot[y, "same" if ours == set(groups) else "different"] += 1
            if ours != set(groups):
                log.append(f"occ{y} {c} {ti[c]}: printed {groups}, ours {({g: round(v, 3) for g, v in sorted(r.items())})} (occ1990dd {dd.get(c)})")
            if src.endswith("equal split"): log.append(f"   equal split: occ{y} {c}")
            rows += [(f"occ{y}", c, g, v, src) for g, v in w.items()]
            rows += [(f"occ{y}_raw", c, g, v, "Dorn and 2000 only") for g, v in r.items()]
    pd.DataFrame(rows, columns=["system", "code", "soc2", "weight", "source"]).to_csv(f"{OUT}/crosswalk_soc2.tsv", sep="\t", index=False)
    log.insert(1, "codes whose set of two-digit groups is the same as printed: " + ", ".join(f"{y}: {tot[y, 'same']} of {tot[y, 'same'] + tot[y, 'different']}" for y in (1950, 1960, 1970, 1980, 1990)))
    open(f"{OUT}/crosswalk_check.txt", "w").write("\n".join(log) + "\n"); print("\n".join(log[:2]))
