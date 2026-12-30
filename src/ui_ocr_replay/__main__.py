"""Command-line entry point for transcript and image replay."""

import argparse
import hashlib
import json
from pathlib import Path

from .replay import replay


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="sample manifest JSON")
    parser.add_argument("--mode", choices=("transcript", "image"), default="transcript")
    parser.add_argument("--report", type=Path, help="write report JSON instead of printing it")
    args = parser.parse_args()

    try:
        payload = args.manifest.read_bytes()
        manifest = json.loads(payload)
        if manifest["schema_version"] != 1 or not manifest["cases"]:
            raise ValueError("expected a version 1 manifest with at least one case")
        if args.mode == "image":
            from .image_reader import ImageReader

            report = replay(manifest["cases"], ImageReader(args.manifest.parent))
        else:
            report = replay(manifest["cases"], lambda case: case["transcript"])
        result = {"mode": args.mode, "manifest_sha256": hashlib.sha256(payload).hexdigest(), **report}
        body = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        if args.report:
            args.report.parent.mkdir(parents=True, exist_ok=True)
            args.report.write_text(body, encoding="utf-8", newline="\n")
            print(f"{result['passed']}/{result['cases']} cases passed. Report: {args.report}")
        else:
            print(body, end="")
    except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))

    return 0 if result["passed"] == result["cases"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
