"""Match options and replay an ordered manifest of screen observations."""

from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any
import unicodedata


@dataclass(frozen=True)
class Decision:
    status: str
    option_index: int | None = None


def normalize(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def match_option(target: str, options: Sequence[str]) -> Decision:
    normalized_target = normalize(target)
    if not normalized_target:
        raise ValueError("target must contain visible text")

    normalized_options = [normalize(option) for option in options]
    if len(normalized_options) != 2 or not all(normalized_options):
        return Decision("unreadable")

    matches = [index for index, option in enumerate(normalized_options)
               if option == normalized_target]
    if not matches:
        return Decision("no_match")
    if len(matches) > 1:
        return Decision("ambiguous")
    return Decision("matched", matches[0])


def replay(cases: list[dict[str, Any]], read_options: Callable[[dict[str, Any]], list[str]]) -> dict[str, Any]:
    seen_frames: set[str] = set()
    results = []
    for case in cases:
        frame_id = case["frame_id"]
        options = None
        if frame_id in seen_frames:
            decision = Decision("duplicate_frame")
        else:
            options = read_options(case)
            decision = match_option(case["target"], options)
            seen_frames.add(frame_id)

        expected = case["expected"]
        passed = (decision.status, decision.option_index) == (
            expected["status"], expected["option_index"]
        )
        results.append({
            "case_id": case["case_id"],
            "frame_id": frame_id,
            "target": case["target"],
            "recognized_options": options,
            "status": decision.status,
            "suggested_option_index": decision.option_index,
            "expected": expected,
            "passed": passed,
        })

    counts = Counter(row["status"] for row in results)
    return {
        "cases": len(results),
        "passed": sum(row["passed"] for row in results),
        "status_counts": dict(sorted(counts.items())),
        "results": results,
    }
