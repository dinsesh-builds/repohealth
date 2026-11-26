import argparse
import json
import sys

from .health import evaluate, fetch


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check a public GitHub repo for discoverability and community health")
    parser.add_argument("repo", help="owner/repo, for example dinsesh-builds/splitguard")
    parser.add_argument("--json", action="store_true", help="print the full report as JSON")
    args = parser.parse_args(argv)

    try:
        report = evaluate(fetch(args.repo))
    except ValueError as exc:
        print("Error: " + str(exc), file=sys.stderr)
        return 2

    report["repo"] = args.repo

    if args.json:
        print(json.dumps(report))
    else:
        print("RepoHealth report")
        print("Repo: " + args.repo)
        print("Score: {}/{}".format(report["score"], report["max_score"]))
        print("Checks passed: {}".format(report["present_count"]))
        print("Verdict: " + report["verdict"])
        if report["missing"]:
            print("Missing:")
            for item in report["missing"]:
                print("  - " + item["check"])
                print("    " + item["fix"])
        print("This is a checklist. It does not measure traffic or stars.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
