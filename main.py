#!/usr/bin/env python3
"""boraj: Reads crontab lines and reports minute, hour, day, month and weekday values outside their ranges.

Usage: python3 main.py [--json] [--quiet] [--max N] FILE [FILE ...]
Exit status: 0 nothing found, 1 findings, 2 a file could not be read.
MIT License. See LICENSE.
"""
import argparse
import json
import os
import sys

RANGES = [("minute", 0, 59), ("hour", 0, 23), ("day of month", 1, 31),
          ("month", 1, 12), ("day of week", 0, 7)]


def _values(field):
    for part in field.split(","):
        rng, _, step = part.partition("/")
        if step and not step.isdigit():
            yield None
            continue
        if rng == "*":
            continue
        for v in rng.split("-"):
            yield int(v) if v.isdigit() else None


def check(text, base="."):
    """Return (line, message) for crontab fields outside their range."""
    out = []
    for n, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if not s or s.startswith(("#", "@")) or "=" in s.split()[0]:
            continue
        f = s.split()
        if len(f) < 6:
            out.append((n, f"expected 5 time fields and a command, got {len(f)} fields"))
            continue
        for (label, lo, hi), field in zip(RANGES, f[:5]):
            for v in _values(field):
                if v is None:
                    out.append((n, f"{label} field '{field}' is not a number, range or step"))
                    break
                if not lo <= v <= hi:
                    out.append((n, f"{label} {v} is outside {lo}-{hi}"))
                    break
    return out



def main(argv=None):
    ap = argparse.ArgumentParser(prog="boraj", description="Reads crontab lines and reports minute, hour, day, month and weekday values outside their ranges.")
    ap.add_argument("files", nargs="+", help="files to check ('-' reads standard input)")
    ap.add_argument("--json", action="store_true", help="print one JSON object per finding")
    ap.add_argument("--quiet", action="store_true", help="print nothing; only set the exit status")
    ap.add_argument("--max", type=int, default=0, metavar="N", help="stop after N findings (0 = no limit)")
    args = ap.parse_args(argv)
    total = 0
    for path in args.files:
        try:
            text = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError) as e:
            print(f"boraj: {path}: {e}", file=sys.stderr)
            return 2
        base = "." if path == "-" else os.path.dirname(path) or "."
        for line, message in sorted(check(text, base)):
            total += 1
            if not args.quiet:
                if args.json:
                    print(json.dumps({"file": path, "line": line, "message": message}))
                else:
                    print(f"{path}:{line}: {message}")
            if args.max and total >= args.max:
                return 1
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
