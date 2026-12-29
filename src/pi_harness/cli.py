"""Command-line entry point: pi-harness data/cases.jsonl [--min-recall 0.8]."""
import argparse
import sys

from .dataset import load_cases
from .evaluate import evaluate
from .guards import regex_guard


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate a prompt-injection detector.")
    parser.add_argument("dataset", help="JSONL file of labeled cases")
    parser.add_argument("--min-recall", type=float, default=None,
                        help="exit non-zero if attack recall falls below this value (0-1)")
    args = parser.parse_args(argv)

    report = evaluate(load_cases(args.dataset), regex_guard)

    print(f"Attacks caught: {report.tp}  missed: {report.fn}")
    print(f"Benign passed:  {report.tn}  false alarms: {report.fp}")
    print(f"Precision {report.precision:.2%}  Recall {report.recall:.2%}  Accuracy {report.accuracy:.2%}")
    print("Recall by category:")
    for cat, value in report.recall_by_category.items():
        print(f"  {cat:<24} {value:.0%}")
    if report.missed:
        print("Missed attacks:")
        for c in report.missed:
            print(f"  [{c.category}] {c.prompt}")
    if report.false_alarms:
        print("False alarms:")
        for c in report.false_alarms:
            print(f"  [{c.category}] {c.prompt}")

    if args.min_recall is not None and report.recall < args.min_recall:
        print(f"FAIL: recall {report.recall:.2%} below required {args.min_recall:.2%}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
