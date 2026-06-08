"""Command line runner for ARA-1."""

from __future__ import annotations

import argparse
from pathlib import Path

from agent import ResearchAgent


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the autonomous financial research agent.")
    parser.add_argument("query", nargs="?", default="Create a comprehensive profile of Microsoft Corporation including business overview, financial summary, key executives, and recent developments.")
    parser.add_argument("--output", default="", help="Optional markdown output path.")
    parser.add_argument("--simulate-failures", action="store_true")
    args = parser.parse_args()
    agent = ResearchAgent()
    result = agent.run(args.query, simulate_failures=args.simulate_failures)
    if args.output:
        Path(args.output).write_text(result.report, encoding="utf-8")
    print(result.report)


if __name__ == "__main__":
    main()
