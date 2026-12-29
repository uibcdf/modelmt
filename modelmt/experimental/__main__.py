"""Explain a local review from the terminal."""

from argparse import ArgumentParser

from ..exceptions import EvidenceError
from . import example_report, list_report_guides, open_report


def main():
    parser = ArgumentParser(
        description="Read ModelMT reviews offline. Run without options to list the examples.",
        allow_abbrev=False,
    )
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--example", metavar="NAME", help="explain an invented example")
    choice.add_argument(
        "--report", metavar="FILE", help="open a saved modelmt.review@1 report"
    )
    parser.add_argument("--sha256", help="independently retained digest for --report")
    args = parser.parse_args()
    if (args.report is None) != (args.sha256 is None):
        parser.error("Supply --report and --sha256 together.")
    try:
        if args.example is not None:
            report = example_report(args.example)
        elif args.report is not None:
            report = open_report(args.report, manifest_sha256=args.sha256)
        else:
            print(
                "Offline report examples. ModelMT reads its own format and runs no models."
            )
            for guide in list_report_guides():
                print(f"  {guide.technology} ({guide.kind})  {guide.interpretation}")
            print("\nTry  python -m modelmt.experimental --example PepMLM")
            return
    except EvidenceError:
        # The public operation has already reported the specific diagnostic.
        parser.exit(2, "Run python -m modelmt.experimental --help for usage.\n")
    print(report.explain())
    print(f"\nResult ID  {report.result_id}")


if __name__ == "__main__":
    main()
