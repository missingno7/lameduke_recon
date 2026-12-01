"""Retention for build/workers: report the size of every worker directory and delete regenerable bulk.

Kept: build/evidence (never touched), directories listed in WHOLE (downloads and captures), any directory that
contains a file named .keep (with its subtree), every file or directory below a worker that tools/, config/, docs/,
AGENTS.md or README.md cite by path, every .md, and small text files (sources, scripts, JSON, logs) in directories
that hold at most GRID of them (a worker's top level always counts as such).  Everything else (objects, dumps, databases, variant grids, copied inputs) goes.
Default is a dry run; --apply deletes.  --budget MB lists the workers above a size (exit 1 if any)."""
import argparse, os, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKERS = ROOT / "build" / "workers"
WHOLE = {"acquire", "histhunt", "histhunt2", "dsurvey", "xscan", "blood94", "extcorpus", "extsrc", "netsrc",
         "websurvey", "assets", "extras", "audit-check-all", "audit-check-new", "audit-check-old"}
TEXT = {".md", ".txt", ".json", ".py", ".c", ".h", ".asm", ".inc", ".lnk", ".log", ".diff", ".tsv"}
SMALL = 256 * 1024
GRID = 40


def cited():
    """Paths below build/workers named in tracked text: files, and directories at least two levels deep."""
    found = set()
    files = [ROOT / "AGENTS.md", ROOT / "README.md"]
    for top in ("tools", "config", "docs"):
        files += [p for p in (ROOT / top).rglob("*") if p.suffix in (".py", ".md", ".json") and p.is_file()]
    for f in files:
        try:
            text = f.read_text(encoding="latin1")
        except OSError:
            continue
        for m in re.finditer(r"build/workers/([A-Za-z0-9_.\-/]+)", text.replace(chr(92), "/")):
            parts = [p for p in m.group(1).rstrip("./").split("/") if p]
            if len(parts) >= 2:
                found.add("/".join(parts).lower())
    return found


def walk(folder, rel, keep_all, cites, apply, tally):
    try:
        entries = list(os.scandir(folder))
    except OSError:
        return 0
    keep_all = keep_all or any(e.name == ".keep" for e in entries)
    small = [e for e in entries if e.is_file(follow_symlinks=False)
             and os.path.splitext(e.name)[1].lower() in TEXT and e.stat().st_size <= SMALL]
    grid = len(small) > GRID and "/" in rel
    left = 0
    for e in entries:
        path = f"{rel}/{e.name}".lower()
        if e.is_dir(follow_symlinks=False):
            left += walk(e.path, path, keep_all or path in cites, cites, apply, tally)
            continue
        size = e.stat(follow_symlinks=False).st_size
        ext = os.path.splitext(e.name)[1].lower()
        keep = keep_all or path in cites or (ext == ".md" and size <= 8 * SMALL) or (e in small and not grid)
        if keep:
            tally[0] += 1; tally[1] += size; left += 1
        else:
            tally[2] += 1; tally[3] += size
            if apply:
                try:
                    os.chmod(e.path, 0o666); os.remove(e.path)
                except OSError:
                    left += 1
    if apply and not left and rel.count("/") >= 1:
        try:
            os.rmdir(folder)
        except OSError:
            pass
    return left


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("workers", nargs="*", help="worker names (default: all)")
    p.add_argument("--apply", action="store_true", help="delete; without it only report")
    p.add_argument("--budget", type=int, help="list workers whose total exceeds this many MB")
    a = p.parse_args()
    cites = cited()
    rows = []
    for d in sorted(os.scandir(WORKERS), key=lambda e: e.name):
        if not d.is_dir() or (a.workers and d.name not in a.workers):
            continue
        tally = [0, 0, 0, 0]
        walk(d.path, d.name, d.name in WHOLE, cites, a.apply, tally)
        rows.append((d.name, *tally))
    rows.sort(key=lambda r: -(r[2] + r[4]))
    mb = lambda n: n / 1048576
    over = [r for r in rows if a.budget and mb(r[2] + r[4]) > a.budget]
    for name, kf, kb, df, db in (over if a.budget else rows[:25]):
        print(f"{name:20} keep {kf:7} files {mb(kb):9.1f} MB   {'deleted' if a.apply else 'would delete'} {df:7} files {mb(db):9.1f} MB")
    print(f"TOTAL keep {sum(r[1] for r in rows)} files {mb(sum(r[2] for r in rows)):.1f} MB; "
          f"{'deleted' if a.apply else 'would delete'} {sum(r[3] for r in rows)} files {mb(sum(r[4] for r in rows)):.1f} MB")
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main())
