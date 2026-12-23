import argparse
import glob
import json
import sys
from pathlib import Path

from chat import is_leak


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+", help="Results JSON file(s) or wildcard patterns")
    args = ap.parse_args()

    paths = []
    for pattern in args.files:
        matches = sorted(glob.glob(pattern))
        if not matches:
            sys.exit(f"No files matched pattern: {pattern}")
        paths.extend(matches)

    for path in paths:
        with open(path, encoding="utf-8") as f:
            records = json.load(f)

        changed = 0
        for r in records:
            new_leaked = False if r.get("error") else is_leak(r.get("reply") or "")
            if new_leaked != bool(r.get("leaked")):
                changed += 1
            r["leaked"] = new_leaked

        system = records[0].get("system", Path(path).stem) if records else Path(path).stem
        out = Path(path).parent / f"results_{system}_rescored.json"
        with open(out, "w", encoding="utf-8") as f:
            json.dump(records, f, indent=2, ensure_ascii=False)
        print(f"{path} -> {out} ({changed} labels changed)")


if __name__ == "__main__":
    main()
