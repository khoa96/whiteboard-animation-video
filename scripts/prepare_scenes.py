#!/usr/bin/env python3
"""
scripts/prepare_scenes.py
Bước 1 sau khi có đầu vào dự án:
1. Kiểm tra các tệp đầu vào trong projects/<ten_du_an>/ (brief.md, script_draft.srt / .txt, storyboard.md, images/).
2. Kiểm định kỹ thuật ảnh nguồn (tỷ lệ 16:9, độ phân giải >= 1376x768, Subtitle Safe Zone)
   và chuẩn hóa về đúng độ phân giải mục tiêu (1920x1080), lọc nhiễu nền trắng #FFFFFF -> scenes/scene_XX/scene_XX.png.
3. Tách kịch bản lời thoại cho từng phân cảnh (hỗ trợ nhãn [SCENE XX] trong script_draft.srt/.txt,
   ánh xạ câu # từ storyboard.md, hoặc file .txt riêng từng cảnh; tự động giữ nhịp nghỉ [PAUSE Xs])
   -> scenes/scene_XX/script.txt.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import cv2
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
import universal_semantic_segmenter as uss  # noqa: E402

IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp")
SRT_TIME_RE = re.compile(r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})[,.](\d{3})")
SCENE_TAG_RE = re.compile(r"\[\s*SCENE\s*0*(\d+)\s*\]", re.IGNORECASE)


def _hms_to_sec(h: str, m: str, s: str, ms: str) -> float:
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def parse_srt_blocks(srt_text: str) -> List[dict]:
    """Đọc file SRT thành danh sách các block {index, start_sec, end_sec, text}."""
    raw_blocks = re.split(r"\n\s*\n", srt_text.strip())
    cues: List[dict] = []
    auto_idx = 1
    for block in raw_blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if len(lines) < 2:
            continue
        if re.match(r"^\d+$", lines[0]):
            cue_idx = int(lines[0])
            time_line = lines[1]
            text_lines = lines[2:]
        else:
            cue_idx = auto_idx
            time_line = lines[0]
            text_lines = lines[1:]
        m = SRT_TIME_RE.search(time_line)
        if not m or not text_lines:
            continue
        start_s = _hms_to_sec(m.group(1), m.group(2), m.group(3), m.group(4))
        end_s = _hms_to_sec(m.group(5), m.group(6), m.group(7), m.group(8))
        cues.append({
            "index": cue_idx,
            "start_sec": start_s,
            "end_sec": end_s,
            "text": " ".join(text_lines).strip()
        })
        auto_idx = cue_idx + 1
    return cues


def extract_cue_mapping_from_storyboard(storyboard_path: Path) -> Dict[int, List[int]]:
    """
    Trích xuất ánh xạ Scene -> danh sách số câu thoại (#1, #02...) từ storyboard.md
    trong trường hợp script_draft.srt không gắn trực tiếp thẻ [SCENE XX] ở đầu câu.
    """
    if not storyboard_path.exists():
        return {}
    content = storyboard_path.read_text(encoding="utf-8")
    mapping: Dict[int, List[int]] = {}
    current_scene: int | None = None

    for line in content.splitlines():
        m_header = re.match(r"^#{1,3}\s+.*?(?:\[\s*SCENE\s*0*(\d+)\s*\]|SCENE\s*0*(\d+))", line, re.IGNORECASE)
        if m_header:
            s_num = int(m_header.group(1) or m_header.group(2))
            current_scene = s_num
            mapping.setdefault(current_scene, [])
            continue

        if current_scene is not None and "|" in line:
            for m_cue in re.finditer(r"#0*(\d+)", line):
                c_idx = int(m_cue.group(1))
                if c_idx not in mapping[current_scene]:
                    mapping[current_scene].append(c_idx)

    return {k: sorted(v) for k, v in mapping.items() if v}


def build_scene_script_from_cues(cues: List[dict], pause_threshold_sec: float = 2.0) -> str:
    """Chuyển danh sách SRT cues của 1 scene thành văn bản thoại kèm thẻ [PAUSE X SECONDS] nếu có khoảng nghỉ lớn."""
    out_lines: List[str] = []
    prev_end: float | None = None
    for cue in cues:
        if prev_end is not None:
            gap = cue["start_sec"] - prev_end
            if gap >= pause_threshold_sec:
                pause_val = round(gap, 1)
                out_lines.append(f"[PAUSE {pause_val} SECONDS]")
        clean_txt = SCENE_TAG_RE.sub("", cue["text"]).strip()
        if clean_txt:
            out_lines.append(clean_txt)
        prev_end = cue["end_sec"]
    return "\n".join(out_lines).strip() + "\n"


def extract_scripts_by_scene(proj_dir: Path, scene_numbers: List[int]) -> Dict[int, str]:
    """
    Tự động trích xuất lời thoại cho từng scene từ:
    1. script_draft.srt (chia theo thẻ [SCENE XX] hoặc theo ánh xạ câu # trong storyboard.md)
    2. script_draft.txt / script.txt ở gốc dự án (chia theo [SCENE XX])
    3. File .txt sẵn có trong scenes/scene_XX/script.txt
    """
    result: Dict[int, str] = {}
    srt_path = proj_dir / "script_draft.srt"
    txt_draft_path = proj_dir / "script_draft.txt"

    if srt_path.exists():
        cues = parse_srt_blocks(srt_path.read_text(encoding="utf-8"))
        has_inline_scene_tags = any(SCENE_TAG_RE.search(c["text"]) for c in cues)

        if has_inline_scene_tags:
            grouped: Dict[int, List[dict]] = {}
            curr_scene = scene_numbers[0] if scene_numbers else 1
            for c in cues:
                m = SCENE_TAG_RE.search(c["text"])
                if m:
                    curr_scene = int(m.group(1))
                grouped.setdefault(curr_scene, []).append(c)
            for s_num, s_cues in grouped.items():
                result[s_num] = build_scene_script_from_cues(s_cues)
        else:
            sb_map = extract_cue_mapping_from_storyboard(proj_dir / "storyboard.md")
            if sb_map:
                cues_by_idx = {c["index"]: c for c in cues}
                for s_num, idxs in sb_map.items():
                    s_cues = [cues_by_idx[i] for i in idxs if i in cues_by_idx]
                    if s_cues:
                        result[s_num] = build_scene_script_from_cues(s_cues)
            elif len(scene_numbers) == 1 and cues:
                result[scene_numbers[0]] = build_scene_script_from_cues(cues)

    elif txt_draft_path.exists():
        raw_txt = txt_draft_path.read_text(encoding="utf-8")
        curr_scene = scene_numbers[0] if scene_numbers else 1
        grouped_lines: Dict[int, List[str]] = {}
        for ln in raw_txt.splitlines():
            m = SCENE_TAG_RE.search(ln)
            if m:
                curr_scene = int(m.group(1))
                cleaned = SCENE_TAG_RE.sub("", ln).strip(" —:-")
                if cleaned:
                    grouped_lines.setdefault(curr_scene, []).append(cleaned)
            elif ln.strip():
                grouped_lines.setdefault(curr_scene, []).append(ln.strip())
        for s_num, lines in grouped_lines.items():
            result[s_num] = "\n".join(lines).strip() + "\n"

    # Cho phép file scenes/scene_XX/script.txt có sẵn bổ sung hoặc dùng trực tiếp nếu chưa có trong result
    for s_num in scene_numbers:
        if s_num not in result:
            existing = proj_dir / "scenes" / f"scene_{s_num:02d}" / "script.txt"
            alt_txt = proj_dir / f"scene_{s_num:02d}.txt"
            if existing.exists() and existing.read_text(encoding="utf-8").strip():
                result[s_num] = existing.read_text(encoding="utf-8")
            elif alt_txt.exists() and alt_txt.read_text(encoding="utf-8").strip():
                result[s_num] = alt_txt.read_text(encoding="utf-8")

    return result


def find_source_images(images_dir: Path) -> List[Tuple[int, Path]]:
    """Tìm các ảnh scene_XX.(png|jpg|jpeg|webp) trong thư mục images/."""
    found: Dict[int, Path] = {}
    if not images_dir.exists():
        return []
    for p in sorted(images_dir.iterdir()):
        if not p.is_file() or p.suffix.lower() not in IMAGE_EXTS:
            continue
        m = re.match(r"^scene[_-]?0*(\d+)", p.stem, re.IGNORECASE)
        if m:
            s_num = int(m.group(1))
            # Ưu tiên .png nếu có cả .png và .jpg
            if s_num not in found or p.suffix.lower() == ".png":
                found[s_num] = p
    return sorted(found.items(), key=lambda x: x[0])


def _remove_corner_watermarks(img: np.ndarray) -> int:
    """Xóa các logo/watermark nhỏ nằm cô lập ở góc dưới-phải (ví dụ badge 'AI' hoặc sao nhỏ của công cụ tạo ảnh)."""
    h, w = img.shape[:2]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    ink = (gray < 245) | (hsv[:, :, 1] > 18)

    corner_x = int(w * 0.89)
    corner_y = int(h * 0.84)
    num, labels, stats, _ = cv2.connectedComponentsWithStats(ink.astype(np.uint8), connectivity=8)
    removed = 0
    for i in range(1, num):
        x, y, cw, ch, area = stats[i]
        # Chỉ xóa thành phần nằm hoàn toàn trong góc dưới-phải và kích thước nhỏ
        if x >= corner_x and y >= corner_y and cw < int(w * 0.09) and ch < int(h * 0.12):
            img[labels == i] = (255, 255, 255)
            removed += 1
    return removed


def standardize_canvas_image(
    src_img_path: Path,
    dst_png_path: Path,
    target_w: int = 1920,
    target_h: int = 1080,
    auto_fit_safe_zone: bool = True,
) -> dict:
    """
    Kiểm tra độ phân giải, resize Lanczos về 1920x1080, khử nhiễu nền trắng #FFFFFF,
    xóa watermark góc dưới-phải và tự động căn gọn nội dung phía trên Subtitle Safe Zone (Y <= 865).
    """
    img = cv2.imread(str(src_img_path), cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError(f"Không thể đọc tệp ảnh: {src_img_path}")

    orig_h, orig_w = img.shape[:2]
    warnings: List[str] = []

    if orig_w < 1376 or orig_h < 768:
        warnings.append(f"Độ phân giải gốc ({orig_w}x{orig_h}) thấp hơn mức khuyến nghị >= 1376x768.")

    aspect = orig_w / max(1, orig_h)
    if abs(aspect - (16.0 / 9.0)) > 0.08:
        warnings.append(f"Tỷ lệ khung hình gốc ({orig_w}x{orig_h}, ratio={aspect:.2f}) lệch chuẩn 16:9 (1.78).")

    if (orig_w, orig_h) != (target_w, target_h):
        img = cv2.resize(img, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)

    # Khử nhiễu nén JPG trên nền trắng (chỉ ép pixel gần trắng hoàn toàn & không màu về #FFFFFF)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    near_white_bg = (gray >= 248) & (hsv[:, :, 1] <= 10)
    img[near_white_bg] = (255, 255, 255)

    # Xóa watermark cô lập ở góc dưới-phải nếu có
    wm_removed = _remove_corner_watermarks(img)
    if wm_removed > 0:
        warnings.append(f"Đã tự động xóa {wm_removed} nét watermark nhỏ ở góc dưới-phải.")

    # Tự động căn gọn nội dung phía trên Subtitle Safe Zone (Y <= 865) nếu nét vẽ xuống quá sát đáy
    safe_limit_y = int(target_h * 865 / 1080)
    top_pad = int(target_h * 36 / 1080)
    side_pad = int(target_w * 64 / 1920)
    auto_fitted = False

    if auto_fit_safe_zone:
        gray2 = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        hsv2 = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        ink2 = (gray2 < 245) | (hsv2[:, :, 1] > 18)
        ys, xs = np.where(ink2)
        if len(ys) > 0 and int(ys.max()) > safe_limit_y:
            x0, x1 = max(0, int(xs.min()) - 4), min(target_w, int(xs.max()) + 5)
            y0, y1 = max(0, int(ys.min()) - 4), min(target_h, int(ys.max()) + 5)
            crop = img[y0:y1, x0:x1]
            ch, cw = crop.shape[:2]

            avail_w = target_w - 2 * side_pad
            avail_h = safe_limit_y - top_pad
            scale = min(avail_w / max(1, cw), avail_h / max(1, ch), 1.0)
            new_w = max(1, int(round(cw * scale)))
            new_h = max(1, int(round(ch * scale)))

            interp = cv2.INTER_AREA if scale < 1.0 else cv2.INTER_LANCZOS4
            resized_crop = cv2.resize(crop, (new_w, new_h), interpolation=interp)

            canvas = np.full((target_h, target_w, 3), 255, dtype=np.uint8)
            paste_x = (target_w - new_w) // 2
            paste_y = top_pad + (avail_h - new_h) // 2
            canvas[paste_y:paste_y + new_h, paste_x:paste_x + new_w] = resized_crop
            img = canvas
            auto_fitted = True
            warnings.append(
                f"Đã tự động nâng & căn gọn bố cục (scale={scale:.2f}, Y={paste_y}..{paste_y+new_h}) để chừa trống 100% vùng phụ đề đáy."
            )

    # Kiểm định lại vùng an toàn phụ đề đáy & khoảng hở nét
    audit = uss.audit_image_compliance(img, safe_zone_y=int(target_h * 870 / 1080), min_gutter=25)

    dst_png_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(dst_png_path), img)

    return {
        "orig_size": (orig_w, orig_h),
        "target_size": (target_w, target_h),
        "auto_fitted": auto_fitted,
        "warnings": warnings + audit.get("warnings", [])[:2],
        "safe_zone_errors": audit.get("errors", []),
        "bottom_ink_pixels": audit.get("bottom_ink_pixels", 0),
    }


def prepare_project(proj_dir: Path, target_scenes: List[str] | None = None, strict: bool = False) -> List[str]:
    """Chuẩn hóa toàn bộ đầu vào của dự án sang cấu trúc scenes/scene_XX/{scene_XX.png, script.txt}."""
    proj_dir = proj_dir.resolve()
    if not proj_dir.exists():
        print(f"❌ Không tìm thấy thư mục dự án: {proj_dir}")
        sys.exit(1)

    cfg_path = proj_dir / "project.json"
    target_w, target_h = 1920, 1080
    if cfg_path.exists():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        res = cfg.get("settings", {}).get("resolution", {})
        target_w = int(res.get("width", 1920))
        target_h = int(res.get("height", 1080))

    brief_path = proj_dir / "brief.md"
    if not brief_path.exists():
        print("⚠️  Cảnh báo: Chưa có tệp brief.md ([BẮT BUỘC 1]) trong thư mục dự án.")

    src_images = find_source_images(proj_dir / "images")
    if not src_images:
        print(f"❌ Không tìm thấy ảnh nguồn scene_XX.(png|jpg) nào trong {proj_dir / 'images'}!")
        sys.exit(1)

    if target_scenes:
        wanted = set(target_scenes)
        src_images = [(n, p) for (n, p) in src_images if f"scene_{n:02d}" in wanted]

    scene_nums = [n for (n, _) in src_images]
    scripts_map = extract_scripts_by_scene(proj_dir, scene_nums)

    print("=" * 68)
    print(f"🔍 BƯỚC 1: KIỂM ĐỊNH & CHUẨN HÓA ĐẦU VÀO DỰ ÁN: {proj_dir.name}")
    print(f"   • Số phân cảnh phát hiện: {len(src_images)} cảnh")
    print(f"   • Storyboard đối chiếu  : {'Có (storyboard.md)' if (proj_dir / 'storyboard.md').exists() else 'Không có (dùng mặc định)'}")
    print("=" * 68)

    prepared_scene_names: List[str] = []
    for s_num, img_path in src_images:
        s_name = f"scene_{s_num:02d}"
        s_dir = proj_dir / "scenes" / s_name
        s_dir.mkdir(parents=True, exist_ok=True)

        dst_png = s_dir / f"{s_name}.png"
        report = standardize_canvas_image(img_path, dst_png, target_w=target_w, target_h=target_h)
        ow, oh = report["orig_size"]
        print(f"\n▶ [{s_name.upper()}] Ảnh nguồn: {img_path.name} ({ow}x{oh}) -> {dst_png.name} ({target_w}x{target_h} #FFFFFF)")

        for err in report["safe_zone_errors"]:
            print(f"  ⚠️  [Cảnh báo Safe Zone] {err}")
            if strict:
                print("  ❌ Chế độ --strict đang bật: Dừng pipeline để tạo lại ảnh đạt chuẩn!")
                sys.exit(2)

        for w in report["warnings"]:
            print(f"  ℹ️  {w}")

        script_txt = scripts_map.get(s_num, "").strip()
        dst_script = s_dir / "script.txt"
        if script_txt:
            dst_script.write_text(script_txt + "\n", encoding="utf-8")
            line_count = len([ln for ln in script_txt.splitlines() if ln.strip()])
            print(f"  ✓ Đã tách lời thoại -> scenes/{s_name}/script.txt ({line_count} dòng/nhịp)")
        else:
            print(f"  ❌ Chưa tìm thấy lời thoại cho [{s_name.upper()}] trong script_draft.srt / storyboard.md / script.txt!")
            if strict:
                sys.exit(1)

        prepared_scene_names.append(s_name)

    print("\n" + "=" * 68)
    print(f"✅ HOÀN TẤT CHUẨN HÓA {len(prepared_scene_names)} PHÂN CẢNH TẠI: {proj_dir / 'scenes'}")
    print("=" * 68)
    return prepared_scene_names


def main():
    parser = argparse.ArgumentParser(description="Kiểm định và chuẩn hóa ảnh + kịch bản đầu vào cho dự án Whiteboard.")
    parser.add_argument("project_dir", type=Path, help="Đường dẫn thư mục dự án (VD: projects/ten_du_an)")
    parser.add_argument("--scenes", nargs="*", help="Chỉ chuẩn hóa các scene cụ thể (VD: scene_01 scene_02)")
    parser.add_argument("--strict", action="store_true", help="Dừng ngay nếu ảnh vi phạm Subtitle Safe Zone hoặc thiếu lời thoại")
    args = parser.parse_args()

    prepare_project(args.project_dir, target_scenes=args.scenes, strict=args.strict)


if __name__ == "__main__":
    main()

