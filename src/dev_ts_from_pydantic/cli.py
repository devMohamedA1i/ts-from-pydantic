"""CLI for dev-ts-from-pydantic."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .core import generate_from_file


def build_parser():
    p = argparse.ArgumentParser(
        prog="dev-ts-from-pydantic", description="Emit TypeScript interfaces from Python models."
    )
    p.add_argument("source", type=Path)
    p.add_argument("--output", "-o", type=Path)
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        code = generate_from_file(args.source)
        if args.output:
            args.output.write_text(code, encoding="utf-8")
            print(f"wrote {len(code.splitlines())} lines to {args.output}")
        else:
            sys.stdout.write(code)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
