#!/usr/bin/env python3
"""
scripts/annotation_validator.py
Cổng Kiểm Thử Định Lượng 13 Tiêu Chí & Tự Tinh Chỉnh Vòng 2 (AMSS v3.0 QA Gate).

Kiểm định và tự động sửa lỗi (Auto-Refinement Pass 2) trên 4 nhóm tiêu chí:
  I. Hình học & Không gian:
     - G1: Độ phủ nét mực toàn cảnh >= 99.8% (0 CC mồ côi >= 12px).
     - G2: 0% xung đột pixel mực & 0% chồng lấn khung trái phép giữa các vùng không phải container.
     - G3: Ôm khít nét mực & 0% cắt lẹm Connected Component ở biên.
     - G4: Tuân thủ vùng an toàn phụ đề đáy (Subtitle Safe Zone Y <= 868).
  II. Độ mịn Ngữ nghĩa & Ký hiệu nhấn mạnh:
     - S1: Đơn dòng văn bản & tách song ngữ 100% (tôn trọng chỉnh tay khi có cờ manualLocked - Lựa chọn A).
     - S2: Thuần nhất loại thực thể (không trộn container + nội dung, không trộn hình + chữ).
     - S3: Tính nguyên khối của hình minh họa (không bỏ rơi chi tiết nội vùng mắt, kính, má hồng...).
     - S4: Tách độc lập 100% dấu gạch chân (underline), dấu tích (✓), khoanh tròn (circle), ngoặc/mũi tên, tia nhấn.
  III. Quỹ đạo Nét bút Nội vùng:
     - P1: Mô phỏng đường đi bút 0 nhảy dòng (Line Alternation = 0) & hướng đi ký hiệu tự nhiên.
     - P2: Vận tốc đi bút tự nhiên (tránh vẽ tia nhỏ kéo dài bất thường hoặc vẽ câu dài quá gấp).
  IV. Thứ tự Sư phạm & Đồng bộ Âm thanh:
     - T1: Container luôn vẽ trước phần tử con bên trong; giữ trật tự hợp lý trong cùng nhịp.
     - T2: Khóa bảo mật đáp án (answer_reveal / checkmark ✓) chỉ vẽ sau nhịp nghỉ [PAUSE] / đếm ngược.
     - T3: Đơn điệu thời gian không đè tay vẽ (endMs[i] <= startMs[i+1]), khung đầu trắng sạch, giữ khung cuối.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import cv2
import numpy as np

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

import micro_cv_segmenter as mcv  # noqa: E402


ANSWER_REVEAL_PATTERNS = re.compile(
    r"(đáp\s*án\s*là|câu\s*trả\s*lời\s*đúng|chính\s*xác|correct\s*answer|answer\s*is)",
    re.IGNORECASE,
)
PAUSE_OR_THINK_PATTERNS = re.compile(
    r"(giây\s*để\s*nghĩ|suy\s*nghĩ|một\.\.\.\s*hai|1\.\.\.\s*2|\[pause|think\s*for)",
    re.IGNORECASE,
)


def _rect_tuple(region: Dict[str, Any]) -> Tuple[int, int, int, int]:
    x = int(region.get("x", 0))
    y = int(region.get("y", 0))
    w = int(region.get("width", 0))
    h = int(region.get("height", 0))
    return (x, y, x + w, y + h)


def _boxes_intersect(a: Tuple[int, int, int, int], b: Tuple[int, int, int, int]) -> int:
    ix0 = max(a[0], b[0])
    iy0 = max(a[1], b[1])
    ix1 = min(a[2], b[2])
    iy1 = min(a[3], b[3])
    if ix1 <= ix0 or iy1 <= iy0:
        return 0
    return (ix1 - ix0) * (iy1 - iy0)


def _box_contains(outer: Tuple[int, int, int, int], inner: Tuple[int, int, int, int], tol: int = 8) -> bool:
    return (
        inner[0] >= outer[0] - tol
        and inner[1] >= outer[1] - tol
        and inner[2] <= outer[2] + tol
        and inner[3] <= outer[3] + tol
    )


def _union_ccs_bbox(cc_ids: List[int], ccs: Dict[int, Dict[str, Any]]) -> Tuple[int, int, int, int]:
    xs0 = [ccs[i]["x"] for i in cc_ids]
    ys0 = [ccs[i]["y"] for i in cc_ids]
    xs1 = [ccs[i]["x1"] for i in cc_ids]
    ys1 = [ccs[i]["y1"] for i in cc_ids]
    return (min(xs0), min(ys0), max(xs1), max(ys1))


def assign_exclusive_ccs_to_elements(
    elements: List[Dict[str, Any]],
    table: Dict[str, Any],
    safe_zone_y: int = 868,
) -> Dict[int, List[int]]:
    """Gán độc quyền từng Connected Component cho đúng 1 element:
    - Nếu element đã có sẵn `ccIds` hợp lệ từ tầng Set-of-Marks -> ưu tiên giữ nguyên!
    - Với các CC chưa có chủ (hoặc khi tải file annotation cũ / chỉnh tay từ trình duyệt):
      gán cho element có độ phủ pixel lớn nhất (ưu tiên hộp đặc hiệu nhỏ hơn nếu bằng nhau;
      khung `container` chỉ nhận đúng viền ngoài chứ không nuốt phần tử con bên trong).
    """
    ccs = table["ccs"]
    labels = table["labels"]
    n_elems = len(elements)
    elem_ccs: Dict[int, List[int]] = {i: [] for i in range(n_elems)}
    claimed: Set[int] = set()

    # 1. Tôn trọng ccIds có sẵn (nếu chưa bị trùng lặp)
    for idx, el in enumerate(elements):
        preset = el.get("ccIds")
        if isinstance(preset, list) and preset:
            valid = [int(cid) for cid in preset if int(cid) in ccs and int(cid) not in claimed]
            elem_ccs[idx].extend(valid)
            claimed.update(valid)

    # 2. Gán các CC còn lại (nằm trên vùng an toàn Y <= safe_zone_y)
    rects = [_rect_tuple(el.get("region", {})) for el in elements]
    areas = [max(1, (r[2] - r[0]) * (r[3] - r[1])) for r in rects]

    for cid, c in ccs.items():
        if cid in claimed or c["in_safe_zone_violation"]:
            continue
        if c["area"] < 8:
            continue

        cx, cy = c["cx"], c["cy"]
        mask_crop = labels[c["y"] : c["y1"], c["x"] : c["x1"]] == cid

        best_idx = -1
        best_score = (-1, 0)
        for idx, el in enumerate(elements):
            rx0, ry0, rx1, ry1 = rects[idx]
            ix0, iy0 = max(c["x"], rx0), max(c["y"], ry0)
            ix1, iy1 = min(c["x1"], rx1), min(c["y1"], ry1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue

            sub_m = mask_crop[iy0 - c["y"] : iy1 - c["y"], ix0 - c["x"] : ix1 - c["x"]]
            ov_px = int(np.count_nonzero(sub_m))
            if ov_px <= 0:
                continue

            el_type = (el.get("elementType") or el.get("type") or "").lower()
            # Container chỉ nhận CC đường khung lớn bao sát biên của chính nó
            if el_type == "container":
                is_frame_loop = (
                    abs(c["x"] - rx0) <= 20 and abs(c["y"] - ry0) <= 20
                    and abs(c["x1"] - rx1) <= 20 and abs(c["y1"] - ry1) <= 20
                )
                if not is_frame_loop:
                    continue

            score = (ov_px, -areas[idx])
            if score > best_score:
                best_score = score
                best_idx = idx

        # Nếu nằm sát mép ngoài hộp (ví dụ dấu tiếng Việt bị hộp cũ cắt hụt) -> tìm hộp gần nhất <= 45px
        if best_idx == -1 and n_elems > 0:
            best_dist = float("inf")
            for idx, el in enumerate(elements):
                el_type = (el.get("elementType") or el.get("type") or "").lower()
                if el_type == "container":
                    continue
                rx0, ry0, rx1, ry1 = rects[idx]
                dx = max(rx0 - cx, 0.0, cx - rx1)
                dy = max(ry0 - cy, 0.0, cy - ry1)
                d = math.hypot(dx, dy)
                if d < best_dist:
                    best_dist = d
                    best_idx = idx
            if best_dist > 45.0:
                best_idx = -1

        if best_idx != -1:
            elem_ccs[best_idx].append(cid)
            claimed.add(cid)

    for idx in elem_ccs:
        elem_ccs[idx] = sorted(set(elem_ccs[idx]))
    return elem_ccs


def _analyze_text_lines_in_ccs(
    cc_ids: List[int],
    ccs: Dict[int, Dict[str, Any]],
) -> List[List[int]]:
    """Kiểm tra xem tập CC của một vùng `text` đang chứa mấy dòng văn bản / mấy lớp màu chữ (Tiêu chí S1).
    Trả về danh sách các nhóm `cc_ids` theo từng dòng từ trên xuống dưới.
    """
    if len(cc_ids) <= 1:
        return [cc_ids] if cc_ids else []

    # 1. Tách theo nhóm màu vai trò chữ nếu vùng trộn cả chữ tiếng Anh (blue/black) và nghĩa tiếng Việt (teal)
    by_color: Dict[str, List[int]] = {}
    for cid in cc_ids:
        col = ccs[cid]["color_class"]
        # Gom các màu phụ hiếm vào nhóm chính gần nhất nếu chỉ có 1 dấu nhỏ
        by_color.setdefault(col, []).append(cid)

    # Nếu có một nhóm màu chỉ chứa 1 mảnh cực nhỏ (< 120px) do khử răng cưa, gộp vào nhóm màu lớn nhất
    major_colors = {k: v for k, v in by_color.items() if sum(ccs[i]["area"] for i in v) >= 220}
    if len(major_colors) >= 2:
        minor_ids = [i for k, v in by_color.items() if k not in major_colors for i in v]
        largest_col = max(major_colors.keys(), key=lambda k: sum(ccs[i]["area"] for i in major_colors[k]))
        major_colors[largest_col].extend(minor_ids)
        color_groups = list(major_colors.values())
    else:
        color_groups = [cc_ids]

    all_lines: List[List[int]] = []
    for grp in color_groups:
        heights = [ccs[i]["h"] for i in grp if ccs[i]["area"] >= 120]
        med_h = float(np.median(heights)) if heights else 45.0

        bases = [i for i in grp if not (ccs[i]["h"] < max(25.0, med_h * 0.48) or ccs[i]["area"] < 250)]
        marks = [i for i in grp if i not in bases]
        if not bases:
            all_lines.append(sorted(grp))
            continue

        units: Dict[int, List[int]] = {b: [b] for b in bases}
        for m_id in sorted(marks, key=lambda x: ccs[x]["y"], reverse=True):
            mc = ccs[m_id]
            best_b = min(
                bases,
                key=lambda b: (
                    max(0.0, float(mc["x"] - ccs[b]["x1"]), float(ccs[b]["x"] - mc["x1"])) * 2.4
                    + max(0.0, float(mc["y"] - ccs[b]["y1"]), float(ccs[b]["y"] - mc["y1"]))
                ),
            )
            units[best_b].append(m_id)

        sorted_bases = sorted(bases, key=lambda b: (ccs[b]["y"], ccs[b]["x"]))
        lines_b: List[List[int]] = []
        for b in sorted_bases:
            placed = False
            for lb in lines_b:
                med_y0 = float(np.median([ccs[x]["y"] for x in lb]))
                med_y1 = float(np.median([ccs[x]["y1"] for x in lb]))
                lh = max(12.0, med_y1 - med_y0)
                ov = min(med_y1, float(ccs[b]["y1"])) - max(med_y0, float(ccs[b]["y"]))
                b_cy = ccs[b]["cy"]
                l_cy = (med_y0 + med_y1) / 2.0
                if ov >= 0.26 * min(lh, float(ccs[b]["h"])) or abs(b_cy - l_cy) <= 0.34 * lh:
                    lb.append(b)
                    placed = True
                    break
            if not placed:
                lines_b.append([b])

        for lb in lines_b:
            line_cids = sorted([cid for b in lb for cid in units[b]])
            all_lines.append(line_cids)

    all_lines.sort(key=lambda l: min(ccs[i]["y"] for i in l))
    return all_lines


def _detect_swallowed_emphasis_marks(
    cc_ids: List[int],
    ccs: Dict[int, Dict[str, Any]],
    el_type: str,
) -> Tuple[List[int], List[Dict[str, Any]]]:
    """Kiểm tra xem một vùng `text`/`title` có nuốt nhầm dấu gạch chân (underline),
    dấu tích (✓), vòng khoanh tròn hay tia nhấn cam không (Tiêu chí S4).
    Trả về: (remaining_text_cc_ids, extracted_emphasis_items).
    """
    if el_type not in ("text", "title") or len(cc_ids) <= 1:
        return cc_ids, []

    extracted: List[Dict[str, Any]] = []
    peeled: Set[int] = set()

    # 1. Tách nét gạch chân nằm ở đáy vùng chữ (w >= 52, aspect >= 3.2, h <= 40)
    underline_cids: List[int] = []
    other_cids = [i for i in cc_ids]
    for cid in cc_ids:
        c = ccs[cid]
        if c["w"] >= 52 and c["h"] <= 40 and c["aspect"] >= 3.2 and not c["has_solid_fill"] and c["holes"] == 0:
            above = [
                oid for oid in other_cids
                if oid != cid and 20 <= ccs[oid]["h"] <= 140 and ccs[oid]["cy"] < c["cy"] - 10
            ]
            if len(above) >= 1:
                underline_cids.append(cid)
                peeled.add(cid)

    if underline_cids:
        extracted.append({
            "elementType": "underline",
            "action": "highlight",
            "label_suffix": "Gạch chân nhấn mạnh",
            "ccIds": sorted(underline_cids),
        })

    # 2. Tách dấu tích đáp án đúng (✓) bị gộp nhầm vào chữ phương án
    for cid in cc_ids:
        if cid in peeled:
            continue
        if ccs[cid]["is_checkmark"]:
            rem_colors = {ccs[o]["color_class"] for o in cc_ids if o != cid and o not in peeled}
            if ccs[cid]["color_class"] not in rem_colors or len(cc_ids) > 2:
                peeled.add(cid)
                extracted.append({
                    "elementType": "checkmark",
                    "action": "highlight",
                    "label_suffix": "Dấu tích đáp án",
                    "ccIds": [cid],
                })

    # 3. Tách các tia/ngôi sao màu cam bị gộp nhầm vào tiêu đề chữ đen/xanh
    non_orange_area = sum(ccs[i]["area"] for i in cc_ids if i not in peeled and ccs[i]["color_class"] != "orange")
    if non_orange_area >= 800:
        spark_cids = [
            i for i in cc_ids
            if i not in peeled and ccs[i]["color_class"] == "orange" and ccs[i]["area"] <= 2200
        ]
        if spark_cids:
            peeled.update(spark_cids)
            extracted.append({
                "elementType": "accent",
                "action": "highlight",
                "label_suffix": "Tia nhấn tiêu đề",
                "ccIds": sorted(spark_cids),
            })

    keep_cids = [i for i in cc_ids if i not in peeled]
    if not keep_cids:
        # Nếu bóc xong rỗng phần chữ thì trả nguyên trạng
        return cc_ids, []
    return keep_cids, extracted


def _simulate_line_alternations(cc_ids: List[int], ccs: Dict[int, Dict[str, Any]]) -> int:
    """Mô phỏng luồng viết của các cụm ký tự trong 1 vùng `text`:
    Nếu vùng chứa >= 2 dòng thực sự nhưng thứ tự X bị trộn xen kẽ giữa các dòng -> đếm số lần nhảy dòng.
    Khi dùng thuật toán phân dòng Core-Body mới (trong stream_render.py đã nâng cấp),
    các dòng được vẽ tuần tự dứt điểm nên số lần nhảy qua lại giữa dòng trên & dòng dưới phải bằng 0.
    Hàm này kiểm tra xem có CC thân chữ nào bị gộp sai dòng gây nhảy Y đột ngột (> 0.65 * line_h rồi quay lại) không.
    """
    lines = _analyze_text_lines_in_ccs(cc_ids, ccs)
    if len(lines) <= 1:
        return 0
    # Kiểm tra giữa các dòng đã tách có bị chồng chéo dải thân chữ không
    alternations = 0
    line_bands = []
    for ln in lines:
        heights = [ccs[i]["h"] for i in ln if ccs[i]["area"] >= 120]
        med_h = float(np.median(heights)) if heights else 40.0
        bases = [i for i in ln if ccs[i]["h"] >= med_h * 0.48] or ln
        y0 = float(np.median([ccs[i]["y"] for i in bases]))
        y1 = float(np.median([ccs[i]["y1"] for i in bases]))
        line_bands.append((y0, y1))

    for i in range(len(line_bands) - 1):
        if line_bands[i][1] > line_bands[i + 1][0] + 8:
            alternations += 1
    return alternations


def _find_quiz_answer_gate_ms(cues: List[Dict[str, Any]]) -> Optional[int]:
    """Xác định mốc thời gian bắt đầu công bố đáp án sau nhịp nghỉ [PAUSE] hoặc đếm ngược (nếu cảnh là Quiz)."""
    if not cues:
        return None
    has_pause_cue = False
    for idx, c in enumerate(cues):
        txt = c.get("text", "")
        if PAUSE_OR_THINK_PATTERNS.search(txt):
            has_pause_cue = True
        if idx > 0 and (c["startMs"] - cues[idx - 1]["endMs"]) >= 1800:
            has_pause_cue = True
        if ANSWER_REVEAL_PATTERNS.search(txt) and (has_pause_cue or idx >= 2):
            return int(c["startMs"])
    return None


def auto_refine_annotation(
    annotation: Dict[str, Any],
    img_bgr: np.ndarray,
    cues: Optional[List[Dict[str, Any]]] = None,
    respect_manual: bool = True,
    safe_zone_y: int = 868,
) -> Dict[str, Any]:
    """Vòng 2 (Pass-2 Auto-Refiner): Tự động sửa triệt để các vi phạm trong danh sách elements
    để đạt chuẩn 13/13 tiêu chí trước khi kết xuất.
    """
    table = mcv.extract_ink_and_cc_table(img_bgr, safe_zone_y=safe_zone_y)
    w_canvas, h_canvas = table["width"], table["height"]
    ccs = table["ccs"]
    cues = cues or []
    total_dur = int(annotation.get("sceneDurationMs", 15000))
    if cues:
        total_dur = max(total_dur, int(max(c["endMs"] for c in cues) + 800))

    elements = [dict(el) for el in annotation.get("elements", [])]
    if not elements:
        return annotation

    # 1. Gán độc quyền Connected Components (G1 + G2)
    elem_ccs = assign_exclusive_ccs_to_elements(elements, table, safe_zone_y=safe_zone_y)

    # 2. Hấp thụ các CC nội vùng bị rơi ra ngoài vào đúng `illustration` chứa nó (S3) & thu gom CC mồ côi (G1)
    claimed = {cid for cids in elem_ccs.values() for cid in cids}
    illus_indices = [
        idx for idx, el in enumerate(elements)
        if (el.get("elementType") or el.get("type") or "").lower() in ("illustration", "colored_image")
        and elem_ccs[idx]
    ]
    for i_idx in illus_indices:
        ux0, uy0, ux1, uy1 = _union_ccs_bbox(elem_ccs[i_idx], ccs)
        # Kiểm tra cả các CC đang bị gán nhầm sang vùng khác dù nằm trọn trong lòng nhân vật
        for cid, c in ccs.items():
            if c["in_safe_zone_violation"]:
                continue
            if (
                c["x"] >= ux0 - 5 and c["x1"] <= ux1 + 5
                and c["y"] >= uy0 - 6 and c["y1"] <= uy1 + 6
                and c["w"] <= (ux1 - ux0) * 0.85
            ):
                if cid not in elem_ccs[i_idx]:
                    for other_idx in elem_ccs:
                        if cid in elem_ccs[other_idx]:
                            elem_ccs[other_idx].remove(cid)
                    elem_ccs[i_idx].append(cid)
                    claimed.add(cid)

    # Gán nốt mọi CC mồ côi >= 10px chưa có chủ vào phần tử phi-container gần nhất (G1: 100% Coverage)
    for cid, c in ccs.items():
        if cid in claimed or c["in_safe_zone_violation"] or c["area"] < 10:
            continue
        non_cont = [
            idx for idx in range(len(elements))
            if (elements[idx].get("elementType") or "").lower() != "container" and elem_ccs[idx]
        ]
        if non_cont:
            best_i = min(
                non_cont,
                key=lambda idx: min(
                    math.hypot(c["cx"] - ccs[k]["cx"], c["cy"] - ccs[k]["cy"])
                    for k in elem_ccs[idx]
                ),
            )
            min_d = min(math.hypot(c["cx"] - ccs[k]["cx"], c["cy"] - ccs[k]["cy"]) for k in elem_ccs[best_i])
            if min_d <= 65.0:
                elem_ccs[best_i].append(cid)
                claimed.add(cid)
            else:
                # Tạo element accent độc lập cho cụm nét bị bỏ sót ở cuối cảnh
                new_idx = len(elements)
                elements.append({
                    "id": f"el-auto-orphan-{cid}",
                    "sequence": new_idx + 1,
                    "label": "Chi tiết bổ sung",
                    "elementType": "accent",
                    "type": "accent",
                    "colorMode": "auto",
                    "action": "highlight",
                    "region": {"x": c["x"], "y": c["y"], "width": c["w"], "height": c["h"]},
                    "reveal": {"startMs": max(200, total_dur - 2200), "durationMs": 700},
                })
                elem_ccs[new_idx] = [cid]
                claimed.add(cid)

    # 3. Bóc tách các dấu gạch chân / dấu tích / tia cam bị nuốt trong vùng chữ (S4)
    #    VÀ Tách các vùng chữ đa dòng / đa màu thành từng dòng đơn (S1 - tôn trọng manualLocked nếu Lựa chọn A!)
    expanded_elements: List[Dict[str, Any]] = []
    for idx, el in enumerate(elements):
        cids = sorted(set(elem_ccs.get(idx, [])))
        if not cids:
            # Nếu là vùng rỗng không chứa nét mực nào -> loại bỏ để không làm đứng bút vô nghĩa
            continue

        is_manual = bool(el.get("manualLocked")) and respect_manual
        el_type = (el.get("elementType") or el.get("type") or "text").lower()
        rev = dict(el.get("reveal", {}))
        start_ms = int(rev.get("startMs", 300))
        dur_ms = max(400, int(rev.get("durationMs", 1200)))

        if not is_manual and el_type in ("text", "title"):
            text_cids, peeled_marks = _detect_swallowed_emphasis_marks(cids, ccs, el_type)
            lines = _analyze_text_lines_in_ccs(text_cids, ccs)
        else:
            text_cids, peeled_marks = cids, []
            lines = [text_cids]

        total_pieces = len(lines) + len(peeled_marks)
        if total_pieces == 1 and not peeled_marks:
            el_copy = dict(el)
            el_copy["ccIds"] = lines[0]
            expanded_elements.append(el_copy)
        else:
            # Chia thời lượng tỷ lệ theo căn bậc hai chiều dài nét xương để nhịp vẽ tự nhiên
            piece_defs: List[Tuple[str, str, str, List[int]]] = []
            base_label = el.get("label", "Text")
            parts_lbl = [p.strip() for p in base_label.split("/") if p.strip()]
            for li, ln_cids in enumerate(lines):
                if len(lines) > 1 and li < len(parts_lbl):
                    sub_lbl = parts_lbl[li]
                elif len(lines) > 1:
                    sub_lbl = f"{base_label} (dòng {li + 1})"
                else:
                    sub_lbl = base_label
                piece_type = el_type if li == 0 else "text"
                piece_defs.append((sub_lbl, piece_type, "write_text", ln_cids))

            for pm in peeled_marks:
                piece_defs.append((
                    f"{pm['label_suffix']} ({base_label})",
                    pm["elementType"],
                    pm["action"],
                    pm["ccIds"],
                ))

            weights = [max(6.0, math.sqrt(sum(ccs[k]["skel_len"] for k in p_cids))) for _, _, _, p_cids in piece_defs]
            w_sum = sum(weights)
            cur_t = start_ms
            for pi, (p_lbl, p_type, p_act, p_cids) in enumerate(piece_defs):
                p_dur = max(380, int(round(dur_ms * weights[pi] / w_sum)))
                if pi == len(piece_defs) - 1:
                    p_dur = max(380, (start_ms + dur_ms) - cur_t)
                new_rev = dict(rev)
                new_rev["startMs"] = cur_t
                new_rev["durationMs"] = p_dur
                expanded_elements.append({
                    **el,
                    "id": f"{el.get('id', 'el')}-p{pi + 1}",
                    "label": p_lbl,
                    "elementType": p_type,
                    "type": p_type,
                    "action": p_act,
                    "ccIds": p_cids,
                    "reveal": new_rev,
                })
                cur_t += p_dur

    # 4. Cập nhật Region ôm khít 100% CCs + SubRegions + Khử chồng lấn biên (G2 & G3)
    tight_boxes: List[Tuple[int, int, int, int]] = []
    padded_boxes: List[List[int]] = []
    pad = 3
    for el in expanded_elements:
        cids = el["ccIds"]
        tx0, ty0, tx1, ty1 = _union_ccs_bbox(cids, ccs)
        tight_boxes.append((tx0, ty0, tx1, ty1))
        padded_boxes.append([
            max(0, tx0 - pad),
            max(0, ty0 - pad),
            min(w_canvas, tx1 + pad),
            min(h_canvas, ty1 + pad),
        ])

    n_exp = len(expanded_elements)
    for i in range(n_exp):
        ti_type = (expanded_elements[i].get("elementType") or "").lower()
        if ti_type == "container":
            continue
        for j in range(i + 1, n_exp):
            tj_type = (expanded_elements[j].get("elementType") or "").lower()
            if tj_type == "container":
                continue
            bi, bj = padded_boxes[i], padded_boxes[j]
            if _boxes_intersect((bi[0], bi[1], bi[2], bi[3]), (bj[0], bj[1], bj[2], bj[3])) <= 0:
                continue
            ti, tj = tight_boxes[i], tight_boxes[j]
            if ti[3] <= tj[1]:
                mid_y = (ti[3] + tj[1]) // 2
                bi[3] = min(bi[3], mid_y)
                bj[1] = max(bj[1], mid_y)
            elif tj[3] <= ti[1]:
                mid_y = (tj[3] + ti[1]) // 2
                bj[3] = min(bj[3], mid_y)
                bi[1] = max(bi[1], mid_y)
            elif ti[2] <= tj[0]:
                mid_x = (ti[2] + tj[0]) // 2
                bi[2] = min(bi[2], mid_x)
                bj[0] = max(bj[0], mid_x)
            elif tj[2] <= ti[0]:
                mid_x = (tj[2] + ti[0]) // 2
                bj[2] = min(bj[2], mid_x)
                bi[0] = max(bi[0], mid_x)

    for i, el in enumerate(expanded_elements):
        cids = el["ccIds"]
        tx0, ty0, tx1, ty1 = tight_boxes[i]
        bx0, by0, bx1, by1 = padded_boxes[i]
        # Bảo toàn G3: Không bao giờ cắt vào pixel mực thật của CC thuộc phần tử này
        fx0, fy0 = min(bx0, tx0), min(by0, ty0)
        fx1, fy1 = max(bx1, tx1), max(by1, ty1)
        if not (bool(el.get("manualLocked")) and respect_manual):
            el["region"] = {
                "x": int(fx0),
                "y": int(fy0),
                "width": int(max(4, fx1 - fx0)),
                "height": int(max(4, fy1 - fy0)),
            }
        el["subRegions"] = [
            {
                "x": max(0, ccs[cid]["x"] - 2),
                "y": max(0, ccs[cid]["y"] - 2),
                "width": min(w_canvas, ccs[cid]["x1"] + 2) - max(0, ccs[cid]["x"] - 2),
                "height": min(h_canvas, ccs[cid]["y1"] + 2) - max(0, ccs[cid]["y"] - 2),
            }
            for cid in cids
        ]
        el["skeletonLengthPx"] = round(sum(ccs[cid]["skel_len"] for cid in cids), 1)

    # 5. Đảm bảo Thứ tự Sư phạm T1 (Container luôn đứng trước các phần tử con nằm trong lòng nó)
    expanded_elements.sort(key=lambda e: (int(e.get("reveal", {}).get("startMs", 0)), int(e.get("sequence", 1))))
    for i in range(n_exp):
        if (expanded_elements[i].get("elementType") or "").lower() == "container":
            c_rect = _rect_tuple(expanded_elements[i]["region"])
            # Tìm phần tử con xuất hiện sớm nhất nằm trong container này
            earliest_child_idx = None
            for j in range(i):
                j_rect = _rect_tuple(expanded_elements[j]["region"])
                if _box_contains(c_rect, j_rect, tol=12):
                    earliest_child_idx = j
                    break
            if earliest_child_idx is not None:
                cont_el = expanded_elements.pop(i)
                child_start = int(expanded_elements[earliest_child_idx]["reveal"]["startMs"])
                cont_el["reveal"]["startMs"] = max(160, child_start - 500)
                cont_el["reveal"]["durationMs"] = min(int(cont_el["reveal"]["durationMs"]), 650)
                expanded_elements.insert(earliest_child_idx, cont_el)

    # 6. Khóa bảo mật đáp án Quiz T2 + Cân đối Vận tốc đi bút P2 + Đơn điệu thời gian T3
    answer_gate_ms = _find_quiz_answer_gate_ms(cues)
    cur_clock = 180
    for i, el in enumerate(expanded_elements):
        rev = el.setdefault("reveal", {})
        el_type = (el.get("elementType") or el.get("type") or "text").lower()
        role = (el.get("role") or "").lower()
        lbl_low = el.get("label", "").lower()

        start_ms = max(cur_clock, int(rev.get("startMs", cur_clock)))
        dur_ms = max(380, int(rev.get("durationMs", 900)))

        # T2: Nếu là đáp án / dấu tích ✓ trong cảnh có Quiz Pause -> tuyệt đối không bắt đầu trước answer_gate_ms!
        is_answer_elem = (
            el_type == "checkmark"
            or role == "answer_reveal"
            or "checkmark" in lbl_low
            or "đáp án" in lbl_low
            or "dấu tích" in lbl_low
        )
        if answer_gate_ms is not None and is_answer_elem and start_ms < answer_gate_ms:
            start_ms = answer_gate_ms

        # P2: Cân đối vận tốc đi bút tự nhiên (tránh 2 tia nhỏ xíu vẽ mất 3.3 giây!)
        skel_len = float(el.get("skeletonLengthPx") or 120.0)
        if el_type in ("accent", "checkmark", "underline", "circle", "connector", "arrow"):
            max_natural_dur = int(max(480.0, min(1450.0, 320.0 + skel_len * 2.2)))
            if dur_ms > max_natural_dur:
                dur_ms = max_natural_dur

        # Giới hạn để không lấn qua thời gian giữ khung cuối cảnh (T3)
        latest_allowed_end = max(start_ms + 360, total_dur - 550 * (n_exp - i))
        if start_ms + dur_ms > total_dur - 550:
            if not cues:
                total_dur = start_ms + dur_ms + 1200
            else:
                # Thu gọn nhẹ thời gian vẽ để kịp kết thúc trước mốc giữ khung cuối
                avail = max(360, (total_dur - 550) - start_ms)
                dur_ms = min(dur_ms, avail)

        rev["startMs"] = int(start_ms)
        rev["durationMs"] = int(dur_ms)
        cur_clock = int(start_ms + dur_ms + 40)
        el["sequence"] = i + 1
        el["id"] = f"el-{i + 1:02d}-{re.sub(r'^el-\\d+-', '', str(el.get('id', 'obj')))}"

    # Nếu tổng thời gian bị sát nút ở các cảnh rất dày đặc, nén nhẹ khoảng nghỉ để giữ end-gaze >= 500ms
    if expanded_elements and (expanded_elements[-1]["reveal"]["startMs"] + expanded_elements[-1]["reveal"]["durationMs"] > total_dur - 500):
        overflow = (expanded_elements[-1]["reveal"]["startMs"] + expanded_elements[-1]["reveal"]["durationMs"]) - (total_dur - 550)
        if overflow > 0 and cues:
            scale = max(0.65, (total_dur - 750) / max(1, expanded_elements[-1]["reveal"]["startMs"] + expanded_elements[-1]["reveal"]["durationMs"]))
            t_cursor = max(160, int(expanded_elements[0]["reveal"]["startMs"] * scale))
            for el in expanded_elements:
                s0 = int(el["reveal"]["startMs"] * scale)
                el_type = (el.get("elementType") or "").lower()
                is_ans = el_type == "checkmark" or "checkmark" in el.get("label", "").lower() or "dấu tích" in el.get("label", "").lower()
                if answer_gate_ms is not None and is_ans:
                    s0 = max(s0, answer_gate_ms)
                s_new = max(t_cursor, s0)
                d_new = max(350, int(el["reveal"]["durationMs"] * scale))
                el["reveal"]["startMs"] = s_new
                el["reveal"]["durationMs"] = d_new
                t_cursor = s_new + d_new + 20

    refined = dict(annotation)
    refined["sceneDurationMs"] = total_dur
    refined["canvas"] = {"width": w_canvas, "height": h_canvas}
    refined["elements"] = expanded_elements
    return refined


def validate_annotation(
    annotation: Dict[str, Any],
    img_bgr: np.ndarray,
    cues: Optional[List[Dict[str, Any]]] = None,
    respect_manual: bool = True,
    safe_zone_y: int = 868,
) -> Dict[str, Any]:
    """Đánh giá độc lập toàn bộ 13 tiêu chí phân vùng (G1-G4, S1-S4, P1-P2, T1-T3)."""
    table = mcv.extract_ink_and_cc_table(img_bgr, safe_zone_y=safe_zone_y)
    ccs = table["ccs"]
    elements = annotation.get("elements", [])
    cues = cues or []
    total_dur = int(annotation.get("sceneDurationMs", 15000))

    elem_ccs = assign_exclusive_ccs_to_elements(elements, table, safe_zone_y=safe_zone_y)
    criteria: Dict[str, Dict[str, Any]] = {}

    # G1: Độ phủ nét mực >= 99.8%
    valid_ccs = {cid: c for cid, c in ccs.items() if not c["in_safe_zone_violation"] and c["area"] >= 10}
    total_ink = sum(c["area"] for c in valid_ccs.values())
    covered_ids = {cid for cids in elem_ccs.values() for cid in cids if cid in valid_ccs}
    covered_ink = sum(valid_ccs[cid]["area"] for cid in covered_ids)
    cov_pct = 100.0 if total_ink == 0 else round(100.0 * covered_ink / total_ink, 3)
    orphans = [cid for cid in valid_ccs if cid not in covered_ids]
    criteria["G1_ink_coverage"] = {
        "passed": cov_pct >= 99.8 and len(orphans) == 0,
        "coveragePercent": cov_pct,
        "orphanCcCount": len(orphans),
    }

    # G2: 0% xung đột pixel mực & 0% chồng lấn khung trái phép trên pixel mực hàng xóm
    all_assigned_list = [cid for cids in elem_ccs.values() for cid in cids]
    pixel_conflicts = len(all_assigned_list) - len(set(all_assigned_list))
    illegal_box_overlaps = []
    for i in range(len(elements)):
        ti = (elements[i].get("elementType") or "").lower()
        if ti == "container":
            continue
        has_explicit_subs_i = bool(elements[i].get("subRegions"))
        subs_i = [_rect_tuple(sr) for sr in (elements[i].get("subRegions") or [elements[i]["region"]])]
        for j in range(i + 1, len(elements)):
            tj = (elements[j].get("elementType") or "").lower()
            if tj == "container":
                continue
            has_explicit_subs_j = bool(elements[j].get("subRegions"))
            subs_j = [_rect_tuple(sr) for sr in (elements[j].get("subRegions") or [elements[j]["region"]])]
            sub_ov = sum(_boxes_intersect(si, sj) for si in subs_i for sj in subs_j)
            if sub_ov > 0:
                if not (has_explicit_subs_i and has_explicit_subs_j):
                    illegal_box_overlaps.append((elements[i]["id"], elements[j]["id"], sub_ov))
                else:
                    cids_i = elem_ccs.get(i, [])
                    cids_j = elem_ccs.get(j, [])
                    cc_box_ov = sum(
                        _boxes_intersect(ccs[ci]["bbox"], ccs[cj]["bbox"])
                        for ci in cids_i for cj in cids_j
                    )
                    if cc_box_ov > 0 and not ({ti, tj} & {"underline", "connector", "circle", "accent"}):
                        illegal_box_overlaps.append((elements[i]["id"], elements[j]["id"], cc_box_ov))

    criteria["G2_zero_overlap"] = {
        "passed": pixel_conflicts == 0 and len(illegal_box_overlaps) == 0,
        "pixelConflicts": pixel_conflicts,
        "illegalOverlaps": illegal_box_overlaps,
    }

    # G3: Ôm khít & 0% cắt lẹm biên
    clipped = []
    for i, el in enumerate(elements):
        r = _rect_tuple(el["region"])
        for cid in elem_ccs.get(i, []):
            cb = ccs[cid]["bbox"]
            if not _box_contains(r, cb, tol=1):
                clipped.append((el["id"], cid))
    criteria["G3_tight_fit_zero_clipping"] = {
        "passed": len(clipped) == 0,
        "clippedComponents": len(clipped),
    }

    # G4: Subtitle Safe Zone
    bottom_violations = [
        cid for cid in covered_ids if ccs[cid]["y1"] > safe_zone_y
    ]
    criteria["G4_subtitle_safe_zone"] = {
        "passed": len(bottom_violations) == 0,
        "violatingComponents": len(bottom_violations),
    }

    # S1: Đơn dòng văn bản & tách song ngữ
    multiline_violations = []
    for i, el in enumerate(elements):
        if respect_manual and el.get("manualLocked"):
            continue
        et = (el.get("elementType") or el.get("type") or "").lower()
        if et in ("text", "title"):
            lines = _analyze_text_lines_in_ccs(elem_ccs.get(i, []), ccs)
            if len(lines) > 1:
                multiline_violations.append((el["id"], el.get("label"), len(lines)))
    criteria["S1_single_line_text"] = {
        "passed": len(multiline_violations) == 0,
        "violations": multiline_violations,
    }

    # S2: Thuần nhất thực thể (không gộp hình minh họa lớn + chữ ngoài)
    impure_entities = []
    for i, el in enumerate(elements):
        et = (el.get("elementType") or el.get("type") or "").lower()
        cids = elem_ccs.get(i, [])
        if et in ("text", "title"):
            if any(
                ccs[cid]["has_solid_fill"] and ccs[cid]["area"] >= 7500 and min(ccs[cid]["w"], ccs[cid]["h"]) >= 95
                for cid in cids
            ):
                impure_entities.append(el["id"])
    criteria["S2_entity_purity"] = {
        "passed": len(impure_entities) == 0,
        "impureElements": impure_entities,
    }

    # S3: Tính nguyên khối của hình minh họa
    leaked_illus_parts = []
    for i, el in enumerate(elements):
        et = (el.get("elementType") or el.get("type") or "").lower()
        if et in ("illustration", "colored_image") and elem_ccs.get(i):
            ux0, uy0, ux1, uy1 = _union_ccs_bbox(elem_ccs[i], ccs)
            for cid, c in valid_ccs.items():
                if (
                    c["x"] >= ux0 + 2 and c["x1"] <= ux1 - 2
                    and c["y"] >= uy0 + 2 and c["y1"] <= uy1 - 2
                    and cid not in elem_ccs[i]
                ):
                    leaked_illus_parts.append((el["id"], cid))
    criteria["S3_illustration_cohesiveness"] = {
        "passed": len(leaked_illus_parts) == 0,
        "leakedInternalParts": len(leaked_illus_parts),
    }

    # S4: Tách độc lập 100% dấu gạch chân, dấu tích ✓, khoanh tròn, tia cam
    swallowed_marks = []
    for i, el in enumerate(elements):
        if respect_manual and el.get("manualLocked"):
            continue
        et = (el.get("elementType") or el.get("type") or "").lower()
        if et in ("text", "title"):
            _, peeled = _detect_swallowed_emphasis_marks(elem_ccs.get(i, []), ccs, et)
            if peeled:
                swallowed_marks.append((el["id"], [p["elementType"] for p in peeled]))
    criteria["S4_emphasis_marks_isolation"] = {
        "passed": len(swallowed_marks) == 0,
        "swallowedMarks": swallowed_marks,
    }

    # P1: Không nhảy dòng / Hướng đi bút tự nhiên
    jump_errors = []
    for i, el in enumerate(elements):
        et = (el.get("elementType") or el.get("type") or "").lower()
        if et in ("text", "title"):
            alts = _simulate_line_alternations(elem_ccs.get(i, []), ccs)
            if alts > 0:
                jump_errors.append((el["id"], alts))
    criteria["P1_zero_pen_jump"] = {
        "passed": len(jump_errors) == 0,
        "jumpViolations": jump_errors,
    }

    # P2: Vận tốc đi bút tự nhiên
    velocity_anomalies = []
    for i, el in enumerate(elements):
        dur = max(1, int(el.get("reveal", {}).get("durationMs", 1000)))
        et = (el.get("elementType") or "").lower()
        skel = sum(ccs[cid]["skel_len"] for cid in elem_ccs.get(i, []))
        if dur < 300 or (et in ("accent", "checkmark", "underline") and skel < 180 and dur > 1800):
            velocity_anomalies.append((el["id"], round(skel, 1), dur))
    criteria["P2_natural_pen_velocity"] = {
        "passed": len(velocity_anomalies) == 0,
        "anomalies": velocity_anomalies,
    }

    # T1: Container đứng trước phần tử con
    order_violations = []
    for i, el in enumerate(elements):
        if (el.get("elementType") or "").lower() == "container":
            crect = _rect_tuple(el["region"])
            for j in range(i):
                if _box_contains(crect, _rect_tuple(elements[j]["region"]), tol=12):
                    order_violations.append((el["id"], elements[j]["id"]))
    criteria["T1_pedagogical_sequence"] = {
        "passed": len(order_violations) == 0,
        "containerOrderViolations": order_violations,
    }

    # T2: Khóa bảo mật đáp án sau nhịp nghỉ Quiz
    gate_ms = _find_quiz_answer_gate_ms(cues)
    quiz_leaks = []
    if gate_ms is not None:
        for el in elements:
            et = (el.get("elementType") or "").lower()
            lbl = el.get("label", "").lower()
            if et == "checkmark" or (el.get("role") or "").lower() == "answer_reveal" or "checkmark" in lbl or "dấu tích" in lbl:
                if int(el.get("reveal", {}).get("startMs", 0)) < gate_ms:
                    quiz_leaks.append((el["id"], el["reveal"]["startMs"], gate_ms))
    criteria["T2_quiz_pause_gate"] = {
        "passed": len(quiz_leaks) == 0,
        "answerGateMs": gate_ms,
        "prematureAnswerLeaks": quiz_leaks,
    }

    # T3: Đơn điệu thời gian & giữ khung kết
    time_overlaps = []
    starts_clean = True
    ends_with_gaze = True
    if elements:
        first_start = int(elements[0].get("reveal", {}).get("startMs", 0))
        starts_clean = first_start >= 140
        for i in range(len(elements) - 1):
            e_end = int(elements[i]["reveal"]["startMs"]) + int(elements[i]["reveal"]["durationMs"])
            n_start = int(elements[i + 1]["reveal"]["startMs"])
            if e_end > n_start + 5:
                time_overlaps.append((elements[i]["id"], elements[i + 1]["id"], e_end, n_start))
        last_end = int(elements[-1]["reveal"]["startMs"]) + int(elements[-1]["reveal"]["durationMs"])
        ends_with_gaze = last_end <= total_dur - 400
    criteria["T3_temporal_monotonicity"] = {
        "passed": starts_clean and ends_with_gaze and len(time_overlaps) == 0,
        "cleanWhiteFirstFrame": starts_clean,
        "hasEndGazeHold": ends_with_gaze,
        "temporalOverlaps": time_overlaps,
    }

    passed_count = sum(1 for v in criteria.values() if v["passed"])
    return {
        "sceneId": annotation.get("sceneId", "unknown"),
        "passedAll": passed_count == len(criteria),
        "score": f"{passed_count}/{len(criteria)}",
        "elementCount": len(elements),
        "criteria": criteria,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Kiểm thử 13 tiêu chí phân vùng & Tự tinh chỉnh Vòng 2.")
    parser.add_argument("target", type=Path, help="Thư mục dự án (projects/<ten>) hoặc file .annotation.json")
    parser.add_argument("--auto-fix", action="store_true", help="Tự động sửa lỗi Vòng 2 và ghi lại annotation.json")
    parser.add_argument("--force-split-manual", action="store_true", help="Bỏ qua cờ manualLocked (mặc định tôn trọng chỉnh tay - Lựa chọn A)")
    args = parser.parse_args()

    respect_manual = not args.force_split_manual
    target = args.target.resolve()

    scene_Pairs: List[Tuple[Path, Path, Optional[Path]]] = []
    if target.is_file() and target.name.endswith(".json"):
        s_dir = target.parent
        stem = target.name.replace(".annotation.json", "")
        img_p = s_dir / f"{stem}.png"
        cues_p = s_dir / "timing_cues.json"
        scene_Pairs.append((img_p, target, cues_p if cues_p.exists() else None))
    else:
        scenes_dir = target / "scenes" if (target / "scenes").exists() else (_SCRIPT_DIR.parent / "projects" / target.name / "scenes")
        for s_dir in sorted(scenes_dir.iterdir()):
            if s_dir.is_dir() and s_dir.name.startswith("scene_"):
                img_p = s_dir / f"{s_dir.name}.png"
                ann_p = s_dir / f"{s_dir.name}.annotation.json"
                cues_p = s_dir / "timing_cues.json"
                if img_p.exists() and ann_p.exists():
                    scene_Pairs.append((img_p, ann_p, cues_p if cues_p.exists() else None))

    if not scene_Pairs:
        print("❌ Không tìm thấy cặp ảnh + annotation.json nào để kiểm định!")
        sys.exit(1)

    all_ok = True
    for img_p, ann_p, cues_p in scene_Pairs:
        img_bgr = mcv._imread_unicode(img_p)
        ann = json.loads(ann_p.read_text(encoding="utf-8"))
        cues = json.loads(cues_p.read_text(encoding="utf-8")).get("cues", []) if cues_p else []

        report_before = validate_annotation(ann, img_bgr, cues=cues, respect_manual=respect_manual)
        if args.auto_fix and not report_before["passedAll"]:
            ann = auto_refine_annotation(ann, img_bgr, cues=cues, respect_manual=respect_manual)
            ann_p.write_text(json.dumps(ann, indent=2, ensure_ascii=False), encoding="utf-8")
            report_after = validate_annotation(ann, img_bgr, cues=cues, respect_manual=respect_manual)
            qa_path = ann_p.with_name(f"{ann.get('sceneId', img_p.stem)}.qa_report.json")
            qa_path.write_text(json.dumps(report_after, indent=2, ensure_ascii=False), encoding="utf-8")
            status_icon = "✅" if report_after["passedAll"] else "⚠️"
            print(
                f"  {status_icon} [{ann['sceneId']}] Vòng 1: {report_before['score']} -> "
                f"Sau Auto-Fix Vòng 2: {report_after['score']} ({report_after['elementCount']} elements)"
            )
            if not report_after["passedAll"]:
                all_ok = False
                for k, v in report_after["criteria"].items():
                    if not v["passed"]:
                        print(f"     ✗ Chưa đạt {k}: {v}")
        else:
            qa_path = ann_p.with_name(f"{ann.get('sceneId', img_p.stem)}.qa_report.json")
            qa_path.write_text(json.dumps(report_before, indent=2, ensure_ascii=False), encoding="utf-8")
            status_icon = "✅" if report_before["passedAll"] else "❌"
            print(f"  {status_icon} [{ann.get('sceneId', img_p.stem)}] Điểm kiểm định: {report_before['score']} ({report_before['elementCount']} elements)")
            if not report_before["passedAll"]:
                all_ok = False
                for k, v in report_before["criteria"].items():
                    if not v["passed"]:
                        print(f"     ✗ Vi phạm {k}: {v}")

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
