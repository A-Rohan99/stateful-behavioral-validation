"""Command-line entry point."""

import argparse
from collections.abc import Sequence

from sbv import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sbv", description=__doc__)
    parser.add_argument("--version", action="version", version=f"sbv {__version__}")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    parser.parse_args(argv)
    parser.print_help()
    return 0
