"""Task 3.7a: merge duplicate entity files into one home file, or fold an entity file into a foundation section.

Spec: src/ledgers/merges_3_7a.tsv, columns  mode  home  donors  section  before
  mode entity : donors (comma-separated, relative to the project root) are merged into home. The header's
                "Also called" and "See also" lists are unioned, "First appears" takes the earliest chapter, and each
                donor section is appended to the home section of the same heading (or added as a new section).
  mode fold   : each donor is folded into the foundation file `home` under `## section`. If that section does not
                exist it is created just before `## before`. Donor Overview claims go straight into the section;
                other donor sections become `### <heading>` subsections at its end.
Claims whose text (normalised) already occurs in the home file are not repeated; their cites are added to the
surviving claim, so no cite is lost. Donor files are deleted. Run `check_merges.py` afterwards.

  python -I src/tools/merge_entity_files.py [--dry]
"""
import csv, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
SPEC = os.path.join(ROOT, "src", "ledgers", "merges_3_7a.tsv")
IDX = json.load(open(os.path.join(HERE, "chapter_index.json"), encoding="utf-8"))["entries"]
SEQ = {(e["book"], e["id"]): e["seq"] for e in IDX}
CITE = re.compile(r"\s*\(((?:Book \d+, Ch[^;()]+?)(?:; Book \d+, Ch[^;()]+?)*)\)\s*$")


def read(path):
    return open(os.path.join(ROOT, path), encoding="utf-8-sig").read().splitlines()


def parse(lines):
    """-> title, meta lines ('>' lines), sections [[heading, [lines]]] (heading '' = preamble)."""
    title = lines[0][2:].strip(); meta = []; secs = [["", []]]; i = 1
    while i < len(lines) and lines[i].startswith(">"):
        meta.append(lines[i]); i += 1
    for l in lines[i:]:
        if l.startswith("## "):
            secs.append([l[3:].strip(), []])
        else:
            secs[-1][1].append(l)
    return title, meta, secs


def split_claim(line):
    m = CITE.search(line)
    return (line[:m.start()], m.group(1)) if m else (line, "")


def norm_text(s):
    s = re.sub(r"^- (\{\w+\} )?", "", s).lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def meta_field(meta, name):
    for l in meta:
        m = re.search(name + r": ([^|]*)", l)
        if m:
            return m.group(1).strip()
    return ""


def set_field(meta, name, value):
    out = []
    for l in meta:
        if re.search(name + r":", l):
            l = re.sub(name + r": [^|]*", name + ": " + value + (" " if "|" in l.split(name + ":")[1] else ""), l)
            l = l.replace("  |", " |")
        out.append(l)
    return out


def items(s):
    return [x.strip() for x in s.split(";" if ";" in s or "," not in s else ",") if x.strip()]


def first_seq(s):
    m = re.search(r"(?:Book (\d+), )?Ch(\S+)", s)
    if not m:
        return 10 ** 9
    if m.group(1):
        return SEQ.get((int(m.group(1)), m.group(2)), 10 ** 9)
    return min([v for (b, i), v in SEQ.items() if i == m.group(2)] or [10 ** 9])


def key(name):
    return re.sub(r"[^a-z0-9]+", " ", re.sub(r"\(.*?\)", "", name.lower())).strip()


def add_claims(target, claims, home_index):
    """Append donor claim lines to list `target`; exact text duplicates merge their cites into the existing line."""
    added = 0; folded = []
    for c in claims:
        if not c.startswith("- "):
            continue
        body, cites = split_claim(c); k = norm_text(body)
        if k in home_index:
            lst, pos = home_index[k]
            hb, hc = split_claim(lst[pos])
            new = [g for g in cites.split("; ") if g and g not in hc.split("; ")]
            if new:
                lst[pos] = hb + " (" + "; ".join(hc.split("; ") + new) + ")"
            folded.append(c)
            continue
        target.append(c); home_index[k] = (target, len(target) - 1); added += 1
    return added, folded


def index_of(secs):
    idx = {}
    for _, ls in secs:
        for i, l in enumerate(ls):
            if l.startswith("- "):
                idx[norm_text(split_claim(l)[0])] = (ls, i)
    return idx


def tidy(ls):
    while ls and not ls[-1].strip():
        ls.pop()
    return ls


def render(title, meta, secs, blank):
    out = ["# " + title] + meta
    for i, (h, ls) in enumerate(secs):
        ls = tidy(list(ls))
        if h:
            out.append("## " + h)
        out += ls
        if blank and i < len(secs) - 1 and (h or ls):
            out.append("")
    return "\n".join(tidy(out)) + "\n"


def style(lines):
    return any(not lines[i - 1].strip() for i in range(1, len(lines)) if lines[i].startswith("## "))


def merge_entity(home, donors, log):
    lines = read(home); title, meta, secs = parse(lines); hidx = index_of(secs)
    names = {key(title)}
    also = items(meta_field(meta, "Also called")); see = items(meta_field(meta, "See also"))
    first = meta_field(meta, "First appears")
    for d in donors:
        dt, dm, ds = parse(read(d)); names.add(key(dt))
        also += [dt] + items(meta_field(dm, "Also called")); see += items(meta_field(dm, "See also"))
        f = meta_field(dm, "First appears")
        if f and first_seq(f) < first_seq(first):
            first = f
        for h, ls in ds:
            if not h:
                continue
            tgt = next((s for s in secs if s[0].lower() == h.lower()), None)
            if tgt is None:
                tgt = [h, []]; secs.append(tgt)
            else:
                tidy(tgt[1])
            n, folded = add_claims(tgt[1], ls, hidx)
            log.append(f"{d}\t{home}\t## {h}\tmoved {n}\tfolded {len(folded)}")
    stems = {key(os.path.basename(p)[:-3].replace("_", " ")) for p in donors}
    seen = set(); also2 = []
    for a in also:
        k = key(a)
        if k and k not in seen and k != key(title):
            seen.add(k); also2.append(a)
    seen = set(); see2 = []
    for s in see:
        k = key(re.sub(r"\(Entities/.*?\)", "", s))
        if k and k not in seen and k not in names and k not in stems:
            seen.add(k); see2.append(re.sub(r"\s*\(Entities/[^)]*\)", "", s))
    meta = set_field(meta, "Also called", "; ".join(also2))
    meta = set_field(meta, "First appears", first)
    meta = set_field(meta, "See also", ", ".join(see2))
    return render(title, meta, secs, style(lines))


def fold(home, donors, section, before, log):
    lines = read(home); title, meta, secs = parse(lines); hidx = index_of(secs)
    tgt = next((s for s in secs if s[0] == section), None)
    if tgt is None:
        tgt = [section, []]
        pos = next((i for i, s in enumerate(secs) if s[0] == before), len(secs))
        secs.insert(pos, tgt)
    tidy(tgt[1])
    for d in donors:
        dt, dm, ds = parse(read(d))
        for h, ls in ds:
            if not h:
                continue
            if h.lower() != "overview":
                tgt[1].append("### " + (h if dt.lower() in h.lower() else f"{dt}: {h}"))
            n, folded = add_claims(tgt[1], ls, hidx)
            if h.lower() != "overview" and n == 0:
                tgt[1].pop()
            log.append(f"{d}\t{home}\t## {section} / {h}\tmoved {n}\tfolded {len(folded)}")
    return render(title, meta, secs, style(lines))


def main():
    dry = "--dry" in sys.argv; log = []
    rows = list(csv.DictReader(open(SPEC, encoding="utf-8"), delimiter="\t"))
    for r in rows:
        donors = [d.strip() for d in r["donors"].split(",") if d.strip()]
        if not all(os.path.exists(os.path.join(ROOT, d)) for d in donors):
            print("skip (already merged):", r["home"]); continue
        text = merge_entity(r["home"], donors, log) if r["mode"] == "entity" else fold(r["home"], donors, r["section"], r["before"], log)
        if not dry:
            open(os.path.join(ROOT, r["home"]), "w", encoding="utf-8", newline="\n").write(text)
            for d in donors:
                os.remove(os.path.join(ROOT, d))
    print("\n".join(log))


if __name__ == "__main__":
    main()
