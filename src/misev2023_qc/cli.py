"""Command-line interface for misev2023-qc-checker."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .checker import evaluate_report, format_markdown


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="misev2023-qc",
        description="Check EV characterization completeness against MISEV2023 with transparent gap-remediation fee references.",
    )
    parser.add_argument("input_json", help="Path to sample characterization JSON file")
    parser.add_argument("--lang", choices=("zh", "en"), default="zh", help="Report language (default: zh)")
    parser.add_argument("--format", dest="fmt", choices=("md", "json"), default="md", help="Output format (default: md)")
    parser.add_argument("-o", "--output", help="Optional output file path")
    args = parser.parse_args(argv)

    data = json.loads(Path(args.input_json).read_text(encoding="utf-8"))
    res = evaluate_report(data)
    out = json.dumps(res, ensure_ascii=False, indent=2) + "\n" if args.fmt == "json" else format_markdown(res, lang=args.lang)

    if args.output:
        Path(args.output).write_text(out, encoding="utf-8")
    else:
        sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
