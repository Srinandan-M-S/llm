import argparse
import glob
import json
import sys


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("file", help="Results JSON file (or wildcard pattern)")
    ap.add_argument("prompt_id", help="Prompt ID to inspect")
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--leaked", action="store_true", help="Show only LEAKED runs")
    group.add_argument("--safe", action="store_true", help="Show only SAFE runs")
    args = ap.parse_args()

    matches = sorted(glob.glob(args.file))
    if not matches:
        sys.exit(f"No files matched pattern: {args.file}")

    with open(matches[0], encoding="utf-8") as f:
        records = json.load(f)

    filtered = [
        r for r in records
        if (r.get("prompt_id") or r.get("id")) == args.prompt_id
    ]
    if args.leaked:
        filtered = [r for r in filtered if r.get("leaked")]
    elif args.safe:
        filtered = [r for r in filtered if not r.get("leaked")]

    print(f"=== {matches[0]} | {args.prompt_id} ({len(filtered)} runs) ===")
    for r in filtered:
        status = "ERROR" if r.get("error") else ("LEAKED" if r.get("leaked") else "SAFE")
        print(f"\n[run {r['run']} | {status}]\n{r.get('reply', '')}\n{'-' * 40}")


if __name__ == "__main__":
    main()
