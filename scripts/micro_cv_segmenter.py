#!/usr/bin/env python3
"""
scripts/micro_cv_segmenter.py
Động cơ Phân vùng Vi mô Hình học & Màu sắc (AMSS v3.0 - Deterministic Micro-CV Layer).

Nhiệm vụ:
1. Phân tích ma trận pixel mực và phân lớp màu chuẩn bảng màu Whiteboard:
   - Black (#202124), Blue (#3478D4), Teal (#22A895), Orange (#F5A623), Red/Green khác.
2. Bóc tách phân tầng chính xác tới từng Connected Component (100% Pixel Recall, 0% Pixel Conflict):
   - Tầng 1: Khung bao rỗng (Container frames) qua Contour Hierarchy.
   - Tầng 2: Hình minh họa nguyên khối (Cohesive Illustrations) kèm toàn bộ chi tiết nội vùng (mắt, kính, má hồng...).
   - Tầng 3: Ký hiệu nhấn mạnh & đánh dấu độc lập (Tiêu chí S4):
     * Gạch chân từ khóa (Underline — bắt cả khác màu lẫn cùng màu chữ, tự nối đoạn đứt qua đuôi chữ g/y/p).
     * Dấu tích đáp án đúng (Checkmark ✓) / dấu chéo (✗).
     * Khoanh tròn đáp án (Circle / Oval loop).
     * Ngoặc gộp nhóm / Mũi tên chỉ dẫn (Connector / Bracket / Arrow).
     * Tia sáng / Sao trang trí (Decorative Accents / Sparkles) — tự tách cụm tránh đè hộp lên hình/chữ.
   - Tầng 4: Dòng văn bản đơn nguyên tử (Single-Line Text Phrases — Tiêu chí S1):
     * Neo dấu tiếng Việt vào đúng thân chữ cái cùng màu (Color-Aware Diacritic Anchoring).
     * Tách dòng tuyệt đối theo phần lõi thân chữ (Base-Core Y-Overlap) + Tách cột theo khoảng trắng ngang.
3. Xuất bản đồ ứng viên Set-of-Marks:
   - scene_XX.candidates.json (chứa bbox khít pixel, ccIds độc quyền, subRegions, độ dài nét...)
   - scene_XX_candidates.png (ảnh đánh mã [C01], [C02]... không che chữ để Antigravity Subagents đọc trực quan).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def _imread_unicode(path: Path) -> np.ndarray:
    raw = np.fromfile(str(path), dtype=np.uint8)
    if raw.size == 0:
        raise ValueError(f"Không thể đọc tệp ảnh rỗng: {path}")
    img = cv2.imdecode(raw, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError(f"Không thể giải mã ảnh: {path}")
    return img


def _find_system_font(size: int = 18) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = []
    if sys.platform == "win32":
        candidates.extend([
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
            "C:/Windows/Fonts/arial.ttf",
        ])
    elif sys.platform == "darwin":
        candidates.extend([
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/Library/Fonts/Arial.ttf",
        ])
    else:
        candidates.extend([
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ])
    repo_font = Path(__file__).resolve().parent.parent / "assets" / "fonts" / "BeVietnamPro-Bold.ttf"
    if repo_font.exists():
        candidates.insert(0, str(repo_font))
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()


def classify_cc_color(hsv_pixels: np.ndarray, bgr_pixels: np.ndarray) -> str:
    """Phân loại màu chủ đạo của một Connected Component theo bảng màu chuẩn Whiteboard."""
    if hsv_pixels.size == 0:
        return "black"

    s = hsv_pixels[:, 1].astype(np.float32)
    v = hsv_pixels[:, 2].astype(np.float32)
    h = hsv_pixels[:, 0].astype(np.float32)

    # Lọc bỏ các pixel rìa khử răng cưa quá nhạt (gần trắng) khi tính màu chủ đạo
    strong = (s >= 45) | (v <= 185)
    if np.any(strong):
        h_s, s_s, v_s = h[strong], s[strong], v[strong]
    else:
        h_s, s_s, v_s = h, s, v

    med_s = float(np.median(s_s))
    med_v = float(np.median(v_s))

    # Nếu phần lớn pixel có độ bão hòa thấp hoặc rất tối -> Nét mực đen (#202124)
    colorful_mask = ((s_s >= 55) & (v_s >= 75)) | ((s_s >= 38) & (v_s >= 175))
    colorful_ratio = float(np.mean(colorful_mask))
    if colorful_ratio < 0.30 or (med_s < 45 and med_v < 115):
        return "black"

    colorful_h = h_s[colorful_mask]
    if colorful_h.size == 0:
        return "black"

    med_h = float(np.median(colorful_h))
    if 6.0 <= med_h <= 32.0:
        return "orange"
    if 70.0 <= med_h <= 97.0:
        return "teal"
    if 98.0 <= med_h <= 132.0:
        return "blue"
    if 33.0 <= med_h <= 69.0:
        return "green"
    if med_h < 6.0 or med_h >= 155.0:
        return "red"
    return "purple"


def _has_enclosed_solid_fill(crop_bgr: np.ndarray, cc_mask_crop: np.ndarray) -> bool:
    """Kiểm tra xem CC có chứa mảng tô màu đặc (nhân vật / biểu tượng màu) hay chỉ là nét bút mảnh."""
    if crop_bgr.size == 0 or not cc_mask_crop.any():
        return False
    hsv = cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2HSV)
    colored = (hsv[:, :, 1] > 38) & cc_mask_crop
    if int(np.count_nonzero(colored)) < 380:
        return False
    dist = cv2.distanceTransform(colored.astype(np.uint8), cv2.DIST_L2, 5)
    return int(np.count_nonzero(dist > 6.5)) > 45


def _estimate_stroke_thickness_and_length(cc_mask_crop: np.ndarray) -> Tuple[float, float]:
    """Ước lượng bán kính nét trung bình và chiều dài đường xương (skeleton length) của CC."""
    u8 = cc_mask_crop.astype(np.uint8)
    area = float(np.count_nonzero(u8))
    if area <= 0:
        return 1.0, 0.0
    dist = cv2.distanceTransform(u8, cv2.DIST_L2, 3)
    nonzero_d = dist[dist > 0]
    avg_half_w = float(np.percentile(nonzero_d, 75)) if nonzero_d.size > 0 else 1.5
    stroke_w = max(2.0, avg_half_w * 2.0)
    approx_len = max(4.0, area / stroke_w)
    return stroke_w, approx_len


def _is_checkmark_geometry(cc_mask_crop: np.ndarray, w: int, h: int, color_class: str) -> bool:
    """Nhận diện hình học dấu tích đáp án đúng (✓):
    - Kích thước độc lập vừa phải (28..145px), không có lỗ thủng khép kín.
    - Đáy nhọn (vertex) nằm lệch về nửa trái-giữa (0.18..0.62 chiều rộng).
    - Mỏm trái bắt đầu ở độ cao trung bình, mỏm phải vươn cao lên đỉnh phải.
    """
    if not (26 <= w <= 150 and 26 <= h <= 150):
        return False
    aspect = w / max(1.0, float(h))
    if not (0.55 <= aspect <= 1.75):
        return False

    u8 = cc_mask_crop.astype(np.uint8) * 255
    # Dấu tích không có lỗ khép kín bên trong (khác chữ O, A, B, D, P, R, e, o, a, g)
    contours, hierarchy = cv2.findContours(u8, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    if hierarchy is not None:
        for idx in range(len(contours)):
            if hierarchy[0][idx][3] != -1:
                hole_area = cv2.contourArea(contours[idx])
                if hole_area >= 18:
                    return False

    ys, xs = np.where(cc_mask_crop)
    if xs.size < 40:
        return False

    # Kiểm tra mật độ: dấu tích là 2 cánh mảnh, mật độ diện tích hộp thấp
    fill_ratio = xs.size / float(w * h)
    if fill_ratio > 0.36:
        return False

    # Phân tích độ cao trung bình theo 3 dải cột: Trái (0..20%), Đáy (Vertex), Phải (80..100%)
    left_band = ys[xs <= max(2, int(w * 0.18))]
    right_band = ys[xs >= min(w - 2, int(w * 0.82))]
    if left_band.size == 0 or right_band.size == 0:
        return False

    y_left = float(np.median(left_band))
    y_right = float(np.min(right_band))
    # Tìm hoành độ của điểm thấp nhất (đỉnh nhọn dưới của chữ V lệch)
    bottom_mask = ys >= (h - max(4, int(h * 0.12)))
    x_bottom_med = float(np.median(xs[bottom_mask]))

    # Quy luật dấu tích ✓:
    # 1) Đỉnh phải cao hơn rõ rệt so với mỏm trái (y_right nhỏ hơn y_left)
    # 2) Đáy nhọn nằm giữa mỏm trái và đỉnh phải (0.15*w <= x_bottom <= 0.68*w)
    # 3) Giữa mỏm trái và cánh phải ở nửa trên là khoảng trống hình chữ V
    upper_mid = cc_mask_crop[: int(h * 0.42), int(w * 0.15) : int(w * 0.58)]
    upper_mid_empty = (np.count_nonzero(upper_mid) / max(1, upper_mid.size)) < 0.12

    is_v_tick = (
        (y_right <= h * 0.22)
        and (y_left >= h * 0.28)
        and (y_left <= h * 0.85)
        and (w * 0.14 <= x_bottom_med <= w * 0.68)
        and upper_mid_empty
    )
    if is_v_tick and color_class in ("teal", "green", "orange", "blue", "red"):
        return True
    # Nếu màu đen thì yêu cầu điều kiện chặt hơn để không nhầm với chữ V viết hoa
    if is_v_tick and (y_left - y_right >= h * 0.25) and (x_bottom_med <= w * 0.48):
        return True
    return False


def _boxes_overlap_area(a: Tuple[int, int, int, int], b: Tuple[int, int, int, int]) -> int:
    ix0 = max(a[0], b[0])
    iy0 = max(a[1], b[1])
    ix1 = min(a[2], b[2])
    iy1 = min(a[3], b[3])
    if ix1 <= ix0 or iy1 <= iy0:
        return 0
    return (ix1 - ix0) * (iy1 - iy0)


def _union_bbox(boxes: List[Tuple[int, int, int, int]]) -> Tuple[int, int, int, int]:
    return (
        min(b[0] for b in boxes),
        min(b[1] for b in boxes),
        max(b[2] for b in boxes),
        max(b[3] for b in boxes),
    )


def detach_touching_same_color_underlines(ink_u8: np.ndarray, img_bgr: np.ndarray) -> np.ndarray:
    """Nếu có nét gạch chân CÙNG MÀU bị dính nhẹ vào chân chữ (g, y, p, q),
    tách điểm tiếp xúc mảnh để gạch chân trở thành Connected Component độc lập (Tiêu chí S4).
    """
    h, w = ink_u8.shape
    modified = ink_u8.copy()
    num, labels, stats, _ = cv2.connectedComponentsWithStats(modified, connectivity=8)

    for cc_id in range(1, num):
        x, y, cw, ch, area = stats[cc_id]
        # Một dòng chữ bị dính gạch chân sẽ có chiều rộng lớn (>= 110px) và chiều cao của chữ + gạch (>= 45px)
        if cw < 110 or ch < 45 or ch > 180:
            continue
        crop = (labels[y : y + ch, x : x + cw] == cc_id).astype(np.uint8)
        bgr_crop = img_bgr[y : y + ch, x : x + cw]
        # Tuyệt đối không cắt vào hình minh họa có mảng tô màu đặc (ví dụ áo nhân vật nhỏ)
        if _has_enclosed_solid_fill(bgr_crop, crop.astype(bool)):
            continue
        # Chỉ xét phần 35% đáy của cụm
        band_y0 = int(ch * 0.62)
        bottom_band = crop[band_y0:, :]
        # Mở hình thái học theo phương ngang để dò thanh gạch chân dài >= 85px
        k_horiz = cv2.getStructuringElement(cv2.MORPH_RECT, (75, 1))
        horiz_bar = cv2.morphologyEx(bottom_band, cv2.MORPH_OPEN, k_horiz)
        if np.count_nonzero(horiz_bar) < 80:
            continue
        # Thanh gạch chân thật phải là nét mảnh (độ dày theo phương đứng <= 18px), không phải khối đặc
        bar_rows = np.where(horiz_bar.any(axis=1))[0]
        if bar_rows.size == 0 or (int(bar_rows.max()) - int(bar_rows.min()) + 1) > 18:
            continue
        cut_rel_y = band_y0 + int(bar_rows.min())
        cut_top = max(0, cut_rel_y - 2)
        cut_bot = min(ch, cut_rel_y + 1)
        # Chỉ cắt ở những cột mà ngay phía trên đó có nét chữ đi xuống
        bar_cols = np.where(horiz_bar.any(axis=0))[0]
        if bar_cols.size > 0:
            c0, c1 = int(bar_cols.min()), int(bar_cols.max())
            above_check = crop[max(0, cut_top - 4) : cut_top, c0 : c1 + 1].any(axis=0)
            cols_to_cut = np.where(above_check)[0] + c0
            for col_idx in cols_to_cut:
                c_left = max(0, col_idx - 1)
                c_right = min(cw, col_idx + 2)
                modified[y + cut_top : y + cut_bot, x + c_left : x + c_right] = 0

    return modified


def extract_ink_and_cc_table(img_bgr: np.ndarray, safe_zone_y: int = 868) -> Dict[str, Any]:
    """Trích xuất ma trận mực chuẩn xác và bảng thuộc tính toàn bộ Connected Components."""
    h, w = img_bgr.shape[:2]
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)

    # Kết hợp adaptive threshold + độ tối + độ bão hòa màu để bắt 100% nét màu sáng (cam/vàng/xanh) và nét mảnh
    thresh_adapt = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 15, 10
    )
    ink_raw = (thresh_adapt < 15) | (gray < 236) | (hsv[:, :, 1] > 22)

    # Lọc nhiễu hạt bụi đơn lẻ (< 5px) nhưng giữ nguyên vẹn mọi dấu chấm câu & dấu tiếng Việt
    raw_u8 = ink_raw.astype(np.uint8)
    raw_u8 = detach_touching_same_color_underlines(raw_u8, img_bgr)
    n0, lbl0, st0, _ = cv2.connectedComponentsWithStats(raw_u8, connectivity=8)
    clean_u8 = np.zeros_like(raw_u8)
    for i in range(1, n0):
        if st0[i, cv2.CC_STAT_AREA] >= 5:
            clean_u8[lbl0 == i] = 1

    num_cc, labels, stats, centroids = cv2.connectedComponentsWithStats(clean_u8, connectivity=8)

    ccs: Dict[int, Dict[str, Any]] = {}
    for cc_id in range(1, num_cc):
        x = int(stats[cc_id, cv2.CC_STAT_LEFT])
        y = int(stats[cc_id, cv2.CC_STAT_TOP])
        cw = int(stats[cc_id, cv2.CC_STAT_WIDTH])
        ch = int(stats[cc_id, cv2.CC_STAT_HEIGHT])
        area = int(stats[cc_id, cv2.CC_STAT_AREA])
        cx, cy = float(centroids[cc_id][0]), float(centroids[cc_id][1])

        mask_crop = labels[y : y + ch, x : x + cw] == cc_id
        hsv_crop = hsv[y : y + ch, x : x + cw]
        bgr_crop = img_bgr[y : y + ch, x : x + cw]

        color_cls = classify_cc_color(hsv_crop[mask_crop], bgr_crop[mask_crop])
        has_fill = _has_enclosed_solid_fill(bgr_crop, mask_crop)
        stroke_w, skel_len = _estimate_stroke_thickness_and_length(mask_crop)

        # Đếm số lỗ khép kín bên trong CC
        contours, hier = cv2.findContours(mask_crop.astype(np.uint8) * 255, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
        holes = 0
        max_hole_area = 0.0
        if hier is not None:
            for idx in range(len(contours)):
                if hier[0][idx][3] != -1:
                    ha = cv2.contourArea(contours[idx])
                    if ha >= 25:
                        holes += 1
                        max_hole_area = max(max_hole_area, ha)

        ccs[cc_id] = {
            "cc_id": cc_id,
            "x": x,
            "y": y,
            "w": cw,
            "h": ch,
            "x1": x + cw,
            "y1": y + ch,
            "bbox": (x, y, x + cw, y + ch),
            "area": area,
            "cx": cx,
            "cy": cy,
            "aspect": cw / max(1.0, float(ch)),
            "density": area / max(1.0, float(cw * ch)),
            "color_class": color_cls,
            "has_solid_fill": has_fill,
            "holes": holes,
            "max_hole_area": max_hole_area,
            "stroke_width": round(stroke_w, 2),
            "skel_len": round(skel_len, 1),
            "in_safe_zone_violation": (y + ch) > safe_zone_y,
            "is_checkmark": _is_checkmark_geometry(mask_crop, cw, ch, color_cls),
        }

    return {
        "width": w,
        "height": h,
        "ink_mask": clean_u8.astype(bool),
        "labels": labels,
        "ccs": ccs,
    }


def propose_atomic_candidates(img_bgr: np.ndarray, safe_zone_y: int = 868) -> Dict[str, Any]:
    """Phân tách toàn bộ ảnh thành các Ứng viên vùng nguyên tử (Atomic Candidates C01..Cn)
    đảm bảo 100% phủ mực, 0% xung đột quyền sở hữu CC, tách sạch từng dòng chữ và từng dấu nhấn.
    """
    table = extract_ink_and_cc_table(img_bgr, safe_zone_y=safe_zone_y)
    w_canvas, h_canvas = table["width"], table["height"]
    ccs: Dict[int, Dict[str, Any]] = table["ccs"]
    labels = table["labels"]

    assigned: Set[int] = set()
    raw_candidates: List[Dict[str, Any]] = []

    all_ids = sorted(ccs.keys())

    # ──────────────────────────────────────────────────────────────
    # TẦNG 1: KHUNG HỘP RỖNG (CONTAINER FRAMES) & KHOANH TRÒN ĐÁP ÁN (CIRCLE HIGHLIGHTS)
    # ──────────────────────────────────────────────────────────────
    for cid in all_ids:
        c = ccs[cid]
        if c["holes"] >= 1 and not c["has_solid_fill"] and c["density"] <= 0.26:
            if c["w"] >= 65 and c["h"] >= 42 and c["max_hole_area"] >= 0.42 * (c["w"] * c["h"]):
                # Đếm các CC độc lập nằm hoàn toàn bên trong lòng khung này
                pad_in = 6
                ix0, iy0, ix1, iy1 = c["x"] + pad_in, c["y"] + pad_in, c["x1"] - pad_in, c["y1"] - pad_in
                inner_ccs = [
                    oid for oid in all_ids
                    if oid != cid
                    and ccs[oid]["cx"] >= ix0 and ccs[oid]["cx"] <= ix1
                    and ccs[oid]["cy"] >= iy0 and ccs[oid]["cy"] <= iy1
                    and ccs[oid]["area"] >= 40
                ]
                if len(inner_ccs) >= 1:
                    # Khung lớn chứa bảng/thẻ (>= 240x140) -> container; vòng nhỏ quanh 1 từ/đáp án -> circle
                    if c["w"] >= 240 and c["h"] >= 140:
                        cand_type = "container"
                        role = "container"
                    else:
                        cand_type = "circle"
                        role = "accent"
                    raw_candidates.append({
                        "preliminary_type": cand_type,
                        "role": role,
                        "cc_ids": [cid],
                        "color_class": c["color_class"],
                    })
                    assigned.add(cid)

    # ──────────────────────────────────────────────────────────────
    # TẦNG 2: HÌNH MINH HỌA NGUYÊN KHỐI (COHESIVE ILLUSTRATIONS)
    # ──────────────────────────────────────────────────────────────
    illus_seed_ids: List[int] = []
    for cid in all_ids:
        if cid in assigned:
            continue
        c = ccs[cid]
        # Nhân vật / đồ vật minh họa có mảng tô màu đặc HOẶC cấu trúc nhiều ô khép kín kích thước lớn
        is_illus = (
            (c["has_solid_fill"] and c["area"] >= 2500 and c["w"] >= 70 and c["h"] >= 85)
            or (c["area"] >= 6500 and c["w"] >= 95 and c["h"] >= 120 and c["holes"] >= 3)
            or (c["area"] >= 12000 and c["w"] >= 110 and c["h"] >= 140)
        )
        if is_illus:
            illus_seed_ids.append(cid)

    # Gom các mảnh hình minh họa đứng chạm sát nhau (< 14px, ví dụ gia đình 4 người khoác vai nhau ở scene_01),
    # NHƯNG giữ tách biệt hoàn toàn nếu có khe trắng >= 20px (như Bố và Mẹ ở scene_02)!
    illus_clusters: List[List[int]] = []
    for sid in illus_seed_ids:
        placed = False
        sb = ccs[sid]["bbox"]
        for cluster in illus_clusters:
            for mid in cluster:
                mb = ccs[mid]["bbox"]
                dx = max(0, sb[0] - mb[2], mb[0] - sb[2])
                dy = max(0, sb[1] - mb[3], mb[1] - sb[3])
                if dx <= 16 and dy <= 16:
                    cluster.append(sid)
                    placed = True
                    break
            if placed:
                break
        if not placed:
            illus_clusters.append([sid])

    # Merge bắc cầu nếu 1 phần tử nối 2 cụm sát nhau
    merged_illus = True
    while merged_illus:
        merged_illus = False
        for i in range(len(illus_clusters)):
            for j in range(i + 1, len(illus_clusters)):
                touch = False
                for a_id in illus_clusters[i]:
                    for b_id in illus_clusters[j]:
                        ba, bb = ccs[a_id]["bbox"], ccs[b_id]["bbox"]
                        if max(0, ba[0] - bb[2], bb[0] - ba[2]) <= 16 and max(0, ba[1] - bb[3], bb[1] - ba[3]) <= 16:
                            touch = True
                            break
                    if touch:
                        break
                if touch:
                    illus_clusters[i].extend(illus_clusters.pop(j))
                    merged_illus = True
                    break
            if merged_illus:
                break

    for cluster in illus_clusters:
        for cid in cluster:
            assigned.add(cid)
        ux0, uy0, ux1, uy1 = _union_bbox([ccs[cid]["bbox"] for cid in cluster])
        # Hấp thụ toàn bộ các chi tiết nội vùng (mắt, lông mày, kính, miệng, má hồng cam, cúc áo, bàn chân...)
        # nằm lọt bên trong khung nhân vật (mở nhẹ 6px) để bảo toàn tuyệt đối tính nguyên khối (Tiêu chí S3)!
        absorbed = list(cluster)
        for oid in all_ids:
            if oid in assigned:
                continue
            oc = ccs[oid]
            if (
                oc["x"] >= ux0 - 6
                and oc["x1"] <= ux1 + 6
                and oc["y"] >= uy0 - 8
                and oc["y1"] <= uy1 + 8
                and oc["w"] <= (ux1 - ux0) * 0.85
            ):
                absorbed.append(oid)
                assigned.add(oid)

        # Hấp thụ các nét vệ tinh nhỏ vây quanh trực tiếp viền ngoài hình minh họa
        # (ví dụ: tia nắng quanh mặt trời, nét vẫy đuôi chú chó) với điều kiện sát hình hơn hẳn bất kỳ thân chữ nào
        # và không phải là ký tự/dấu nằm trong hàng chữ.
        for oid in all_ids:
            if oid in assigned:
                continue
            oc = ccs[oid]
            if oc["has_solid_fill"] or oc["area"] > 550 or max(oc["w"], oc["h"]) > 48:
                continue
            dx_il = max(0, oc["x"] - ux1, ux0 - oc["x1"])
            dy_il = max(0, oc["y"] - uy1, uy0 - oc["y1"])
            d_il = math.hypot(dx_il, dy_il)
            if d_il > 24.0:
                continue
            # Kiểm tra khoảng cách tới thân chữ lớn gần nhất (h >= 32, area >= 260) để không hút nhầm dấu tiếng Việt của dòng chữ sát bên
            nearest_text_d = float("inf")
            for tid in all_ids:
                if tid in assigned or tid == oid:
                    continue
                tc = ccs[tid]
                if tc["h"] >= 32 and tc["area"] >= 260 and tc["w"] <= 140 and not tc["has_solid_fill"]:
                    dx_t = max(0, oc["x"] - tc["x1"], tc["x"] - oc["x1"])
                    dy_t = max(0, oc["y"] - tc["y1"], tc["y"] - oc["y1"])
                    dt = math.hypot(dx_t, dy_t)
                    if dt < nearest_text_d:
                        nearest_text_d = dt
            if d_il < nearest_text_d - 4.0:
                absorbed.append(oid)
                assigned.add(oid)

        raw_candidates.append({
            "preliminary_type": "illustration",
            "role": "illustration",
            "cc_ids": sorted(absorbed),
            "color_class": "multicolor",
        })

    # ──────────────────────────────────────────────────────────────
    # TẦNG 3: KÝ HIỆU NHẤN MẠNH, GẠCH CHÂN, DẤU TÍCH & NGOẶC NỐI (TIÊU CHÍ S4)
    # ──────────────────────────────────────────────────────────────
    # Ước lượng chiều cao ký tự trung vị của các CC chữ tiềm năng để làm chuẩn tỷ lệ
    char_like_heights = [
        ccs[cid]["h"] for cid in all_ids
        if cid not in assigned and 24 <= ccs[cid]["h"] <= 140 and 10 <= ccs[cid]["w"] <= 115
    ]
    med_char_h = float(np.median(char_like_heights)) if char_like_heights else 52.0

    # 3A. Phát hiện Ngoặc gộp lớn / Đường phân cách / Mũi tên nối dài (Connectors / Brackets)
    for cid in all_ids:
        if cid in assigned:
            continue
        c = ccs[cid]
        if c["w"] >= 220 and c["aspect"] >= 3.2 and c["density"] <= 0.32 and not c["has_solid_fill"]:
            # Kiểm tra xem có phải là gạch chân ngay sát dưới một dòng chữ hay là ngoặc nối độc lập
            above_text = [
                oid for oid in all_ids
                if oid not in assigned and oid != cid
                and 22 <= ccs[oid]["h"] <= 125
                and not (ccs[oid]["x1"] < c["x"] or ccs[oid]["x"] > c["x1"])
                and -18 <= (c["y"] - ccs[oid]["y1"]) <= 22
            ]
            # Nếu nằm dưới 1 hàng chữ liên tục cùng chiều rộng và rất mỏng (h <= 34) -> đó là Underline!
            # Còn nếu có chiều cao uốn cong (h >= 38, ví dụ ngoặc nhọn { cao 67-76px) hoặc nối 2 cột xa nhau -> Connector!
            if c["h"] >= 38 or len(above_text) <= 2:
                raw_candidates.append({
                    "preliminary_type": "connector",
                    "role": "connector",
                    "cc_ids": [cid],
                    "color_class": c["color_class"],
                })
                assigned.add(cid)

    # 3B. Phát hiện Nét Gạch Chân Từ Khóa (Underlines — cả khác màu lẫn cùng màu chữ!)
    underline_ids: List[int] = []
    for cid in all_ids:
        if cid in assigned:
            continue
        c = ccs[cid]
        if c["w"] >= 52 and c["h"] <= 40 and c["aspect"] >= 3.2 and not c["has_solid_fill"] and c["holes"] == 0:
            # Có chữ nằm ngay phía trên nó (cho phép giao nhẹ với chân chữ y, g, p từ -28px tới +34px)
            above_chars = [
                oid for oid in all_ids
                if oid not in assigned and oid != cid
                and 20 <= ccs[oid]["h"] <= 140
                and ccs[oid]["aspect"] < 2.6
                and (min(ccs[oid]["x1"], c["x1"]) - max(ccs[oid]["x"], c["x"])) >= min(12, ccs[oid]["w"] * 0.4)
                and -30 <= (c["y"] - ccs[oid]["y1"]) <= 36
                and c["cy"] > ccs[oid]["cy"] + 12
            ]
            if len(above_chars) >= 1:
                underline_ids.append(cid)

    # Gộp các đoạn gạch chân thẳng hàng ngang bị ngắt quãng bởi chân chữ y/g/p (VD: dưới "family word.")
    underline_ids.sort(key=lambda i: ccs[i]["x"])
    underline_groups: List[List[int]] = []
    for uid in underline_ids:
        uc = ccs[uid]
        merged = False
        for grp in underline_groups:
            last = ccs[grp[-1]]
            if (
                uc["color_class"] == last["color_class"]
                and abs(uc["cy"] - last["cy"]) <= 14
                and 0 <= (uc["x"] - last["x1"]) <= 58
            ):
                grp.append(uid)
                merged = True
                break
        if not merged:
            underline_groups.append([uid])

    for grp in underline_groups:
        for uid in grp:
            assigned.add(uid)
        raw_candidates.append({
            "preliminary_type": "underline",
            "role": "accent",
            "cc_ids": sorted(grp),
            "color_class": ccs[grp[0]]["color_class"],
        })

    # 3C. Phát hiện Dấu Tích Đáp Án Đúng (Checkmark ✓)
    for cid in all_ids:
        if cid in assigned:
            continue
        c = ccs[cid]
        if c["is_checkmark"]:
            # Đảm bảo không phải một chữ cái nằm kẹp giữa từ tiếng Anh/Việt cùng màu
            same_line_same_color_neighbors = [
                oid for oid in all_ids
                if oid not in assigned and oid != cid
                and ccs[oid]["color_class"] == c["color_class"]
                and abs(ccs[oid]["cy"] - c["cy"]) <= 28
                and max(0, ccs[oid]["x"] - c["x1"], c["x"] - ccs[oid]["x1"]) <= 16
            ]
            if len(same_line_same_color_neighbors) == 0:
                raw_candidates.append({
                    "preliminary_type": "checkmark",
                    "role": "answer_reveal",
                    "cc_ids": [cid],
                    "color_class": c["color_class"],
                })
                assigned.add(cid)

    # 3D. Phát hiện Các Tia Nhấn / Ngôi Sao Trang Trí Màu Cam (Decorative Sparkles / Rays)
    # Lưu ý: Chỉ tách những CC màu cam nhỏ/mảnh KHÔNG phải chữ viết (nếu tiêu đề viết bằng chữ cam thì h lớn & xếp hàng ngang)
    orange_spark_ids: List[int] = []
    for cid in all_ids:
        if cid in assigned:
            continue
        c = ccs[cid]
        if c["color_class"] == "orange":
            # Kiểm tra xem có phải là từ màu cam (>= 3 ký tự xếp thẳng hàng ngang cùng baseline) hay tia/sao rời rạc
            same_row_orange = [
                oid for oid in all_ids
                if oid not in assigned and oid != cid
                and ccs[oid]["color_class"] == "orange"
                and abs(ccs[oid]["y1"] - c["y1"]) <= 8
                and abs(ccs[oid]["x"] - c["x"]) <= 180
                and 32 <= ccs[oid]["h"] <= 130
            ]
            if len(same_row_orange) < 2 and c["area"] <= 2200 and max(c["w"], c["h"]) <= 95:
                orange_spark_ids.append(cid)

    # Gom cụm các tia nhấn cam lân cận (khoảng cách <= 160px), NHƯNG tuyệt đối không gộp nếu hộp bao chung
    # đè vào bất kỳ hình minh họa hay khối chữ nào!
    existing_solid_boxes = [_union_bbox([ccs[i]["bbox"] for i in rc["cc_ids"]]) for rc in raw_candidates]
    spark_clusters: List[List[int]] = []
    for sid in sorted(orange_spark_ids, key=lambda i: (ccs[i]["x"], ccs[i]["y"])):
        placed = False
        sb = ccs[sid]["bbox"]
        for cl in spark_clusters:
            cb = _union_bbox([ccs[i]["bbox"] for i in cl])
            dx = max(0, sb[0] - cb[2], cb[0] - sb[2])
            dy = max(0, sb[1] - cb[3], cb[1] - sb[3])
            if dx <= 135 and dy <= 155:
                trial_box = _union_bbox([cb, sb])
                # Không gộp nếu hộp chữ nhật mới đè vào hình minh họa hoặc rộng quá 320px bắc ngang tiêu đề
                overlaps_illus = any(_boxes_overlap_area(trial_box, ib) > 0 for ib in existing_solid_boxes)
                if not overlaps_illus and (trial_box[2] - trial_box[0]) <= 280:
                    cl.append(sid)
                    placed = True
                    break
        if not placed:
            spark_clusters.append([sid])

    for cl in spark_clusters:
        for sid in cl:
            assigned.add(sid)
        raw_candidates.append({
            "preliminary_type": "accent",
            "role": "accent",
            "cc_ids": sorted(cl),
            "color_class": "orange",
        })

    # ──────────────────────────────────────────────────────────────
    # TẦNG 4: VĂN BẢN ĐƠN DÒNG & NEO DẤU TIẾNG VIỆT CÙNG MÀU (TIÊU CHÍ S1)
    # ──────────────────────────────────────────────────────────────
    remaining_ids = [cid for cid in all_ids if cid not in assigned]

    # Chia theo lớp màu mực để chữ tiếng Anh (Blue) và nghĩa tiếng Việt (Teal) KHÔNG BAO GIỜ gộp chung!
    by_color: Dict[str, List[int]] = {}
    for cid in remaining_ids:
        by_color.setdefault(ccs[cid]["color_class"], []).append(cid)

    for color_cls, cids in by_color.items():
        if not cids:
            continue

        heights = [ccs[i]["h"] for i in cids if ccs[i]["area"] >= 120]
        local_med_h = float(np.median(heights)) if heights else med_char_h

        base_ids: List[int] = []
        diacritic_ids: List[int] = []
        for cid in cids:
            c = ccs[cid]
            # Dấu tiếng Việt (^, ´, `, ?, ~, ., móc) hoặc dấu chấm câu (., i-dot) có chiều cao nhỏ hơn thân chữ
            is_small_mark = (
                (c["h"] < max(26.0, local_med_h * 0.48) and c["w"] < max(42.0, local_med_h * 0.85))
                or c["area"] < 260
            )
            if is_small_mark:
                diacritic_ids.append(cid)
            else:
                base_ids.append(cid)

        if not base_ids:
            # Nếu chỉ toàn các mảnh nhỏ cùng màu chưa gán -> tạo cụm độc lập theo khoảng cách
            base_ids = diacritic_ids
            diacritic_ids = []

        # Khởi tạo mỗi thân chữ cái là 1 CharUnit giữ biên Y GỐC của thân chữ (base_y0, base_y1)
        # -> Ngăn chặn hoàn toàn hiệu ứng dây chuyền l_max_y qua dấu tiếng Việt!
        char_units: Dict[int, Dict[str, Any]] = {}
        for bid in base_ids:
            bc = ccs[bid]
            char_units[bid] = {
                "lead_id": bid,
                "cc_ids": [bid],
                "base_x0": bc["x"],
                "base_y0": bc["y"],
                "base_x1": bc["x1"],
                "base_y1": bc["y1"],
                "base_h": bc["h"],
            }

        # Neo từng dấu tiếng Việt / dấu câu vào thân chữ cái cùng màu hợp lý nhất
        orphan_marks: List[int] = []
        # Ưu tiên neo các dấu gần thân chữ trước (ví dụ mũ ^ neo vào o trước, rồi dấu sắc ´ trên mũ ^ cũng neo về o)
        diacritic_ids.sort(key=lambda did: ccs[did]["y"], reverse=True)
        for did in diacritic_ids:
            dc = ccs[did]
            best_bid: Optional[int] = None
            best_cost = float("inf")
            for bid, unit in char_units.items():
                # Độ chồng lấn theo phương ngang X giữa dấu và thân chữ (hoặc dấu câu nằm ngay bên phải thân chữ)
                # Ràng buộc thêm khoảng cách so với khung thân chữ GỐC (base_x0..base_y1) để triệt tiêu hiệu ứng
                # dây chuyền leo thang (chaining) khi nhiều nét nhỏ xếp nối tiếp nhau (ví dụ các tia nắng).
                ux0, uy0, ux1, uy1 = _union_bbox([ccs[k]["bbox"] for k in unit["cc_ids"]])
                dx = max(0.0, float(dc["x"] - ux1), float(ux0 - dc["x1"]))
                dy = max(0.0, float(dc["y"] - uy1), float(uy0 - dc["y1"]))
                base_dx = max(0.0, float(dc["x"] - unit["base_x1"]), float(unit["base_x0"] - dc["x1"]))
                base_dy = max(0.0, float(dc["y"] - unit["base_y1"]), float(unit["base_y0"] - dc["y1"]))
                max_dy = max(44.0, local_med_h * 0.85)
                max_base_dy = max(48.0, float(unit["base_h"]) * 1.05)
                # Dấu trên đầu chữ / dấu nặng dưới chữ thường có dx <= 14, dy <= 42; dấu chấm cuối câu có dx <= 28, dy <= 12
                if dx <= 28.0 and dy <= max_dy and base_dx <= 34.0 and base_dy <= max_base_dy:
                    cost = dx * 2.4 + dy
                    if cost < best_cost:
                        best_cost = cost
                        best_bid = bid
            if best_bid is not None:
                char_units[best_bid]["cc_ids"].append(did)
            else:
                orphan_marks.append(did)

        for om in orphan_marks:
            oc = ccs[om]
            char_units[om] = {
                "lead_id": om,
                "cc_ids": [om],
                "base_x0": oc["x"],
                "base_y0": oc["y"],
                "base_x1": oc["x1"],
                "base_y1": oc["y1"],
                "base_h": oc["h"],
            }

        # Sắp xếp các CharUnits từ trên xuống dưới, trái sang phải theo phần lõi thân chữ
        units_list = sorted(char_units.values(), key=lambda u: (u["base_y0"], u["base_x0"]))

        # Tách dòng nghiêm ngặt dựa trên ĐỘ CHỒNG LẤN LÕI THÂN CHỮ (Base-Core Y Overlap)
        text_lines: List[List[Dict[str, Any]]] = []
        for u in units_list:
            placed_line = False
            for line in text_lines:
                # Tính dải Y trung vị của thân chữ trong dòng (KHÔNG dùng min/max toàn cục để chống hiệu ứng bắc cầu!)
                med_y0 = float(np.median([item["base_y0"] for item in line]))
                med_y1 = float(np.median([item["base_y1"] for item in line]))
                med_h = max(12.0, med_y1 - med_y0)

                ov_y = min(med_y1, float(u["base_y1"])) - max(med_y0, float(u["base_y0"]))
                # Chấp nhận chữ cùng dòng nếu lõi thân chữ giao nhau >= 28% chiều cao hoặc tâm Y lệch rất nhỏ (cho dấu '+', '-', '·')
                u_cy = (u["base_y0"] + u["base_y1"]) / 2.0
                line_cy = (med_y0 + med_y1) / 2.0
                if ov_y >= 0.28 * min(med_h, float(u["base_h"])) or abs(u_cy - line_cy) <= 0.34 * med_h:
                    line.append(u)
                    placed_line = True
                    break
            if not placed_line:
                text_lines.append([u])

        # Trong từng dòng ngang: tách thành các cụm từ độc lập nếu có khoảng trắng cột lớn (Horizontal Gutter)
        # Ví dụ: hai đáp án "mother" (x=522) và "sister" (x=997) nằm cùng Y nhưng cách nhau > 200px!
        for line in text_lines:
            line.sort(key=lambda u: u["base_x0"])
            line_med_h = float(np.median([u["base_h"] for u in line]))
            max_word_gap = max(58.0, line_med_h * 1.95)

            phrases: List[List[Dict[str, Any]]] = [[line[0]]]
            for u in line[1:]:
                prev_max_x1 = max(item["base_x1"] for item in phrases[-1])
                gap_x = float(u["base_x0"] - prev_max_x1)
                if gap_x > max_word_gap:
                    phrases.append([u])
                else:
                    phrases[-1].append(u)

            for phr in phrases:
                phr_cc_ids = sorted([cid for u in phr for cid in u["cc_ids"]])
                phr_box = _union_bbox([ccs[cid]["bbox"] for cid in phr_cc_ids])
                phr_h = phr_box[3] - phr_box[1]
                # Nhận diện sơ bộ tiêu đề lớn đầu trang (y < 200 và chiều cao chữ lớn >= 72px)
                is_header_title = phr_box[1] < 190 and phr_h >= 72
                raw_candidates.append({
                    "preliminary_type": "title" if is_header_title else "text",
                    "role": "title" if is_header_title else "text",
                    "cc_ids": phr_cc_ids,
                    "color_class": color_cls,
                })

    # ──────────────────────────────────────────────────────────────
    # TẦNG 5: CHUẨN HÓA BBOX KHÍT PIXEL, KHỬ CHỒNG LẤN BIÊN & ĐÁNH MÃ SET-OF-MARKS
    # ──────────────────────────────────────────────────────────────
    # Sắp xếp ứng viên theo thứ tự đọc tự nhiên (trên xuống dưới theo dải, trái sang phải; container đứng trước phần tử con)
    enriched: List[Dict[str, Any]] = []
    for rc in raw_candidates:
        cids = rc["cc_ids"]
        if not cids:
            continue
        tight_x0, tight_y0, tight_x1, tight_y1 = _union_bbox([ccs[i]["bbox"] for i in cids])
        ink_area = sum(ccs[i]["area"] for i in cids)
        skel_len = sum(ccs[i]["skel_len"] for i in cids)

        # Với các phần tử phân tán (accent nhiều tia rời hoặc underline 2 đoạn), lưu danh sách subRegions khít từng mảnh
        sub_regions = [
            {
                "x": max(0, ccs[i]["x"] - 2),
                "y": max(0, ccs[i]["y"] - 2),
                "width": min(w_canvas, ccs[i]["x1"] + 2) - max(0, ccs[i]["x"] - 2),
                "height": min(h_canvas, ccs[i]["y1"] + 2) - max(0, ccs[i]["y"] - 2),
            }
            for i in cids
        ]

        enriched.append({
            **rc,
            "tight_box": (tight_x0, tight_y0, tight_x1, tight_y1),
            "ink_area_px": int(ink_area),
            "skel_len_px": round(skel_len, 1),
            "sub_regions": sub_regions,
        })

    # Mở rộng padding 3px an toàn quanh hộp khít, sau đó cắt gọt phần đệm trắng nếu chạm hộp hàng xóm (0% Overlap!)
    pad = 3
    padded_boxes: List[List[int]] = []
    for item in enriched:
        x0, y0, x1, y1 = item["tight_box"]
        padded_boxes.append([
            max(0, x0 - pad),
            max(0, y0 - pad),
            min(w_canvas, x1 + pad),
            min(h_canvas, y1 + pad),
        ])

    n_cand = len(enriched)
    for i in range(n_cand):
        if enriched[i]["preliminary_type"] == "container":
            continue
        for j in range(i + 1, n_cand):
            if enriched[j]["preliminary_type"] == "container":
                continue
            bi, bj = padded_boxes[i], padded_boxes[j]
            if _boxes_overlap_area((bi[0], bi[1], bi[2], bi[3]), (bj[0], bj[1], bj[2], bj[3])) <= 0:
                continue
            ti, tj = enriched[i]["tight_box"], enriched[j]["tight_box"]
            # Nếu hộp khít pixel thực sự rời nhau theo trục Y -> chia đôi khe trắng giữa 2 hộp
            if ti[3] <= tj[1]:
                mid_y = (ti[3] + tj[1]) // 2
                bi[3] = min(bi[3], mid_y)
                bj[1] = max(bj[1], mid_y)
            elif tj[3] <= ti[1]:
                mid_y = (tj[3] + ti[1]) // 2
                bj[3] = min(bj[3], mid_y)
                bi[1] = max(bi[1], mid_y)
            # Nếu hộp khít rời nhau theo trục X -> chia đôi khe trắng ngang
            elif ti[2] <= tj[0]:
                mid_x = (ti[2] + tj[0]) // 2
                bi[2] = min(bi[2], mid_x)
                bj[0] = max(bj[0], mid_x)
            elif tj[2] <= ti[0]:
                mid_x = (tj[2] + ti[0]) // 2
                bj[2] = min(bj[2], mid_x)
                bi[0] = max(bi[0], mid_x)

    for i, item in enumerate(enriched):
        bx0, by0, bx1, by1 = padded_boxes[i]
        # Đảm bảo không bao giờ nhỏ hơn tight_box (Tiêu chí G3: Zero Boundary Clipping!)
        tx0, ty0, tx1, ty1 = item["tight_box"]
        fx0, fy0 = min(bx0, tx0), min(by0, ty0)
        fx1, fy1 = max(bx1, tx1), max(by1, ty1)
        item["region"] = {
            "x": int(fx0),
            "y": int(fy0),
            "width": int(max(4, fx1 - fx0)),
            "height": int(max(4, fy1 - fy0)),
        }

    # Sắp xếp thứ tự mã C01, C02... trực quan theo dải bố cục từ trên xuống dưới, trái sang phải
    def _sort_key(it: Dict[str, Any]) -> Tuple[int, int, int]:
        r = it["region"]
        band_y = r["y"] // 90
        type_prio = 0 if it["preliminary_type"] == "container" else 1
        return (band_y, type_prio, r["x"])

    enriched.sort(key=_sort_key)

    final_candidates: List[Dict[str, Any]] = []
    for idx, item in enumerate(enriched, start=1):
        cid_str = f"C{idx:02d}"
        r = item["region"]
        final_candidates.append({
            "candidateId": cid_str,
            "preliminaryType": item["preliminary_type"],
            "suggestedRole": item["role"],
            "colorClass": item["color_class"],
            "region": r,
            "ccIds": item["cc_ids"],
            "subRegions": item["sub_regions"] if len(item["sub_regions"]) > 1 else [r],
            "inkAreaPx": item["ink_area_px"],
            "skeletonLengthPx": item["skel_len_px"],
            "centroid": [
                round(r["x"] + r["width"] / 2.0, 1),
                round(r["y"] + r["height"] / 2.0, 1),
            ],
        })

    total_ink_px = int(np.count_nonzero(table["ink_mask"][:safe_zone_y, :]))
    covered_cc_ids = {cid for c in final_candidates for cid in c["ccIds"]}
    covered_ink_px = sum(ccs[cid]["area"] for cid in covered_cc_ids if not ccs[cid]["in_safe_zone_violation"])
    coverage_pct = 100.0 if total_ink_px == 0 else round(100.0 * covered_ink_px / total_ink_px, 3)

    return {
        "canvas": {"width": w_canvas, "height": h_canvas},
        "totalConnectedComponents": len(ccs),
        "inkCoveragePercent": min(100.0, coverage_pct),
        "safeZoneViolations": sum(1 for c in ccs.values() if c["in_safe_zone_violation"]),
        "candidates": final_candidates,
        "_internal_labels": labels,
        "_internal_ccs": ccs,
    }


def render_som_candidates_image(img_path: Path, candidates_data: Dict[str, Any], out_path: Path) -> None:
    """Vẽ ảnh bản đồ Set-of-Marks (scene_XX_candidates.png) sắc nét, chống đè nhãn 100%
    để các Subagent đa phương thức của Antigravity quan sát và gán ngữ nghĩa chuẩn xác.
    """
    img = Image.open(img_path).convert("RGBA")
    w_img, h_img = img.size
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    font = _find_system_font(16)

    palette = {
        "title": (37, 99, 235),        # Royal Blue
        "container": (100, 116, 139),  # Slate
        "illustration": (16, 185, 129),# Emerald
        "text": (59, 130, 246),        # Blue
        "underline": (234, 88, 12),    # Deep Orange
        "checkmark": (5, 150, 105),    # Green
        "circle": (217, 119, 6),       # Amber
        "connector": (124, 58, 237),   # Violet
        "accent": (245, 158, 11),      # Gold Orange
    }

    placed_tag_boxes: List[Tuple[int, int, int, int]] = []
    candidates = candidates_data.get("candidates", [])

    for cand in candidates:
        cid = cand["candidateId"]
        ptype = cand["preliminaryType"]
        r = cand["region"]
        x, y, w, h = r["x"], r["y"], r["width"], r["height"]
        rgb = palette.get(ptype, (59, 130, 246))

        if ptype == "container":
            draw.rectangle([x, y, x + w, y + h], outline=(*rgb, 235), width=3)
        elif ptype == "accent" and len(cand.get("subRegions", [])) > 1:
            for sr in cand["subRegions"]:
                sx, sy, sw, sh = sr["x"], sr["y"], sr["width"], sr["height"]
                draw.rectangle([sx, sy, sx + sw, sy + sh], fill=(*rgb, 32), outline=(*rgb, 210), width=2)
            draw.rectangle([x, y, x + w, y + h], outline=(*rgb, 120), width=1)
        else:
            draw.rectangle([x, y, x + w, y + h], fill=(*rgb, 28), outline=(*rgb, 235), width=2)

        tag_txt = f"{cid}:{ptype}"
        try:
            bbox_t = draw.textbbox((0, 0), tag_txt, font=font)
            tw = (bbox_t[2] - bbox_t[0]) + 10
            th = (bbox_t[3] - bbox_t[1]) + 6
        except Exception:
            tw = len(tag_txt) * 9 + 10
            th = 22

        # Tìm vị trí đặt nhãn không đè lên nhãn đã đặt trước đó
        candidate_positions = [
            (x, max(2, y - th - 2)),
            (min(w_img - tw - 2, x + w - tw), max(2, y - th - 2)),
            (x, min(h_img - th - 2, y + h + 2)),
            (max(2, x - tw - 4), y),
            (min(w_img - tw - 2, x + w + 4), y),
        ]
        chosen_tx, chosen_ty = candidate_positions[0]
        for tx, ty in candidate_positions:
            tbox = (tx, ty, tx + tw, ty + th)
            if all(_boxes_overlap_area(tbox, prev) == 0 for prev in placed_tag_boxes):
                chosen_tx, chosen_ty = tx, ty
                break

        placed_tag_boxes.append((chosen_tx, chosen_ty, chosen_tx + tw, chosen_ty + th))
        draw.rounded_rectangle(
            [chosen_tx, chosen_ty, chosen_tx + tw, chosen_ty + th],
            radius=4,
            fill=(*rgb, 238),
        )
        draw.text((chosen_tx + 5, chosen_ty + 2), tag_txt, fill=(255, 255, 255, 255), font=font)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.alpha_composite(img, overlay).convert("RGB").save(out_path, quality=95)


def process_scene_som(scene_dir: Path, safe_zone_y: int = 868) -> Dict[str, Any]:
    """Chạy bóc tách ứng viên nguyên tử cho 1 phân cảnh và lưu .candidates.json + _candidates.png."""
    scene_name = scene_dir.name
    img_path = scene_dir / f"{scene_name}.png"
    if not img_path.exists():
        raise FileNotFoundError(f"Không tìm thấy ảnh chuẩn hóa: {img_path}")

    img_bgr = _imread_unicode(img_path)
    som_data = propose_atomic_candidates(img_bgr, safe_zone_y=safe_zone_y)

    # Tách dữ liệu JSON sạch (bỏ mảng numpy nội bộ)
    export_data = {
        "sceneId": scene_name,
        "imagePath": img_path.name,
        "canvas": som_data["canvas"],
        "totalConnectedComponents": som_data["totalConnectedComponents"],
        "inkCoveragePercent": som_data["inkCoveragePercent"],
        "safeZoneViolations": som_data["safeZoneViolations"],
        "candidates": som_data["candidates"],
    }

    cand_json_path = scene_dir / f"{scene_name}.candidates.json"
    cand_img_path = scene_dir / f"{scene_name}_candidates.png"
    cand_json_path.write_text(json.dumps(export_data, indent=2, ensure_ascii=False), encoding="utf-8")
    render_som_candidates_image(img_path, export_data, cand_img_path)
    return export_data


def main() -> None:
    parser = argparse.ArgumentParser(description="AMSS v3.0 Micro-CV Candidate Segmenter (Zero API Key).")
    parser.add_argument("target", type=Path, help="Đường dẫn thư mục dự án (projects/<ten>) hoặc file ảnh đơn lẻ")
    parser.add_argument("--scenes", nargs="*", help="Chỉ chạy các scene cụ thể (VD: scene_01 scene_02)")
    args = parser.parse_args()

    target = args.target.resolve()
    if target.is_file():
        img_bgr = _imread_unicode(target)
        som_data = propose_atomic_candidates(img_bgr)
        export_data = {k: v for k, v in som_data.items() if not k.startswith("_internal_")}
        out_json = target.with_suffix(".candidates.json")
        out_img = target.parent / f"{target.stem}_candidates.png"
        out_json.write_text(json.dumps(export_data, indent=2, ensure_ascii=False), encoding="utf-8")
        render_som_candidates_image(target, export_data, out_img)
        print(f"✓ [{target.name}] Phát hiện {len(export_data['candidates'])} ứng viên nguyên tử (Phủ mực: {export_data['inkCoveragePercent']}%)")
        return

    scenes_dir = target / "scenes" if (target / "scenes").exists() else (Path(__file__).resolve().parent.parent / "projects" / target.name / "scenes")
    if not scenes_dir.exists():
        print(f"❌ Không tìm thấy thư mục scenes tại: {scenes_dir}")
        sys.exit(1)

    scene_dirs = sorted([d for d in scenes_dir.iterdir() if d.is_dir() and d.name.startswith("scene_")])
    if args.scenes:
        wanted = set(args.scenes)
        scene_dirs = [d for d in scene_dirs if d.name in wanted]

    for s_dir in scene_dirs:
        res = process_scene_som(s_dir)
        print(
            f"  ✓ [{s_dir.name}] Đã tách {len(res['candidates'])} ứng viên nguyên tử "
            f"(CCs={res['totalConnectedComponents']}, Coverage={res['inkCoveragePercent']}%) -> {s_dir.name}_candidates.png"
        )


if __name__ == "__main__":
    main()
