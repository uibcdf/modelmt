"""Discover offline operations and explain local reviews from the terminal."""

import json
from argparse import ArgumentParser

from ..exceptions import EvidenceError, ProfileLookupError
from . import assist, example_report, list_technologies, open_report


def _discovery(args):
    if args.technology is not None:
        info = assist(args.technology, inspect_profile=args.inspect)
        print(json.dumps(info.to_dict(), indent=2) if args.json else info.explain())
        return
    names = list_technologies()
    if args.json:
        print(json.dumps({"technologies": names}, indent=2))
        return
    print("Explore ModelMT offline. No models run during inspection.")
    for name in names:
        info = assist(name)
        if info.guide:
            print(f"  {name} ({info.guide.kind})  {info.guide.interpretation}")
        else:
            label = "profile" if len(info.profiles) == 1 else "profiles"
            print(f"  {name}  {len(info.profiles)} catalogue {label}")
    print("\nTry  python -m modelmt.experimental --technology PepMLM")
    print("     python -m modelmt.experimental --example PepMLM")


def main():
    parser = ArgumentParser(
        description="Explore ModelMT offline. Run without options to list technologies.",
        allow_abbrev=False,
    )
    parser.add_argument(
        "--technology",
        metavar="NAME",
        help="show capabilities or require this technology for a saved review",
    )
    parser.add_argument(
        "--inspect", metavar="REF", help="inspect one exact profile with --technology"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="print discovery or capability information as JSON",
    )
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--example", metavar="NAME", help="explain an invented example")
    choice.add_argument(
        "--report", metavar="FILE", help="open a saved modelmt.review@1 report"
    )
    parser.add_argument("--sha256", help="independently retained digest for --report")
    parser.add_argument(
        "--output", metavar="ID", help="explain one output from --example or --report"
    )
    args = parser.parse_args()
    reading = args.report is not None or args.example is not None
    if (args.report is None) != (args.sha256 is None):
        parser.error("Supply --report and --sha256 together.")
    if args.inspect is not None and (args.technology is None or reading):
        parser.error("Use --inspect with --technology alone or with --json.")
    if args.output is not None and not reading:
        parser.error("Select an --example or --report before choosing an --output.")
    if args.json and reading:
        parser.error("Use --json for discovery or --technology, without a report.")
    if args.technology is not None and args.example is not None:
        parser.error("Use --example with a single name and omit --technology.")
    try:
        if not reading:
            _discovery(args)
            return
        if args.example is not None:
            report = example_report(args.example)
        else:
            reader = (
                open_report
                if args.technology is None
                else assist(args.technology).open_report
            )
            report = reader(args.report, manifest_sha256=args.sha256)
        explanation = (
            report.explain()
            if args.output is None
            else report.explain_output(
                result_id=report.result_id, output_id=args.output
            )
        )
    except (EvidenceError, ProfileLookupError):
        # The public operation has already reported the specific diagnostic.
        parser.exit(2, "Run python -m modelmt.experimental --help for usage.\n")
    print(explanation)
    print(f"\nResult ID  {report.result_id}")


if __name__ == "__main__":
    main()
