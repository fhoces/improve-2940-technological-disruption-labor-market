"""Numbers the paper prints in its text against the shares computed here, and the reading of the claim about 1990 to 2017."""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from churn import load, shares, churn, PAPER, YEARS, BARS
c, w = load(sys.argv[1], sys.argv[2])
A, B = (shares(c, w, s, YEARS) * 100 for s in "AB")
blue = ["47", "49", "51", "53"]; prof = "11 13 15 17 19 21 23 25 27 29".split()
rows = [("farming 1880", "more than 40", A[1880]["45"]), ("farming 1970", "about 3", A[1970]["45"]),
        ("farming, fall 1880 to 1900 (points)", "nearly 8", A[1880]["45"] - A[1900]["45"]),
        ("farming, fall 1940 to 1970 (points)", "more than 13", A[1940]["45"] - A[1970]["45"]),
        ("blue-collar 1880", "about 40", A[1880][blue].sum()), ("blue-collar 2010", "20", A[2010][blue].sum()),
        ("transportation 1940 (series B)", "15", B[1940]["53"]), ("transportation 1970 (series B)", "8", B[1970]["53"]),
        ("professional 1880", "less than 10", A[1880][prof].sum())]
for n, p, v in rows: print(f"{n}\tpaper {p}\there {v:.1f}")
b = churn(shares(c, w, "B", YEARS))
print("groups in series B:", len(B), list(B.index))
for name, x in (("paper (drawn bars)", PAPER), ("here, series B", b)):
    m = [sum(x[i:i + 3]) / 3 for i in range(len(x) - 2)]
    print(name, "| mean of each three bars in a row:", [round(v, 3) for v in m], "| last (1990s to 2010s) is the lowest:", m[-1] == min(m),
          "| each earlier single bar above that mean:", all(v > m[-1] for v in x[:-3]), "| three bars after 1990 vs lowest earlier:", [round(v, 3) for v in x[-3:]], round(min(x[:-3]), 3))
