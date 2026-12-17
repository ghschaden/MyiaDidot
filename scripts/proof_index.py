"""Rewrite proofs/INDEX.md's month lists from the tracked files (git ls-files).

Keeps the header (everything before the first "## proofs/" heading).
Usage: .venv/bin/python -I scripts/proof_index.py
"""
import subprocess
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "proofs" / "INDEX.md"


def main():
    files = subprocess.run(["git", "ls-files", "proofs/20*"], cwd=ROOT, check=True,
                           capture_output=True, text=True).stdout.split()
    months = defaultdict(list)
    for f in files:
        _, month, name = f.split("/", 2)
        months[month].append(name)
    head = INDEX.read_text().split("\n## proofs/", 1)[0].rstrip() + "\n"
    parts = [head]
    for month in sorted(months):
        parts.append(f"\n## proofs/{month}/\n\n" + "".join(f"- {n}\n" for n in sorted(months[month])))
    INDEX.write_text("".join(parts))
    print(f"{INDEX.relative_to(ROOT)}: {len(files)} sheets in {len(months)} months")


if __name__ == "__main__":
    main()
