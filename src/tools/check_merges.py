"""Task 3.7a check: no claim and no cite lost when files are merged (see merge_entity_files.py).

For every row of src/ledgers/merges_3_7a.tsv, reads each donor file as it was at REF (default origin/main) and checks
that every cited line of every donor claim (and of the home file's own claims) is still cited, for the same book and chapter, somewhere in a
home file now. Also compares claim totals across all files touched (home + donors) at REF and now; a drop must
equal the number of claims folded into a surviving duplicate, listed in src/ledgers/merges_3_7a_folded.tsv.

  python -I src/tools/check_merges.py [REF]
Exit 1 on any lost cite.
"""
import csv, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
LED = os.path.join(ROOT, "src", "ledgers")
GROUP = re.compile(r"Book (\d+), Ch(\S+) ([L0-9,\- ]+)")


def at(ref, path):
    return subprocess.run(["git", "show", f"{ref}:{path}"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout


def cites(text):
    out = []
    for line in text.splitlines():
        if not line.startswith("- "):
            continue
        m = re.search(r"\(([^()]*)\)\s*$", line)
        if not m:
            continue
        for g in m.group(1).split("; "):
            gm = GROUP.match(g.strip())
            if not gm:
                continue
            for part in gm.group(3).replace(" ", "").split(","):
                a, _, b = part.lstrip("L").partition("-")
                out.append((int(gm.group(1)), gm.group(2), int(a), int(b or a), line))
    return out


def claims(text):
    return sum(1 for l in text.splitlines() if l.startswith("- "))


def main():
    ref = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
    rows = list(csv.DictReader(open(os.path.join(LED, "merges_3_7a.tsv"), encoding="utf-8"), delimiter="\t"))
    folded = 0
    fp = os.path.join(LED, "merges_3_7a_folded.tsv")
    if os.path.exists(fp):
        folded = sum(1 for _ in csv.DictReader(open(fp, encoding="utf-8"), delimiter="\t"))
    lost = 0; before = 0; after = 0; files = set()
    have = {}  # cites in every home file now; a claim may move on from its first home (e.g. into a sibling home)
    for h in {r["home"] for r in rows}:
        for b, ch, a, z, _ in cites(open(os.path.join(ROOT, h), encoding="utf-8").read()):
            have.setdefault((b, ch), []).append((a, z))
    for r in rows:
        home = r["home"]; donors = [d.strip() for d in r["donors"].split(",") if d.strip()]
        for d in donors + [home]:
            if d != home and os.path.exists(os.path.join(ROOT, d)):
                print("NOT REMOVED", d); lost += 1
            for b, ch, a, z, line in cites(at(ref, d)):
                if not all(any(p <= x <= q for p, q in have.get((b, ch), [])) for x in range(a, z + 1)):
                    print(f"LOST {d} -> {home}: Book {b}, Ch{ch} L{a}-{z} | {line[:100]}"); lost += 1
        for f in [home] + donors:
            if f not in files:
                files.add(f); before += claims(at(ref, f))
                after += claims(open(os.path.join(ROOT, f), encoding="utf-8").read()) if os.path.exists(os.path.join(ROOT, f)) else 0
    print(f"files {len(files)} claims before {before} after {after} folded {folded} lost cites {lost}")
    if before - after != folded:
        print(f"CLAIM COUNT MISMATCH: {before - after} fewer claims but {folded} recorded as folded"); lost += 1
    sys.exit(1 if lost else 0)


if __name__ == "__main__":
    main()
