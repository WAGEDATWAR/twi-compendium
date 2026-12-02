"""Lint Phase 3 entry files (see ENTRY_FORMAT.md).

Every bullet ("- ...") in an entry file is a claim and must end with a cite group:
    (Book N, Ch<id> Lnn[-mm][,Lnn...][; Book M, Ch<id> Lnn])
Errors (exit 1): bullet without cite, unknown chapter, line outside the file, bad {kind} tag.
Warnings: number, "quoted phrase" or [Bracket Term] in the claim not found within +-WIN lines of its cites.
  A number also counts as found when the text spells it out ("five hundred and thirty six", "eight point two",
  "one hundred and fifty-eighth"); a bracket term also counts as found against a bracketed term in the window that
  is its singular/plural ([Witches]/[Witch], [Councilwoman]/[Councilwomen]), an inflection ([Flash Step]/[Flashstepped]),
  a cut-off cast ("[Pinpoint Sh—]"), or a one-letter typo of a term of 8+ letters ([Arctic]/[Artic Cryomancer]). See D-014.
The claim seq (spoiler cut) is the highest seq among its cites.

Run: python -I src/tools/lint_entities.py [--emit] [--quiet] [files...]
Default files: root NN_*.md (not 00_*) and Entities/**/*.md.  --emit writes ledgers/entry_claims.jsonl.
Report: ledgers/lint_entities_report.txt (default run) or tools/cache/lint_<file>.txt (explicit files)"""
import glob, json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(ROOT, "src")
IDX = json.load(open(os.path.join(HERE, "chapter_index.json"), encoding="utf-8"))["entries"]
BY_ID = {(e["book"], e["id"]): e for e in IDX}
KINDS = {"fact", "rel", "event", "belief", "reveal", "state"}
WIN = 2

TAIL = re.compile(r"\(((?:Book \d+, Ch\S+ L[\dL,\- ]+)(?:; Book \d+, Ch\S+ L[\dL,\- ]+)*)\)\s*$")
ONE = re.compile(r"Book (\d+), Ch(\S+) (L[\dL,\- ]+)")
SPAN = re.compile(r"L?(\d+)(?:-L?(\d+))?")
KIND = re.compile(r"^\{(\w+)\}\s*")


def norm(s):
    s = s.translate(str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-", "…": "..."}))
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


def squash(s):
    return re.sub(r"[^a-z0-9]+", " ", norm(s)).strip()


# ---- numbers spelled in words (D-014) ----
UNITS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
SCALES = [(10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")]
NUMWORDS = set(UNITS) | set(TENS[2:]) | {"hundred", "thousand", "million", "billion", "point", "a"}
ORD = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth", "twelve": "twelfth"}


def _below_1000(n):
    out = []
    if n >= 100:
        out += [UNITS[n // 100], "hundred"]
        n %= 100
        if n:
            out.append("and")
    if n >= 20:
        out.append(TENS[n // 10])
        if n % 10:
            out.append(UNITS[n % 10])
    elif n or not out:
        out.append(UNITS[n])
    return out


def spell(n):
    """Word forms of a non-negative int: 'five hundred and thirty six', plus 'twelve hundred' style for 1100-9999."""
    forms = []
    words, rest = [], n
    for v, name in SCALES:
        if rest >= v:
            words += _below_1000(rest // v) + [name]
            rest %= v
            if rest and rest < 100:
                words.append("and")
    if rest or not words:
        words += _below_1000(rest)
    forms.append(words)
    if 1100 <= n < 10000 and n % 1000 >= 100 and (n // 100) % 10:
        forms.append(_below_1000(n // 100) + ["hundred"] + (["and"] + _below_1000(n % 100) if n % 100 else []))
    return forms


def _ordinal(w):
    if w in ORD:
        return ORD[w]
    return w[:-1] + "ieth" if w.endswith("y") else w + "th"


def word_tokens(text):
    """Lower-case word tokens; an em/en dash is kept as a '|' break so a restart ('Twenty—two hundred') is not read as one number."""
    text = text.replace("\u2014", " | ").replace("\u2013", " | ")
    return re.findall(r"[a-z0-9]+|\|", norm(text))


def number_spelled(num, toks):
    """True if the number string num ('536', '8.2', '20651') is spelled out in toks as a whole number (not part of a larger one)."""
    whole, _, frac = num.partition(".")
    if not whole.isdigit() or (frac and not frac.isdigit()):
        return False
    tails = [[UNITS[int(d)] for d in frac]] if frac else [[]]
    for form in spell(int(whole)):
        seq = [w for w in form if w != "and"]
        if frac:
            seq = seq + ["point"] + tails[0]
        alts = [seq]
        if seq[0] == "one" and len(seq) > 1 and seq[1] in ("hundred", "thousand", "million"):
            alts.append(["a"] + seq[1:])
        for a in alts:
            for i in range(len(toks)):
                j, k = i, 0
                while k < len(a) and j < len(toks):
                    t = toks[j]
                    if t == "and" and k:  # 'and' is optional inside a number
                        j += 1
                        continue
                    last = k == len(a) - 1 and not frac
                    if t == a[k] or (last and t == _ordinal(a[k])):
                        j, k = j + 1, k + 1
                        continue
                    break
                if k < len(a):
                    continue
                prev = toks[i - 1] if i else ""
                if prev == "and" and i >= 2:
                    prev = toks[i - 2]
                if prev in NUMWORDS - {"a"}:
                    continue  # '20' must not match the tail of 'one hundred and twenty'
                nxt = toks[j] if j < len(toks) else ""
                if nxt == "and" and j + 1 < len(toks):
                    nxt = toks[j + 1]
                if nxt in NUMWORDS - {"a"} or nxt == "hundredth" or nxt == "thousandth":
                    continue  # '220' must not match the head of 'two hundred and twenty eight'
                return True
    return False


# ---- bracket terms (D-014) ----
BRACKET = re.compile(r"\[([^\]]{2,40})\]")


def _compact(s):
    return re.sub(r"[^a-z0-9]+", "", norm(s))


def _stem(c):
    if c.endswith("men"):
        return c[:-3] + "man"
    for suf in ("ies", "es", "s"):
        if c.endswith(suf) and len(c) - len(suf) >= 3:
            return c[: -len(suf)] + ("y" if suf == "ies" else "")
    return c


def _one_edit(a, b):
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) > len(b):
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i + (len(a) == len(b)):] == b[i + 1:]


def bracket_found(term, window_raw, sb):
    """True if [term] from a claim is supported by the window (raw text) / its squashed form sb."""
    b2 = squash(term)
    if b2 in sb or (b2.endswith("s") and b2[:-1] in sb):
        return True
    c = _compact(term)
    if len(c) < 3:
        return False
    for raw in BRACKET.findall(window_raw):
        w = _compact(raw)
        if not w:
            continue
        if w == c or _stem(w) == _stem(c) or _stem(w) == c or w == _stem(c):
            return True  # singular / plural
        rest = w[len(c):] if w.startswith(c) else ""
        if rest[:1] == c[-1:]:
            rest = rest[1:]  # doubled consonant: step -> stepped
        if rest and re.fullmatch(r"s|es|d|ed|ing|er|ers", rest):
            return True  # inflected cast: [Flash Step] / [Flashstepped]
        if re.search(r"[\u2014\u2013-]\s*$", raw) and len(w) >= 4 and c.startswith(w):
            return True  # cut-off cast: [Pinpoint Sh—]
        if len(c) >= 8 and _one_edit(w, c):
            return True  # one-letter typo in the text: [Artic Cryomancer]
    return False


_cache = {}


def lines(e):
    if e["seq"] not in _cache:
        p = os.path.join(SRC, "Source_Text", e["file"].replace("\\", "/"))
        with open(p, encoding="utf-8") as fh:
            _cache[e["seq"]] = fh.read().split("\n")[:-1]
    return _cache[e["seq"]]


def lint(path, errs, warns, claims):
    rel = os.path.relpath(path, ROOT)
    head, fence = "", False
    with open(path, encoding="utf-8-sig") as fh:
        src = fh.read()
    for ln, raw in enumerate(src.split("\n"), 1):
        if raw.startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        if raw.startswith("#"):
            head = raw.lstrip("# ").strip()
            continue
        if not raw.lstrip().startswith("- "):
            continue
        text = raw.lstrip()[2:].strip()
        tag = f"{rel}:{ln}"
        m = TAIL.search(text)
        if not m:
            errs.append(f"{tag}: no cite at end: {text[:80]}")
            continue
        body = text[: m.start()].strip()
        kind = "fact"
        k = KIND.match(body)
        if k:
            kind = k.group(1)
            body = body[k.end():]
            if kind not in KINDS:
                errs.append(f"{tag}: unknown kind {{{kind}}}")
        cites, ok, spans_by_ch = [], True, []
        for b, cid, spec in ONE.findall(m.group(1)):
            e = BY_ID.get((int(b), cid))
            if not e:
                errs.append(f"{tag}: unknown chapter Book {b} Ch{cid}")
                ok = False
                continue
            spans = [(int(a), int(z or a)) for a, z in SPAN.findall(spec)]
            nl = len(lines(e))
            if any(z > nl or a < 1 or z < a for a, z in spans):
                errs.append(f"{tag}: cite beyond Ch{cid} ({nl} lines): L{spec}")
                ok = False
                continue
            cites.append({"book": int(b), "chapter": cid, "seq": e["seq"], "lines": spans})
            spans_by_ch.append((e, spans))
        if not ok:
            continue
        blobs = []
        for e, spans in spans_by_ch:
            L = lines(e)
            nl = len(L)
            blobs.append(" ".join(" ".join(L[max(0, a - 1 - WIN):min(nl, z + WIN)]) for a, z in spans))
        blob = " ".join(blobs)  # a claim is checked against all of its cites together
        nb, sb = norm(blob).replace(",", ""), squash(blob)
        miss = []
        nbody = re.sub(r"\b\d+(?:st|nd|rd|th)\b", " ", re.sub(r"\bBook \d+\b", " ", body))  # "Book 7" labels and ordinals ("5th Wall") are not claims about numbers
        toks = None
        for n in re.findall(r"\d[\d,]*(?:\.\d+)?", nbody):
            n = n.replace(",", "").strip()
            if not n or re.search(r"(?<!\d)%s(?!\d)" % re.escape(n), nb):
                continue
            if "." in n and all(re.search(r"(?<!\d)%s(?!\d)" % p, nb) for p in n.split(".")):
                continue  # earlier behaviour: '8.2' found as separate digits
            toks = toks if toks is not None else word_tokens(blob)
            if not number_spelled(n, toks):
                miss.append(n)
        for q in re.findall(r"[“\"]([^”\"]{3,})[”\"]", body):
            if squash(q) not in sb:
                miss.append('"%s"' % q[:30])
        for br in BRACKET.findall(body):
            if not bracket_found(br, blob, sb):
                miss.append("[%s]" % br)
        if miss:
            warns.append(f"{tag}: {', '.join(e['id'] for e, _ in spans_by_ch)} window lacks {', '.join(miss)} :: {body[:70]}")
        claims.append({"file": rel, "line": ln, "section": head, "kind": kind, "text": body,
                       "cites": cites, "seq": max(c["seq"] for c in cites)})


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    files = args or sorted([f for f in glob.glob(os.path.join(ROOT, "[0-9][0-9]_*.md"))
                            if not os.path.basename(f).startswith("00_")] +
                           glob.glob(os.path.join(ROOT, "Entities", "**", "*.md"), recursive=True))
    errs, warns, claims = [], [], []
    for f in files:
        lint(f, errs, warns, claims)
    if args:  # explicit files: per-file report in the (gitignored) cache so parallel runs do not collide
        os.makedirs(os.path.join(HERE, "cache"), exist_ok=True)
        out = os.path.join(HERE, "cache", "lint_%s.txt" % os.path.splitext(os.path.basename(args[0]))[0])
    else:
        out = os.path.join(SRC, "ledgers", "lint_entities_report.txt")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(f"files {len(files)}  claims {len(claims)}  errors {len(errs)}  warnings {len(warns)}\n\n== ERRORS ==\n"
                 + "\n".join(errs) + "\n\n== WARNINGS ==\n" + "\n".join(warns) + "\n")
    if "--emit" in sys.argv:
        with open(os.path.join(SRC, "ledgers", "entry_claims.jsonl"), "w", encoding="utf-8") as fh:
            for c in claims:
                fh.write(json.dumps(c, ensure_ascii=False) + "\n")
    print(f"files {len(files)} claims {len(claims)} errors {len(errs)} warnings {len(warns)} -> {out}")
    if "--quiet" not in sys.argv:
        for e in errs[:200]:
            print("ERR ", e)
        for w in warns[:80]:
            print("WARN", w)
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
