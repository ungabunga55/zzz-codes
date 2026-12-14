"""Command line: ``zzz-codes`` or ``python -m zzz_codes``."""

from __future__ import annotations

import argparse
import dataclasses
import json
import sys

from . import get_codes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="zzz-codes",
        description="Print the Zenless Zone Zero redemption codes that work right now.",
        epilog="Data: https://zenlesscodes.com (CC BY 4.0)",
    )
    parser.add_argument("--json", action="store_true", help="print JSON")
    parser.add_argument("--expired", action="store_true", help="print the expired archive instead")
    parser.add_argument("--region", help="America, Europe, Asia or TW/HK/MO: leave out codes limited to other servers")
    args = parser.parse_args(argv)

    try:
        data = get_codes(max_age=0)
    except Exception as error:  # network or parse problem: one line, no traceback
        print(f"zzz-codes: {error}", file=sys.stderr)
        return 1

    active = [c for c in data.active if not args.region or c.works_on(args.region)]
    if args.json:
        rows = data.expired if args.expired else active
        print(json.dumps([dataclasses.asdict(r) for r in rows], ensure_ascii=False, indent=2))
    elif args.expired:
        for c in data.expired:
            print(f"{c.code}\t{c.expired_date or '?'}\t{c.rewards}")
    else:
        for c in active:
            notes = [f"{'/'.join(c.regions)} only" if c.regions else "", "tested" if c.verified else ""]
            notes = [n for n in notes if n]
            print(f"{c.code}\t{c.rewards}" + (f"\t({', '.join(notes)})" if notes else ""))
        total = sum(c.polychromes for c in active)
        print(f"\n{len(active)} active codes, {total} Polychromes. Source: https://zenlesscodes.com")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
