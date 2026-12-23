"""Read the occupation tables printed in the authors' data appendix and match each printed title to its code.

  python3 -I printed_crosswalk.py <appendix.pdf> <occ1950_titles.tsv> <folder with the IPUMS lists occ1960.html ...> <out folder>

Out: printed_crosswalk.tsv   table (A = pages 10-14, occ1950 only; B = pages 16-43, five code systems), year, soc3, code, title as printed
     printed_unmatched.tsv   printed titles with no code found, and codes with no printed title
     occ_lists.tsv           year, code, title (the IPUMS lists)
"""
import sys, re, html, csv, collections, difflib
import fitz
PDF, LAB, LISTS, OUT = sys.argv[1:5]


def norm(s):
    s = s.lower().replace("&", "and").replace("-", " ")
    s = re.sub(r"\bn\.?\s?e\.?\s?c\.?", "nec", s); s = re.sub(r"\bn\.?s\.?(?=\W|$)", "ns", s)
    return " ".join(re.findall(r"[a-z0-9]+", s))


def ipums_list(f):
    s = open(f, errors="replace").read()
    rows = re.findall(r"(?s)<tr[^>]*>(.*?)</tr>", s); out = []
    for r in rows:
        c = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip() for x in re.findall(r"(?s)<t[dh][^>]*>(.*?)</t[dh]>", r)]
        if len(c) >= 2 and re.fullmatch(r"\d{3}", c[0]) and c[1]: out.append((int(c[0]), c[1]))
    return out


lists = {1950: [(int(r["code"]), r["title"]) for r in csv.DictReader(open(LAB), delimiter="\t")]}
for y in (1960, 1970, 1980, 1990): lists[y] = ipums_list(f"{LISTS}/occ{y}.html")

# Two titles of 1990 that the matching cannot settle: a title with a semicolon inside, which the split on ";" cuts in two,
# and a code of the 1990 census that the IPUMS list leaves out (389, the same title and number as in 1980).
ALIAS = {(1990, "supervisors"): 307, (1990, "distribution scheduling and adjusting clerks"): 307,
         (1990, "administrative support occupations nec"): 389}
if not any(c == 389 for c, _ in lists[1990]): lists[1990].append((389, "Administrative support occupations, n.e.c."))

cells = []          # table, soc3, year, text
d = fitz.open(PDF)
for table, pages in (("A", range(9, 14)), ("B", range(15, 43))):
    last = None
    for p in pages:
        for t in d[p].find_tables().tables:
            for r in t.extract():
                r = [(c or "").replace("\n", " ").strip() for c in r]
                if r[0] == "SOC3": continue
                years = [1950] if table == "A" else [1950, 1960, 1970, 1980, 1990]
                txt = r[2:2 + len(years)]
                if r[0] and re.match(r"^\d\d[\dZ]$", r[0]): last = [table, r[0], dict(zip(years, txt))]; cells.append(last)
                elif last and not r[0]:                    # a cell that runs over the page
                    for y, x in zip(years, txt): last[2][y] = (last[2][y] + " " + x).strip()
                else: sys.exit(f"page {p+1}: row not understood {r}")

rows, bad = [], []
for y in lists:
    look = collections.defaultdict(list)
    for c, t in lists[y]: look[norm(t)].append(c)
    keys = list(look)
    for table, soc3, by in cells:
        if y not in by or by[y].strip().upper() in ("", "N/A", "NAN"): continue
        for title in [x.strip() for x in by[y].split(";") if x.strip()]:
            n = norm(title); hit = look.get(n)
            if (y, n) in ALIAS: hit = [ALIAS[y, n]]
            if not hit:
                m = difflib.get_close_matches(n, keys, 1, 0.88); hit = look[m[0]] if m else None
            if hit:
                for c in hit: rows.append((table, y, soc3, c, title))
            else: bad.append((table, y, soc3, "printed title, no code", title))
    for table in ("A", "B"):
        if table == "A" and y != 1950: continue
        seen = {r[3] for r in rows if r[0] == table and r[1] == y}
        bad += [(table, y, "", f"code {c} not printed", t) for c, t in lists[y] if c not in seen]
w = lambda f, h, R: csv.writer(open(f"{OUT}/{f}", "w", newline=""), delimiter="\t", lineterminator="\n").writerows([h] + R)
w("printed_crosswalk.tsv", ["table", "year", "soc3", "code", "title"], sorted(set(rows)))
w("printed_unmatched.tsv", ["table", "year", "soc3", "what", "title"], bad)
w("occ_lists.tsv", ["year", "code", "title"], [(y, c, t) for y in lists for c, t in lists[y]])
print("cells", len(cells), {t: len({c[1] for c in cells if c[0] == t}) for t in "AB"}, "rows", len(set(rows)), "unmatched titles", sum("no code" in b[3] for b in bad), "codes not printed", sum("not printed" in b[3] for b in bad))
print({y: len(v) for y, v in lists.items()})
