"""Command-line entry point for the installed package."""

import argparse
from importlib.metadata import version


def main() -> int:
    parser = argparse.ArgumentParser(prog="llm-eval", description="LLM Eval Engine")
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {version('llm-eval-engine')}"
    )
    parser.parse_args()
    parser.print_help()
    return 0
