"""Check every relative link in the repository's Markdown files (and README paths in backticks are ignored).

Usage: python3 scripts/check_links.py    exits non-zero if any relative link points to a missing file.
"""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def main():
    files = subprocess.check_output(["git", "ls-files", "*.md"], cwd=ROOT, text=True).split()
    files += [
        f
        for f in subprocess.check_output(
            ["git", "ls-files", "--others", "--exclude-standard", "*.md"], cwd=ROOT, text=True
        ).split()
    ]
    bad = []
    for f in files:
        path = ROOT / f
        if not path.exists():
            continue
        for target in LINK.findall(path.read_text()):
            if re.match(r"^(https?:|mailto:|#)", target):
                continue
            t = target.split("#")[0]
            if t and not (path.parent / t).exists():
                bad.append(f"{f}: {target}")
    print("\n".join(bad) if bad else "all relative links resolve")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
