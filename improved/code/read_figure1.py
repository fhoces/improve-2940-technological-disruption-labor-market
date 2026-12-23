"""Read the six lines of Figure 1 (page 9 of the paper's PDF) from the vector drawing, at the census years.

  python3 -I read_figure1.py <paper.pdf> <out file>
Each line is drawn as a thin filled band; the value is the middle of the band at the year. Precision about 0.002.
"""
import sys, fitz
p = fitz.open(sys.argv[1])[8]
X = lambda x: 1880 + (x - 131.995) / (358.335 - 131.995) * 140
Y = lambda y: (282.055 - y) / (282.055 - 107.58) * 0.5
NAMES = {(0.02, 0.3, 0.48): "?a", (0.07, 0.46, 0.74): "?b"}
YEARS = [1880, 1900, 1910, 1920, 1930, 1940, 1950, 1960, 1970, 1980, 1990, 2000, 2010, 2012, 2019, 2022]
out = []
for q in p.get_drawings():
    if len(q["items"]) < 90: continue
    seg = []
    for i in q["items"]:
        if i[0] == "l": seg.append((i[1], i[2]))
        elif i[0] == "c":                                   # curve: cut in eight straight pieces
            P = i[1:5]; prev = P[0]
            for k in range(1, 9):
                t = k / 8; c = [(1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3]
                pt = fitz.Point(sum(a * b.x for a, b in zip(c, P)), sum(a * b.y for a, b in zip(c, P))); seg.append((prev, pt)); prev = pt
    v = {}
    for y in YEARS:
        x = min(max(131.995 + (y - 1880) / 140 * (358.335 - 131.995), q["rect"].x0 + .35), q["rect"].x1 - .35)
        ys = [a.y + (b.y - a.y) * (x - a.x) / (b.x - a.x) for a, b in seg if a.x != b.x and min(a.x, b.x) <= x <= max(a.x, b.x)]
        v[y] = Y((min(ys) + max(ys)) / 2) if ys else float("nan")
    out.append((tuple(round(z, 2) for z in q["fill"]), v))
# the groups, told apart by their values in 1880 and 2022
def who(v):
    if v[1880] > .4 and v[2022] < .03: return "Farming"
    if v[1880] > .33: return "Blue collar"
    if v[2022] > .35: return "Professional"
    return None
rest = [v for _, v in out if who(v) is None]; rest.sort(key=lambda v: v[1880])      # office lowest in 1880, then sales, then services
name = {id(v): n for v, n in zip(rest, ("Office", "Sales", "Services"))}
with open(sys.argv[2], "w") as f:
    f.write("group\t" + "\t".join(map(str, YEARS)) + "\n")
    for _, v in out: f.write((who(v) or name[id(v)]) + "\t" + "\t".join(f"{v[y]:.4f}" for y in YEARS) + "\n")
print(open(sys.argv[2]).read())
