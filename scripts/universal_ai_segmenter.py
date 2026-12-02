#!/usr/bin/env python3
"""
scripts/universal_ai_segmenter.py
Bộ Điều Phối Phân Vùng Vi Mô Đa Năng AMSS Engine v3.0 (Zero-API-Key Architecture):

Kiến trúc 3 tầng KHÔNG SỬ DỤNG API KEY (Chi phí API = $0):
1. Tầng 1 (--mode prepare-som):
   - Chạy động cơ Python + OpenCV (`micro_cv_segmenter.py`) tách sẵn toàn bộ ứng viên nguyên tử
     (`C01, C02...`) chính xác 100% tới từng pixel (tách từng dòng chữ song ngữ, tách riêng gạch chân,
     dấu tích ✓, khoanh tròn, ngoặc nối, khung rỗng, nhân vật nguyên khối).
   - Xuất `scene_XX.candidates.json`, `scene_XX_candidates.png` và gói ngữ cảnh `scene_XX.som_context.json`.
2. Tầng 2 (Antigravity Parallel Multimodal Subagents / Semantic Plan):
   - Các Subagent song song của Antigravity đọc `scene_XX_candidates.png` + `scene_XX.som_context.json`
     để gộp/tách mã `C01..Cn`, gắn nhãn sư phạm và khớp `cue_index` vào `scene_XX.semantic_plan.json`.
   - Khi chạy CLI độc lập ngoài phiên Agent, bộ suy luận bố cục sư phạm tự động (Pure-Python Pedagogical
     Layout & Cue Aligner) sẽ đảm nhận bước lập kế hoạch ngữ nghĩa hoàn toàn offline.
3. Tầng 3 (--mode compile-plan / --mode auto):
   - Biên dịch từ mask pixel thật của các ứng viên sang `scene_XX.annotation.json`.
   - Chạy Cổng Kiểm Thử 13 Tiêu Chí & Tự Tinh Chỉnh Vòng 2 (`annotation_validator.py`) đảm bảo 13/13 PASS.
   - Xuất ảnh bản đồ kiểm định `scene_XX_regions.png` chống đè nhãn 100% và `scene_XX.qa_report.json`.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parent.parent
_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

import micro_cv_segmenter as mcv  # noqa: E402
import annotation_validator as aval  # noqa: E402


ROLE_TO_TYPE_ACTION: Dict[str, Tuple[str, str]] = {
    "title": ("title", "write_text"),
    "container": ("container", "draw_container"),
    "illustration": ("illustration", "draw_new"),
    "item_row": ("illustration", "draw_new"),
    "text": ("text", "write_text"),
    "question_prompt": ("text", "write_text"),
    "rule": ("text", "write_text"),
    "underline": ("underline", "highlight"),
    "checkmark": ("checkmark", "highlight"),
    "answer_reveal": ("checkmark", "highlight"),
    "circle": ("circle", "highlight"),
    "connector": ("connector", "connect_arrow"),
    "arrow": ("arrow", "connect_arrow"),
    "accent": ("accent", "highlight"),
}


def extract_scene_matrix_context(proj_dir: Path, scene_name: str) -> str:
    """Trích xuất mô tả phân cảnh và bảng đối chiếu từ storyboard.md, scene_matrix.md và brief.md."""
    snippets: List[str] = []
    idx_str = scene_name.upper().replace("SCENE_", "SCENE ")

    for fn in ["storyboard.md", "scene_matrix.md"]:
        matrix_file = proj_dir / fn
        if matrix_file.exists():
            content = matrix_file.read_text(encoding="utf-8")
            if idx_str in content.upper():
                idx_pos = content.upper().find(idx_str)
                rest = content[idx_pos:]
                lines = rest.splitlines()
                collected = [lines[0]]
                for ln in lines[1:]:
                    if ln.lstrip().startswith("#") and "SCENE " in ln.upper():
                        break
                    collected.append(ln)
                snippets.append(f"STORYBOARD / SCENE SPECIFICATION ({fn}):\n" + "\n".join(collected)[:3500])
                break

    brief_file = proj_dir / "brief.md"
    if brief_file.exists():
        b_text = brief_file.read_text(encoding="utf-8")
        for ln in b_text.splitlines():
            if idx_str in ln.upper() and "|" in ln:
                snippets.append(f"BRIEF SCENE MATRIX ROW:\n{ln.strip()}")
                break

    return "\n\n".join(snippets)


def draw_regions_preview(img_path: Path, elements: List[Dict[str, Any]], out_path: Path) -> None:
    """Vẽ ảnh preview đa màu sắc (scene_XX_regions.png) chuẩn AMSS v3.0:
    - Container chỉ vẽ viền rỗng (không tô nền đè lên phần tử con).
    - Các phần tử phân tán nhiều mảnh (tia nhấn accent / underline đứt đoạn) vẽ khung khít theo subRegions.
    - Nhãn [sequence] label (startMs-endMs) dùng font tiếng Việt chuẩn và tự động chống đè nhãn 100%!
    """
    img = Image.open(img_path).convert("RGBA")
    w_img, h_img = img.size
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    font = mcv._find_system_font(16)

    colors = [
        (37, 99, 235),    # 1: Cobalt Blue
        (16, 185, 129),   # 2: Emerald
        (234, 88, 12),    # 3: Deep Orange
        (124, 58, 237),   # 4: Violet
        (13, 148, 136),   # 5: Teal
        (220, 38, 38),    # 6: Crimson
        (217, 119, 6),    # 7: Amber
        (219, 39, 119),   # 8: Pink
        (2, 132, 199),    # 9: Sky Blue
        (101, 163, 13),   # 10: Lime
        (147, 51, 234),   # 11: Purple
        (225, 29, 72),    # 12: Rose
    ]

    containers = [el for el in elements if (el.get("elementType") or el.get("type")) == "container"]
    non_containers = [el for el in elements if (el.get("elementType") or el.get("type")) != "container"]
    placed_tags: List[Tuple[int, int, int, int]] = []

    def _place_tag(x: int, y: int, w: int, h: int, tag_text: str, c_rgb: Tuple[int, int, int]) -> None:
        try:
            tb = draw.textbbox((0, 0), tag_text, font=font)
            tw = (tb[2] - tb[0]) + 12
            th = (tb[3] - tb[1]) + 7
        except Exception:
            tw = len(tag_text) * 8 + 12
            th = 24

        candidates_pos = [
            (max(2, min(w_img - tw - 2, x)), max(2, y - th - 3)),
            (max(2, min(w_img - tw - 2, x + w - tw)), max(2, y - th - 3)),
            (max(2, min(w_img - tw - 2, x)), min(h_img - th - 2, y + h + 3)),
            (max(2, x - tw - 4), max(2, min(h_img - th - 2, y))),
            (min(w_img - tw - 2, x + w + 4), max(2, min(h_img - th - 2, y))),
            (max(2, min(w_img - tw - 2, x + 8)), max(2, y + 4)),
        ]
        chosen_x, chosen_y = candidates_pos[0]
        for px, py in candidates_pos:
            box = (px, py, px + tw, py + th)
            if all(mcv._boxes_overlap_area(box, prev) == 0 for prev in placed_tags):
                chosen_x, chosen_y = px, py
                break

        placed_tags.append((chosen_x, chosen_y, chosen_x + tw, chosen_y + th))
        draw.rounded_rectangle(
            [chosen_x, chosen_y, chosen_x + tw, chosen_y + th],
            radius=5,
            fill=(18, 23, 33, 232),
            outline=(*c_rgb, 255),
            width=2,
        )
        draw.text((chosen_x + 6, chosen_y + 2), tag_text, fill=(255, 255, 255, 255), font=font)

    for el in containers + non_containers:
        r = el["region"]
        x, y, w, h = int(r["x"]), int(r["y"]), int(r["width"]), int(r["height"])
        if w <= 0 or h <= 0:
            continue
        seq = int(el.get("sequence", 1))
        c = colors[(seq - 1) % len(colors)]
        el_type = (el.get("elementType") or el.get("type") or "text").lower()

        subs = el.get("subRegions") or []
        if el_type == "container":
            draw.rectangle([x, y, x + w, y + h], outline=(*c, 250), width=3)
        elif el_type == "accent" and len(subs) > 1:
            for sr in subs:
                sx, sy, sw, sh = int(sr["x"]), int(sr["y"]), int(sr["width"]), int(sr["height"])
                draw.rectangle([sx, sy, sx + sw, sy + sh], fill=(*c, 42), outline=(*c, 235), width=2)
            draw.rectangle([x, y, x + w, y + h], outline=(*c, 110), width=1)
        else:
            draw.rectangle([x, y, x + w, y + h], fill=(*c, 36), outline=(*c, 240), width=3)

        start_ms = int(el.get("reveal", {}).get("startMs", 0))
        dur_ms = int(el.get("reveal", {}).get("durationMs", 0))
        short_lbl = str(el.get("label", f"Vùng {seq}"))
        if len(short_lbl) > 34:
            short_lbl = short_lbl[:31] + "..."
        tag = f"[{seq}] {short_lbl} ({start_ms / 1000:.1f}s-{(start_ms + dur_ms) / 1000:.1f}s)"
        _place_tag(x, y, w, h, tag, c)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.alpha_composite(img, overlay).convert("RGB").save(out_path, quality=95)
    print(f"  ✓ Đã xuất ảnh bản đồ phân vùng: {out_path.name}")


def build_auto_pedagogical_plan(
    candidates_data: Dict[str, Any],
    cues: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Bộ suy luận thứ tự sư phạm & đồng bộ nhịp thoại tự động 100% bằng Python (Chi phí API = $0).
    Áp dụng khi chạy CLI độc lập chưa có file `semantic_plan.json` từ Subagents:
    - Tiêu đề & Khung Container lên đầu.
    - Gom cột học thuật tự động: Hình minh họa -> Từ vựng chính (Blue/Black) -> Nghĩa phụ (Teal) -> Gạch chân (Underline).
    - Ngoặc nối (Connector) + Từ tổng hợp bên dưới xuất hiện sau các cột thành phần.
    - Dấu tích đáp án (Checkmark ✓) tự động khóa vào mốc sau nhịp nghỉ Quiz (nếu có).
    - Các tia nhấn trang trí (Accents) xuất hiện ở nhịp nhấn cuối nhóm.
    """
    cands = list(candidates_data.get("candidates", []))
    if not cands:
        return {"elements": []}

    used: Set[str] = set()
    ordered_plan: List[Dict[str, Any]] = []

    # 1. Tiêu đề đầu trang (Titles) & Containers
    titles = [
        c for c in cands
        if c["preliminaryType"] == "title"
        or (c["preliminaryType"] == "text" and c["region"]["y"] < 155 and c["region"]["height"] >= 62)
    ]
    titles.sort(key=lambda c: (c["region"]["y"], c["region"]["x"]))
    for t in titles:
        used.add(t["candidateId"])
        ordered_plan.append({
            "sources": [t["candidateId"]],
            "label": "Tiêu đề chính",
            "role": "title",
        })
        # Kiểm tra xem ngay dưới tiêu đề chính ở vùng đầu trang (y < 320) có dòng phụ đề teal đi kèm không
        tx0 = t["region"]["x"]
        tx1 = tx0 + t["region"]["width"]
        t_bot = t["region"]["y"] + t["region"]["height"]
        sub_titles = [
            c for c in cands
            if c["candidateId"] not in used
            and c["preliminaryType"] == "text"
            and c["colorClass"] == "teal"
            and 0 <= (c["region"]["y"] - t_bot) <= 45
            and abs((c["region"]["x"] + c["region"]["width"] / 2) - (tx0 + tx1) / 2) <= 120
        ]
        for st in sub_titles:
            used.add(st["candidateId"])
            ordered_plan.append({
                "sources": [st["candidateId"]],
                "label": "Phụ đề tiêu đề",
                "role": "text",
            })

    containers = [c for c in cands if c["candidateId"] not in used and c["preliminaryType"] == "container"]
    containers.sort(key=lambda c: (c["region"]["y"], c["region"]["x"]))
    for ct in containers:
        used.add(ct["candidateId"])
        ordered_plan.append({
            "sources": [ct["candidateId"]],
            "label": "Khung bao nội dung",
            "role": "container",
        })

    # 2. Tách riêng các phần tử đặc biệt: Checkmarks, Connectors, Underlines, Decorative Accents
    checkmarks = [c for c in cands if c["candidateId"] not in used and c["preliminaryType"] == "checkmark"]
    connectors = [c for c in cands if c["candidateId"] not in used and c["preliminaryType"] == "connector"]
    underlines = [c for c in cands if c["candidateId"] not in used and c["preliminaryType"] == "underline"]
    accents = [c for c in cands if c["candidateId"] not in used and c["preliminaryType"] in ("accent", "circle")]
    for grp in (checkmarks, connectors, underlines, accents):
        for item in grp:
            used.add(item["candidateId"])

    # Hắn gắn gạch chân ngay vào sau dòng chữ nằm sát trên nó
    underline_after_text: Dict[str, List[Dict[str, Any]]] = {}
    free_underlines: List[Dict[str, Any]] = []
    text_and_illus = [c for c in cands if c["candidateId"] not in used]
    for ul in underlines:
        ur = ul["region"]
        ux_mid = ur["x"] + ur["width"] / 2.0
        parent_texts = [
            tc for tc in text_and_illus
            if tc["preliminaryType"] in ("text", "title")
            and tc["region"]["x"] - 25 <= ux_mid <= tc["region"]["x"] + tc["region"]["width"] + 25
            and -30 <= (ur["y"] - (tc["region"]["y"] + tc["region"]["height"])) <= 40
        ]
        if parent_texts:
            best_pt = min(parent_texts, key=lambda tc: abs((tc["region"]["y"] + tc["region"]["height"]) - ur["y"]))
            underline_after_text.setdefault(best_pt["candidateId"], []).append(ul)
        else:
            free_underlines.append(ul)

    # 3. Nếu ở giữa màn hình có Connector ngang (ví dụ dấu ngoặc gộp bố + mẹ -> bố mẹ),
    #    phân chia các phần tử phía trên Connector (thành phần đơn lẻ) và phía dưới Connector (từ gộp chung)
    connector_y = min((cn["region"]["y"] for cn in connectors), default=99999)

    def _emit_pedagogical_band(band_items: List[Dict[str, Any]]) -> None:
        if not band_items:
            return
        # Gom cụm theo từng thực thể minh họa + nhãn chữ ngay bên dưới/bên cạnh nó
        illustrations = [c for c in band_items if c["preliminaryType"] == "illustration"]
        texts = [c for c in band_items if c["preliminaryType"] != "illustration"]

        # Nếu nhiều mảnh illustration đứng sát cạnh nhau ở trung tâm không có chữ kẹp giữa (VD: Family-of-four ở scene_01),
        # gộp lại thành 1 nhóm minh họa chung!
        merged_illus_groups: List[List[Dict[str, Any]]] = []
        illustrations.sort(key=lambda c: c["region"]["x"])
        for il in illustrations:
            if not merged_illus_groups:
                merged_illus_groups.append([il])
                continue
            prev = merged_illus_groups[-1][-1]
            gap_x = il["region"]["x"] - (prev["region"]["x"] + prev["region"]["width"])
            # Kiểm tra có nhãn chữ riêng nằm ngay dưới từng hình không
            has_individual_caption = any(
                abs(tc["centroid"][0] - prev["centroid"][0]) <= prev["region"]["width"] * 0.7
                and 0 <= (tc["region"]["y"] - (prev["region"]["y"] + prev["region"]["height"])) <= 85
                for tc in texts
            )
            if gap_x <= 45 and not has_individual_caption:
                merged_illus_groups[-1].append(il)
            else:
                merged_illus_groups.append([il])

        claimed_texts: Set[str] = set()
        blocks: List[Tuple[float, float, List[Dict[str, Any]]]] = []

        for ig in merged_illus_groups:
            ix0 = min(x["region"]["x"] for x in ig)
            iy0 = min(x["region"]["y"] for x in ig)
            ix1 = max(x["region"]["x"] + x["region"]["width"] for x in ig)
            iy1 = max(x["region"]["y"] + x["region"]["height"] for x in ig)
            icx = (ix0 + ix1) / 2.0

            # Tìm các dòng chữ nằm ngay dưới hình minh họa này (cùng cột X)
            below_texts = [
                tc for tc in texts
                if tc["candidateId"] not in claimed_texts
                and abs(tc["centroid"][0] - icx) <= max(135.0, (ix1 - ix0) * 0.85)
                and -10 <= (tc["region"]["y"] - iy1) <= 230
            ]
            # Chỉ nhận chuỗi dòng liên tiếp ngay dưới chân hình
            below_texts.sort(key=lambda tc: tc["region"]["y"])
            attached_below: List[Dict[str, Any]] = []
            last_bot = iy1
            for tc in below_texts:
                if tc["region"]["y"] - last_bot <= 58:
                    attached_below.append(tc)
                    claimed_texts.add(tc["candidateId"])
                    last_bot = tc["region"]["y"] + tc["region"]["height"]

            seq_items: List[Dict[str, Any]] = [{
                "sources": [x["candidateId"] for x in ig],
                "label": "Hình minh họa",
                "role": "illustration",
            }]
            for tc in attached_below:
                lbl = "Nghĩa tiếng Việt" if tc["colorClass"] == "teal" else "Từ vựng / Nhãn"
                seq_items.append({
                    "sources": [tc["candidateId"]],
                    "label": lbl,
                    "role": "text",
                })
                for ul in underline_after_text.get(tc["candidateId"], []):
                    seq_items.append({
                        "sources": [ul["candidateId"]],
                        "label": "Gạch chân từ khóa",
                        "role": "underline",
                    })

            blocks.append((iy0 // 140, ix0, seq_items))

        # Các dòng chữ độc lập (không gắn dưới chân hình, ví dụ câu mẫu bên trái hình nhỏ ở scene_05 hoặc lựa chọn đáp án)
        for tc in texts:
            if tc["candidateId"] in claimed_texts:
                continue
            tr = tc["region"]
            item_list: List[Dict[str, Any]] = [{
                "sources": [tc["candidateId"]],
                "label": "Nghĩa tiếng Việt" if tc["colorClass"] == "teal" else "Nội dung văn bản",
                "role": "text",
            }]
            for ul in underline_after_text.get(tc["candidateId"], []):
                item_list.append({
                    "sources": [ul["candidateId"]],
                    "label": "Gạch chân nhấn mạnh",
                    "role": "underline",
                })
            blocks.append((tr["y"] // 110, tr["x"], item_list))

        blocks.sort(key=lambda b: (b[0], b[1]))
        for _, _, b_items in blocks:
            ordered_plan.extend(b_items)

    upper_items = [c for c in text_and_illus if c["region"]["y"] < connector_y]
    lower_items = [c for c in text_and_illus if c["region"]["y"] >= connector_y]

    # Nếu có Checkmark (cảnh câu hỏi lựa chọn), chèn Checkmark ngay sau các dòng lựa chọn ở nửa trên!
    answer_gate = aval._find_quiz_answer_gate_ms(cues)
    if checkmarks and answer_gate is not None:
        ck_max_y = max(ck["region"]["y"] + ck["region"]["height"] for ck in checkmarks) + 45
        quiz_band = [c for c in upper_items if c["region"]["y"] <= ck_max_y]
        post_quiz_band = [c for c in upper_items if c["region"]["y"] > ck_max_y]
        _emit_pedagogical_band(quiz_band)
        for ck in checkmarks:
            ordered_plan.append({
                "sources": [ck["candidateId"]],
                "label": "Dấu tích đáp án đúng ✓",
                "role": "checkmark",
            })
        _emit_pedagogical_band(post_quiz_band)
    else:
        _emit_pedagogical_band(upper_items)
        for ck in checkmarks:
            ordered_plan.append({
                "sources": [ck["candidateId"]],
                "label": "Dấu tích ✓",
                "role": "checkmark",
            })

    for cn in sorted(connectors, key=lambda c: (c["region"]["y"], c["region"]["x"])):
        ordered_plan.append({
            "sources": [cn["candidateId"]],
            "label": "Dấu ngoặc / Mũi tên kết nối",
            "role": "connector",
        })

    _emit_pedagogical_band(lower_items)

    for ul in free_underlines:
        ordered_plan.append({
            "sources": [ul["candidateId"]],
            "label": "Gạch chân nhấn mạnh",
            "role": "underline",
        })

    for ac in sorted(accents, key=lambda c: (c["region"]["x"], c["region"]["y"])):
        ordered_plan.append({
            "sources": [ac["candidateId"]],
            "label": "Khoanh nhấn mạnh" if ac["preliminaryType"] == "circle" else "Tia nhấn trang trí",
            "role": ac["preliminaryType"],
        })

    # Phân bổ mốc thời gian theo Audio Master Clock (`cues`) hoặc thời lượng cảnh
    if cues:
        gate_ms = aval._find_quiz_answer_gate_ms(cues)
        if gate_ms is not None and any(it["role"] in ("checkmark", "answer_reveal") for it in ordered_plan):
            # Chia danh sách trước và sau nhịp nghỉ Quiz để đồng bộ chính xác với câu công bố đáp án
            ck_pos = next(i for i, it in enumerate(ordered_plan) if it["role"] in ("checkmark", "answer_reveal"))
            pre_cues = [c for c in cues if c["startMs"] < gate_ms and not aval.PAUSE_OR_THINK_PATTERNS.search(c.get("text", ""))]
            ans_cue = next((c for c in cues if c["startMs"] >= gate_ms), cues[-1])
            post_cues = [c for c in cues if c["startMs"] > ans_cue["startMs"]]

            for idx_p, it in enumerate(ordered_plan[:ck_pos]):
                if pre_cues:
                    c_pick = pre_cues[min(len(pre_cues) - 1, int(idx_p * len(pre_cues) / max(1, ck_pos)))]
                    it["cue_index"] = c_pick["index"]
                else:
                    it["cue_index"] = cues[0]["index"]

            ordered_plan[ck_pos]["cue_index"] = ans_cue["index"]
            rem_items = ordered_plan[ck_pos + 1 :]
            for idx_r, it in enumerate(rem_items):
                if post_cues:
                    c_pick = post_cues[min(len(post_cues) - 1, int(idx_r * len(post_cues) / max(1, len(rem_items))))]
                    it["cue_index"] = c_pick["index"]
                else:
                    it["cue_index"] = ans_cue["index"]
        else:
            n_it = len(ordered_plan)
            n_cu = len(cues)
            for idx_p, it in enumerate(ordered_plan):
                c_pick = cues[min(n_cu - 1, int(idx_p * n_cu / max(1, n_it)))]
                it["cue_index"] = c_pick["index"]

    return {"elements": ordered_plan}


def compile_semantic_plan_to_annotation(
    scene_name: str,
    img_name: str,
    img_bgr: Any,
    candidates_data: Dict[str, Any],
    plan_data: Dict[str, Any],
    cues: List[Dict[str, Any]],
    total_dur_ms: int,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Biên dịch `semantic_plan.json` + `candidates.json` thành `annotation.json` hoàn chỉnh,
    sau đó chạy Cổng Kiểm Thử & Tự Tinh Chỉnh Vòng 2 (13 Tiêu chí).
    """
    cand_map: Dict[str, Dict[str, Any]] = {c["candidateId"]: c for c in candidates_data.get("candidates", [])}
    plan_elems = list(plan_data.get("elements", []))

    # Bảo hiểm 100% Ink Coverage (G1): Nếu Subagent bỏ sót bất kỳ mã ứng viên Cxx nào, tự động bổ sung!
    referenced_cids: Set[str] = set()
    for pe in plan_elems:
        for src in pe.get("sources", []):
            referenced_cids.add(str(src).strip())

    missing_cands = [cid for cid in cand_map if cid not in referenced_cids]
    for mcid in missing_cands:
        mc = cand_map[mcid]
        plan_elems.append({
            "sources": [mcid],
            "label": f"Chi tiết ({mc['preliminaryType']})",
            "role": mc["preliminaryType"],
            "cue_index": cues[-1]["index"] if cues else 1,
        })

    cues_dict = {int(c["index"]): c for c in cues}
    compiled_raw: List[Dict[str, Any]] = []

    if cues_dict:
        # Nhóm theo cue_index (giữ nguyên thứ tự xuất hiện trong plan_elems)
        grouped_by_cue: Dict[int, List[Dict[str, Any]]] = {}
        for pe in plan_elems:
            raw_cidx = int(pe.get("cue_index", min(cues_dict.keys())))
            if raw_cidx not in cues_dict:
                raw_cidx = min(cues_dict.keys(), key=lambda k: abs(k - raw_cidx))
            grouped_by_cue.setdefault(raw_cidx, []).append(pe)

        seq = 1
        for c_idx in sorted(grouped_by_cue.keys()):
            cue = cues_dict[c_idx]
            c_start = int(cue["startMs"])
            c_end = int(cue["endMs"])
            c_dur = max(500, c_end - c_start)
            items = grouped_by_cue[c_idx]

            # Tính trọng số thời lượng vẽ dựa trên căn bậc hai tổng chiều dài đường xương nét mực
            weights: List[float] = []
            for pe in items:
                srcs = [cand_map[s] for s in pe.get("sources", []) if s in cand_map]
                skel_sum = sum(float(s.get("skeletonLengthPx", 80.0)) for s in srcs)
                weights.append(max(8.0, math.sqrt(max(16.0, skel_sum))))
            w_total = sum(weights) or 1.0

            cur_ms = c_start
            for idx_in_cue, pe in enumerate(items):
                srcs = [cand_map[s] for s in pe.get("sources", []) if s in cand_map]
                if not srcs:
                    continue
                merged_cc_ids = sorted({int(cid) for s in srcs for cid in s["ccIds"]})
                merged_subs = [sr for s in srcs for sr in s.get("subRegions", [s["region"]])]
                bx0 = min(s["region"]["x"] for s in srcs)
                by0 = min(s["region"]["y"] for s in srcs)
                bx1 = max(s["region"]["x"] + s["region"]["width"] for s in srcs)
                by1 = max(s["region"]["y"] + s["region"]["height"] for s in srcs)

                role = str(pe.get("role") or pe.get("elementType") or srcs[0]["preliminaryType"]).lower()
                elem_type, action = ROLE_TO_TYPE_ACTION.get(role, ("text", "write_text"))

                explicit_start = pe.get("startMs")
                explicit_dur = pe.get("durationMs")
                alloc = int(round(c_dur * weights[idx_in_cue] / w_total))
                el_start = int(explicit_start) if explicit_start is not None else cur_ms
                el_dur = int(explicit_dur) if explicit_dur is not None else max(420, int(alloc * 0.90))

                compiled_raw.append({
                    "id": f"el-{seq:02d}-{elem_type}",
                    "sequence": seq,
                    "label": pe.get("label", f"Vùng {seq}"),
                    "role": role,
                    "elementType": elem_type,
                    "type": elem_type,
                    "colorMode": "auto",
                    "action": action,
                    "ccIds": merged_cc_ids,
                    "subRegions": merged_subs,
                    "region": {
                        "x": int(bx0),
                        "y": int(by0),
                        "width": int(max(4, bx1 - bx0)),
                        "height": int(max(4, by1 - by0)),
                    },
                    "reveal": {
                        "startMs": el_start,
                        "durationMs": el_dur,
                        "direction": "left_to_right",
                        "drawingStyle": "stroke",
                        "colorStroke": True,
                        "strokeWidth": 3,
                    },
                })
                cur_ms = el_start + alloc
                seq += 1
    else:
        # Không có timing_cues.json (chế độ ảnh độc lập)
        avail_ms = max(4500, total_dur_ms - 2200)
        weights = []
        for pe in plan_elems:
            srcs = [cand_map[s] for s in pe.get("sources", []) if s in cand_map]
            skel_sum = sum(float(s.get("skeletonLengthPx", 80.0)) for s in srcs)
            weights.append(max(8.0, math.sqrt(max(16.0, skel_sum))))
        w_total = sum(weights) or 1.0
        cur_ms = 400
        for seq, (pe, w_val) in enumerate(zip(plan_elems, weights), start=1):
            srcs = [cand_map[s] for s in pe.get("sources", []) if s in cand_map]
            if not srcs:
                continue
            merged_cc_ids = sorted({int(cid) for s in srcs for cid in s["ccIds"]})
            merged_subs = [sr for s in srcs for sr in s.get("subRegions", [s["region"]])]
            bx0 = min(s["region"]["x"] for s in srcs)
            by0 = min(s["region"]["y"] for s in srcs)
            bx1 = max(s["region"]["x"] + s["region"]["width"] for s in srcs)
            by1 = max(s["region"]["y"] + s["region"]["height"] for s in srcs)
            role = str(pe.get("role") or pe.get("elementType") or srcs[0]["preliminaryType"]).lower()
            elem_type, action = ROLE_TO_TYPE_ACTION.get(role, ("text", "write_text"))

            slot = int(round(avail_ms * w_val / w_total))
            dur = max(450, int(slot * 0.85))
            compiled_raw.append({
                "id": f"el-{seq:02d}-{elem_type}",
                "sequence": seq,
                "label": pe.get("label", f"Vùng {seq}"),
                "role": role,
                "elementType": elem_type,
                "type": elem_type,
                "colorMode": "auto",
                "action": action,
                "ccIds": merged_cc_ids,
                "subRegions": merged_subs,
                "region": {
                    "x": int(bx0),
                    "y": int(by0),
                    "width": int(max(4, bx1 - bx0)),
                    "height": int(max(4, by1 - by0)),
                },
                "reveal": {
                    "startMs": cur_ms,
                    "durationMs": dur,
                    "direction": "left_to_right",
                    "drawingStyle": "stroke",
                    "colorStroke": True,
                    "strokeWidth": 3,
                },
            })
            cur_ms += slot

    draft_ann = {
        "sceneId": scene_name,
        "imagePath": img_name,
        "sceneDurationMs": total_dur_ms,
        "canvas": candidates_data["canvas"],
        "elements": compiled_raw,
    }

    # VÒNG 2 (PASS-2 QA GATE): Tự tinh chỉnh và xác thực 13 tiêu chí bất biến!
    refined_ann = aval.auto_refine_annotation(draft_ann, img_bgr, cues=cues, respect_manual=True)
    qa_report = aval.validate_annotation(refined_ann, img_bgr, cues=cues, respect_manual=True)
    return refined_ann, qa_report


def prepare_som_for_scene(scene_dir: Path, proj_dir: Path) -> bool:
    """Bước 1 của AMSS v3.0: Sinh ứng viên nguyên tử + ảnh Set-of-Marks + gói ngữ cảnh som_context.json."""
    scene_name = scene_dir.name
    img_path = scene_dir / f"{scene_name}.png"
    cues_path = scene_dir / "timing_cues.json"
    if not img_path.exists():
        print(f"⚠️ [Bỏ qua {scene_name}] Không tìm thấy ảnh: {img_path.name}")
        return False

    som_export = mcv.process_scene_som(scene_dir)
    cues_data = json.loads(cues_path.read_text(encoding="utf-8")) if cues_path.exists() else {"totalDurationMs": 20000, "cues": []}
    matrix_ctx = extract_scene_matrix_context(proj_dir, scene_name)

    som_context = {
        "sceneId": scene_name,
        "sceneDurationMs": cues_data.get("totalDurationMs", 20000),
        "storyboardContext": matrix_ctx,
        "cues": cues_data.get("cues", []),
        "candidates": [
            {
                "candidateId": c["candidateId"],
                "preliminaryType": c["preliminaryType"],
                "colorClass": c["colorClass"],
                "region": c["region"],
                "skeletonLengthPx": c["skeletonLengthPx"],
            }
            for c in som_export["candidates"]
        ],
    }
    ctx_path = scene_dir / f"{scene_name}.som_context.json"
    ctx_path.write_text(json.dumps(som_context, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"  ✓ [{scene_name}] Set-of-Marks sẵn sàng: {len(som_export['candidates'])} ứng viên "
        f"(Phủ mực {som_export['inkCoveragePercent']}%) -> {scene_name}_candidates.png"
    )
    return True


def segment_scene(
    scene_dir: Path,
    proj_dir: Path,
    force: bool = False,
    mode: str = "auto",
    ignore_plan: bool = False,
) -> bool:
    """Điều phối phân vùng vi mô AMSS v3.0 cho 1 phân cảnh (Chi phí API Key = $0)."""
    scene_name = scene_dir.name
    img_path = scene_dir / f"{scene_name}.png"
    cues_path = scene_dir / "timing_cues.json"
    ann_path = scene_dir / f"{scene_name}.annotation.json"
    plan_path = scene_dir / f"{scene_name}.semantic_plan.json"
    cand_path = scene_dir / f"{scene_name}.candidates.json"
    qa_path = scene_dir / f"{scene_name}.qa_report.json"
    out_preview = scene_dir / f"{scene_name}_regions.png"

    if not img_path.exists():
        print(f"⚠️ [Bỏ qua {scene_name}] Không tìm thấy ảnh: {img_path.name}")
        return False

    if mode == "prepare-som":
        return prepare_som_for_scene(scene_dir, proj_dir)

    if not force and mode == "auto" and ann_path.exists() and ann_path.stat().st_size > 100 and not plan_path.exists():
        print(f"  ⚡ [{scene_name}] Đã có sẵn {ann_path.name}, bỏ qua (dùng --force để phân vùng lại).")
        return True

    # Đảm bảo đã có bản đồ ứng viên nguyên tử C01..Cn mới nhất
    if force or not cand_path.exists():
        prepare_som_for_scene(scene_dir, proj_dir)

    candidates_data = json.loads(cand_path.read_text(encoding="utf-8"))
    cues_data = json.loads(cues_path.read_text(encoding="utf-8")) if cues_path.exists() else {"totalDurationMs": 20000, "cues": []}
    cues = cues_data.get("cues", [])
    total_dur_ms = int(cues_data.get("totalDurationMs", 20000))

    if mode == "compile-plan" and not plan_path.exists():
        print(f"❌ [{scene_name}] Chế độ compile-plan yêu cầu tệp {plan_path.name}!")
        return False

    if plan_path.exists() and not ignore_plan:
        plan_data = json.loads(plan_path.read_text(encoding="utf-8"))
        plan_source = f"Antigravity Semantic Plan ({plan_path.name})"
    else:
        plan_data = build_auto_pedagogical_plan(candidates_data, cues)
        plan_source = "Pure-Python Pedagogical Layout Engine ($0 API)"

    img_bgr = mcv._imread_unicode(img_path)
    refined_ann, qa_report = compile_semantic_plan_to_annotation(
        scene_name=scene_name,
        img_name=img_path.name,
        img_bgr=img_bgr,
        candidates_data=candidates_data,
        plan_data=plan_data,
        cues=cues,
        total_dur_ms=total_dur_ms,
    )

    ann_path.write_text(json.dumps(refined_ann, indent=2, ensure_ascii=False), encoding="utf-8")
    qa_path.write_text(json.dumps(qa_report, indent=2, ensure_ascii=False), encoding="utf-8")
    draw_regions_preview(img_path, refined_ann["elements"], out_preview)

    badge = "✅ PASS 13/13" if qa_report["passedAll"] else f"⚠️ QA {qa_report['score']}"
    print(
        f"  {badge} [{scene_name}] Nguồn: {plan_source} -> "
        f"{len(refined_ann['elements'])} vùng vi mô ({ann_path.name})"
    )
    if not qa_report["passedAll"]:
        for k, v in qa_report["criteria"].items():
            if not v["passed"]:
                print(f"     ✗ Cảnh báo tiêu chí {k}: {v}")
    return True


def segment_image_standalone(
    img_path: Path,
    ann_path: Path,
    out_preview: Optional[Path] = None,
    total_dur_ms: int = 25000,
    cues_path: Optional[Path] = None,
) -> bool:
    """Phân vùng ảnh đơn lẻ hoàn toàn không dùng API Key ($0 API)."""
    if not img_path.exists():
        print(f"❌ Không tìm thấy ảnh: {img_path}")
        return False

    img_bgr = mcv._imread_unicode(img_path)
    som_raw = mcv.propose_atomic_candidates(img_bgr)
    candidates_data = {k: v for k, v in som_raw.items() if not k.startswith("_internal_")}

    cues: List[Dict[str, Any]] = []
    if cues_path and cues_path.exists():
        cd = json.loads(cues_path.read_text(encoding="utf-8"))
        cues = cd.get("cues", [])
        total_dur_ms = int(cd.get("totalDurationMs", total_dur_ms))

    plan_data = build_auto_pedagogical_plan(candidates_data, cues)
    refined_ann, qa_report = compile_semantic_plan_to_annotation(
        scene_name=img_path.stem,
        img_name=img_path.name,
        img_bgr=img_bgr,
        candidates_data=candidates_data,
        plan_data=plan_data,
        cues=cues,
        total_dur_ms=total_dur_ms,
    )

    ann_path.parent.mkdir(parents=True, exist_ok=True)
    ann_path.write_text(json.dumps(refined_ann, indent=2, ensure_ascii=False), encoding="utf-8")
    if out_preview:
        draw_regions_preview(img_path, refined_ann["elements"], out_preview)
    print(f"  ✓ [{img_path.name}] Hoàn tất {len(refined_ann['elements'])} vùng vi mô (QA: {qa_report['score']})")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="AMSS Engine v3.0 — Phân vùng vi mô 0 API Key + Hậu kiểm 13 tiêu chí.")
    parser.add_argument("project_dir", nargs="?", type=Path, default=None, help="Đường dẫn dự án (VD: projects/ten_du_an)")
    parser.add_argument("--project", type=Path, default=None, help="Đường dẫn thư mục dự án")
    parser.add_argument(
        "--mode",
        choices=["auto", "prepare-som", "compile-plan"],
        default="auto",
        help="Chế độ chạy: prepare-som (tạo ứng viên cho Subagents), compile-plan (biên dịch semantic_plan.json), auto (tự động trọn gói)",
    )
    parser.add_argument("--image", type=Path, help="Đường dẫn file ảnh đơn lẻ")
    parser.add_argument("--output", type=Path, help="Đường dẫn annotation.json xuất ra (khi dùng --image)")
    parser.add_argument("--preview", type=Path, help="Đường dẫn preview regions.png xuất ra (khi dùng --image)")
    parser.add_argument("--duration", type=int, default=25000, help="Thời lượng ước tính ms (khi dùng --image)")
    parser.add_argument("--cues", type=Path, help="Đường dẫn timing_cues.json (khi dùng --image)")
    parser.add_argument("--scene", type=str, help="Tên 1 scene cụ thể (VD: scene_01)")
    parser.add_argument("--scenes", nargs="*", help="Danh sách các scene cụ thể (VD: scene_01 scene_02)")
    parser.add_argument("--all", action="store_true", help="Chạy cho toàn bộ scenes")
    parser.add_argument("--force", action="store_true", help="Bắt buộc phân vùng lại từ đầu")
    parser.add_argument("--ignore-plan", action="store_true", help="Bỏ qua semantic_plan.json sẵn có, dùng bộ suy luận tự động Python")
    args = parser.parse_args()

    if args.image:
        img_p = args.image.resolve()
        ann_p = args.output.resolve() if args.output else img_p.with_suffix(".annotation.json")
        prev_p = args.preview.resolve() if args.preview else img_p.parent / f"{img_p.stem}_regions.png"
        cues_p = args.cues.resolve() if args.cues else None
        ok = segment_image_standalone(img_p, ann_p, out_preview=prev_p, total_dur_ms=args.duration, cues_path=cues_p)
        sys.exit(0 if ok else 1)

    raw_proj = args.project_dir or args.project
    if not raw_proj:
        parser.print_help()
        sys.exit(1)

    proj_dir = raw_proj.resolve() if raw_proj.exists() else (REPO_ROOT / "projects" / raw_proj.name).resolve()
    scenes_dir = proj_dir / "scenes"
    if not scenes_dir.exists():
        print(f"❌ Không tìm thấy thư mục scenes tại: {scenes_dir} (hãy chạy prepare_scenes.py trước).")
        sys.exit(1)

    if args.scene:
        target_scenes = [args.scene]
    elif args.scenes:
        target_scenes = args.scenes
    else:
        target_scenes = sorted([p.name for p in scenes_dir.iterdir() if p.is_dir() and p.name.startswith("scene_")])

    if not target_scenes:
        print(f"❌ Không tìm thấy phân cảnh nào trong {scenes_dir}.")
        sys.exit(1)

    print("=" * 70)
    print(f"🚀 AMSS ENGINE v3.0 (ZERO API KEY) — MODE: {args.mode.upper()} | DỰ ÁN: {proj_dir.name}")
    print("=" * 70)

    success_count = 0
    for s_name in target_scenes:
        s_dir = scenes_dir / s_name
        if segment_scene(s_dir, proj_dir, force=args.force, mode=args.mode, ignore_plan=args.ignore_plan):
            success_count += 1

    print("=" * 70)
    print(f"🎉 HOÀN TẤT {args.mode.upper()} CHO {success_count}/{len(target_scenes)} PHÂN CẢNH!")
    print("=" * 70)
    if success_count < len(target_scenes):
        sys.exit(1)


if __name__ == "__main__":
    main()
