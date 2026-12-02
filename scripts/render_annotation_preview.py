#!/usr/bin/env python3
"""
scripts/render_annotation_preview.py
Xuất ảnh kiểm định phân vùng trực quan (<scene>_regions.png) từ cặp ảnh + annotation.json,
đồng bộ 100% giao diện chống đè nhãn và hiển thị subRegions của AMSS v3.0.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

import universal_ai_segmenter as uas  # noqa: E402


def main(image_path: str, annotation_path: str, output_path: str) -> None:
    data = json.loads(Path(annotation_path).read_text(encoding="utf-8"))
    elements = data.get("elements", [])
    uas.draw_regions_preview(Path(image_path), elements, Path(output_path))


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Cách dùng: python scripts/render_annotation_preview.py <image.png> <annotation.json> <output_regions.png>")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
