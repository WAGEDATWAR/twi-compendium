"""Task 3.7b check: no cited line lost anywhere when claims move between files (splits, merges, renames).

Reads every compendium file (root NN_*.md and Entities/**/*.md) as it was at REF (default origin/main) and as it is now,
collects every cited line (book, chapter id, line), and reports any line that was cited at REF but is cited nowhere now.
Also prints the claim totals at REF and now, and the files added and removed.

  python -I src/tools/check_cites_kept.py [REF]
Exit 1 on any lost cited line.
"""
import os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
GROUP = re.compile(r"Book (\d+), Ch(\S+) ([L0-9,\- ]+)")
FILE = re.compile(r"^(\d\d_[^/]+\.md|Entities/.+\.md)$")


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout


def files_at(ref):
    return [p for p in git("ls-tree", "-r", "--name-only", ref).splitlines() if FILE.match(p)]


def files_now():
    out = []
    for dp, _, fs in os.walk(ROOT):
        for f in fs:
            rel = os.path.relpath(os.path.join(dp, f), ROOT).replace(os.sep, "/")
            if FILE.match(rel):
                out.append(rel)
    return out


def scan(text):
    """-> (claim count, set of (book, chapter, line))."""
    n = 0; lines = set()
    for line in text.splitlines():
        if not line.startswith("- "):
            continue
        m = re.search(r"\(([^()]*)\)\s*$", line)
        if not m:
            continue
        n += 1
        for g in m.group(1).split("; "):
            gm = GROUP.match(g.strip())
            if not gm:
                continue
            for part in gm.group(3).replace(" ", "").split(","):
                if not part:
                    continue
                a, _, b = part.lstrip("L").partition("-")
                for ln in range(int(a), int(b or a) + 1):
                    lines.add((int(gm.group(1)), gm.group(2), ln))
    return n, lines


def main():
    ref = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
    before_files = files_at(ref); now_files = files_now()
    nb = 0; cb = {}
    for p in before_files:
        n, ls = scan(git("show", f"{ref}:{p}")); nb += n
        for k in ls:
            cb.setdefault(k, p)
    nn = 0; cn = set()
    for p in now_files:
        n, ls = scan(open(os.path.join(ROOT, p), encoding="utf-8-sig").read()); nn += n; cn |= ls
    lost = sorted(k for k in cb if k not in cn)
    print(f"ref {ref}: {len(before_files)} files, {nb} claims, {len(cb)} cited lines")
    print(f"now: {len(now_files)} files, {nn} claims, {len(cn)} cited lines")
    print("removed:", ", ".join(sorted(set(before_files) - set(now_files))) or "none")
    print("added:", ", ".join(sorted(set(now_files) - set(before_files))) or "none")
    for b, ch, ln in lost:
        print(f"LOST (Book {b}, Ch{ch} L{ln}) was in {cb[(b, ch, ln)]}")
    print(f"lost cited lines: {len(lost)}")
    sys.exit(1 if lost else 0)


if __name__ == "__main__":
    main()
