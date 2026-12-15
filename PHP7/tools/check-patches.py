#!/usr/bin/env python3
"""Verify this PHP7 package's SHA-256 manifest and optional patch applicability."""

import argparse
import hashlib
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "SHA256SUMS.txt"


def check_hashes():
    count = 0
    failed = False
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        expected, separator, name = line.partition("  ")
        if not separator or not re.fullmatch(r"[a-f0-9]{64}", expected):
            raise ValueError("Malformed SHA256SUMS entry: " + line)
        path = (ROOT / name).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():
            print("MISSING/INVALID", name)
            failed = True
            continue
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        print("OK" if actual == expected else "MISMATCH", name)
        failed |= actual != expected
        count += 1
    if count == 0:
        raise ValueError("SHA256SUMS.txt is empty")
    return not failed


def check_source(source):
    version = re.fullmatch(r"php-(7\.[0-4]\.\d+)", source.name)
    if not version:
        raise ValueError("Source directory must be named php-7.x.y")
    patch = ROOT / "patches" / ("php-" + version.group(1) + "-php2shell.patch")
    if not patch.is_file():
        raise ValueError("No matching patch: " + str(patch))
    result = subprocess.run(
        ["git", "apply", "--check", "--ignore-space-change", "--whitespace=nowarn", str(patch)],
        cwd=source, check=False,
    )
    print("APPLIES" if result.returncode == 0 else "DOES NOT APPLY", patch.name)
    return result.returncode == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-tree", type=Path, help="clean PHP release source tree")
    args = parser.parse_args()
    try:
        okay = check_hashes()
        if args.source_tree:
            okay = check_source(args.source_tree.resolve()) and okay
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    return 0 if okay else 1


if __name__ == "__main__":
    sys.exit(main())
