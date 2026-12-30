"""Render the original synthetic option panels shipped with the repository."""

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", required=True, help="path to a local sans-serif TTF")
    args = parser.parse_args()
    regular = ImageFont.truetype(args.font, 36)
    title = ImageFont.truetype(args.font, 39)
    small = ImageFont.truetype(args.font, 18)
    samples = ROOT / "samples"
    cases = json.loads((samples / "cases.json").read_text(encoding="utf-8"))["cases"]

    for case in cases:
        if case["case_id"] == "repeated-frame":
            continue
        image = Image.new("RGB", (800, 480), "#EAF0F6")
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((45, 30, 755, 450), radius=25, fill="white", outline="#CCD7E3", width=2)
        draw.text((91, 66), "WORKFLOW QA / TEST SCREEN", fill="#286B80", font=small)
        draw.text((91, 105), "Review status", fill="#172B3C", font=title)
        draw.text((93, 157), "Synthetic fixture   /   " + case["frame_id"], fill="#476276", font=small)
        for index, (top, text) in enumerate(zip((201, 306), case["transcript"]), start=1):
            draw.rounded_rectangle((93, top, 707, top + 86), radius=12, fill="white", outline="#A1BACB", width=2)
            draw.rounded_rectangle((110, top + 23, 154, top + 63), radius=8, fill="#EAF0F6")
            draw.text((125, top + 30), str(index), fill="#286B80", font=small)
            draw.text((193, top + 20), text, fill="#172B3C", font=regular)
        draw.text((93, 414), "LOCAL DEMO   /   NO DEVICE CONNECTED", fill="#476276", font=small)
        target = samples / case["image"]
        target.parent.mkdir(parents=True, exist_ok=True)
        image.save(target, optimize=True)


if __name__ == "__main__":
    main()
