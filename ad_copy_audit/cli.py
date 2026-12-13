"""Command line: ad-copy-audit --rules rules.json post1.md post2.txt"""
from __future__ import annotations

import argparse
import json
import sys

from .audit import audit_file, load_rules


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ad-copy-audit",
        description="Audit marketing copy against your own domain/term/pattern rules before publishing.")
    parser.add_argument("--rules", required=True, help="JSON rules file")
    parser.add_argument("--json", action="store_true", help="emit JSON instead of text")
    parser.add_argument("files", nargs="+", help="copy files to audit (UTF-8 text/markdown)")
    args = parser.parse_args(argv)

    rules = load_rules(args.rules)
    reports = [audit_file(f, rules) for f in args.files]
    failed = [r for r in reports if not r.ok]

    if args.json:
        print(json.dumps([{
            "source": r.source, "ok": r.ok,
            "findings": [vars(f) for f in r.findings],
        } for r in reports], ensure_ascii=False, indent=2))
    else:
        for r in reports:
            status = "OK  " if r.ok else "FAIL"
            print(f"[{status}] {r.source}")
            for f in r.findings:
                print(f"  {f.severity}: ({f.rule}) {f.message}")
        print(f"\n{len(reports) - len(failed)}/{len(reports)} files passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
