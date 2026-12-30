"""Read the two option regions in the project's synthetic screenshot layout."""

from pathlib import Path


IMAGE_SIZE = (800, 480)
OPTION_REGIONS = ((175, 212, 680, 276), (175, 317, 680, 381))


class ImageReader:
    def __init__(self, asset_root: Path):
        try:
            import numpy as np
            from PIL import Image, ImageOps
            from rapidocr_onnxruntime import RapidOCR
        except ImportError as error:
            raise RuntimeError('install image support with: python -m pip install -e ".[ocr]"') from error

        self.array = np.asarray
        self.open_image = Image.open
        self.add_margin = ImageOps.expand
        self.ocr = RapidOCR(intra_op_num_threads=2, inter_op_num_threads=1)
        self.asset_root = asset_root

    def __call__(self, case: dict) -> list[str]:
        path = self.asset_root / case["image"]
        with self.open_image(path) as source:
            if source.size != IMAGE_SIZE:
                raise ValueError(f"{path.name}: expected {IMAGE_SIZE[0]} × {IMAGE_SIZE[1]} pixels")
            image = source.convert("RGB")
            options = []
            for region in OPTION_REGIONS:
                crop = image.crop(region)
                foreground = crop.convert("L").point(lambda shade: 255 if shade < 128 else 0).getbbox()
                if foreground is None:
                    options.append("")
                    continue
                single_line = self.add_margin(crop.crop(foreground), border=8, fill="white")
                pixels = self.array(single_line)[:, :, ::-1].copy()  # RGB to BGR for the OCR engine
                lines, _ = self.ocr(pixels, use_det=False, use_cls=False)
                options.append(lines[0][0] if lines else "")
        return options
