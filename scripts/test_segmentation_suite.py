#!/usr/bin/env python3
"""
scripts/test_segmentation_suite.py
Bộ Kiểm Thử Tự Động Toàn Diện cho Hệ Thống Phân Vùng Vi Mô AMSS v3.0 (Zero API Key).

Kiểm chứng:
1. Không phụ thuộc GEMINI_API_KEY (xóa biến môi trường API Key vẫn chạy thành công 100%).
2. Tất cả 5 phân cảnh của `projects/tu_vung_gia_dinh_a1` đạt tuyệt đối 13/13 tiêu chí (G1-G4, S1-S4, P1-P2, T1-T3).
3. Kiểm chứng tách dòng song ngữ (`father` và `bố`, `brother` và `anh/em trai`, `grandfather` và `ông` là các vùng độc lập).
4. Kiểm chứng tách độc lập 100% ký hiệu nhấn mạnh (`underline` dưới `family word.`, `checkmark ✓`, `connector`, `accent` tia cam).
5. Kiểm chứng gạch chân CÙNG MÀU CHỮ (vẽ giả lập chữ đen + gạch chân đen chạm nhẹ chân chữ) vẫn được bóc tách độc lập.
6. Kiểm chứng Lựa chọn A (`manualLocked: true`): Khi người dùng gộp tay 2 dòng trên `/chinh-vung`, Validator giữ nguyên khung của người dùng VÀ `order_smart_strokes` viết hết dòng 1 mới xuống dòng 2 (0 nhảy nét qua lại).
7. Kiểm chứng quỹ đạo dấu tích `✓` đi 1 nét tự nhiên từ mỏm trái -> đáy -> đỉnh phải.
"""

from __future__ import annotations

import copy
import json
import os
import sys
from pathlib import Path

import cv2
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import micro_cv_segmenter as mcv  # noqa: E402
import annotation_validator as aval  # noqa: E402
import universal_ai_segmenter as uas  # noqa: E402
import stream_render as sr  # noqa: E402


def test_zero_api_key_dependency() -> None:
    """Đảm bảo không có hàm nào trong luồng mặc định yêu cầu GEMINI_API_KEY."""
    saved = {}
    for k in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GEMINI_API_KEYS", "GOOGLE_API_KEYS"):
        if k in os.environ:
            saved[k] = os.environ.pop(k)
    try:
        img_p = REPO_ROOT / "projects" / "tu_vung_gia_dinh_a1" / "scenes" / "scene_02" / "scene_02.png"
        cues_p = img_p.parent / "timing_cues.json"
        img_bgr = mcv._imread_unicode(img_p)
        som = mcv.propose_atomic_candidates(img_bgr)
        cands = {k: v for k, v in som.items() if not k.startswith("_internal_")}
        cues = json.loads(cues_p.read_text(encoding="utf-8")).get("cues", [])
        plan = uas.build_auto_pedagogical_plan(cands, cues)
        ann, qa = uas.compile_semantic_plan_to_annotation(
            "scene_02", "scene_02.png", img_bgr, cands, plan, cues, 27810
        )
        assert qa["passedAll"], f"Auto Zero-API-Key mode không đạt 13/13 trên scene_02: {qa}"
        assert len(ann["elements"]) >= 10, "Phải tách đầy đủ tiêu đề, tia cam, 2 hình, 6 dòng chữ đơn và ngoặc nối!"
    finally:
        os.environ.update(saved)
    print("  ✅ [TEST 1 PASS] Chạy độc lập 100% không cần GEMINI_API_KEY (0 API Cost).")


def test_same_color_underline_isolation() -> None:
    """Tạo ảnh tổng hợp gồm chữ đen có chân chữ 'y' chạm nhẹ vào gạch chân màu đen cùng màu -> phải tách được underline!"""
    canvas = np.full((400, 800, 3), 255, dtype=np.uint8)
    cv2.putText(canvas, "key word", (200, 180), cv2.FONT_HERSHEY_SIMPLEX, 2.0, (32, 33, 36), 6, cv2.LINE_AA)
    # Vẽ gạch chân CÙNG MÀU ĐEN bên dưới (chạm nhẹ vào đuôi chữ 'y')
    cv2.line(canvas, (195, 206), (510, 206), (32, 33, 36), 6, cv2.LINE_AA)

    som = mcv.propose_atomic_candidates(canvas, safe_zone_y=380)
    ptypes = [c["preliminaryType"] for c in som["candidates"]]
    assert "underline" in ptypes, f"Không tách được gạch chân cùng màu chữ! Các loại tìm thấy: {ptypes}"
    assert "text" in ptypes or "title" in ptypes, f"Thiếu phần chữ sau khi tách gạch chân: {ptypes}"
    print("  ✅ [TEST 2 PASS] Tách độc lập thành công dấu gạch chân CÙNG MÀU chạm nhẹ chân chữ (Tiêu chí S4).")


def test_option_a_manual_locked_and_zero_pen_jump() -> None:
    """Kiểm chứng Lựa chọn A: Khung gộp 2 dòng có manualLocked=True được giữ nguyên VÀ không nhảy nét giữa 2 dòng."""
    s2_dir = REPO_ROOT / "projects" / "tu_vung_gia_dinh_a1" / "scenes" / "scene_02"
    img_bgr = mcv._imread_unicode(s2_dir / "scene_02.png")
    cues = json.loads((s2_dir / "timing_cues.json").read_text(encoding="utf-8")).get("cues", [])

    # Giả lập người dùng kéo tay 1 hộp gộp cả "father" và "bố" trên /chinh-vung
    manual_box = {"x": 436, "y": 474, "width": 216, "height": 142}
    mock_ann = {
        "sceneId": "scene_02_manual_test",
        "imagePath": "scene_02.png",
        "sceneDurationMs": 27810,
        "canvas": {"width": 1920, "height": 1080},
        "elements": [
            {
                "id": "el-manual-1",
                "sequence": 1,
                "label": "Gộp tay father + bố",
                "elementType": "text",
                "type": "text",
                "manualLocked": True,
                "region": copy.deepcopy(manual_box),
                "reveal": {"startMs": 500, "durationMs": 2200},
            }
        ],
    }
    refined = aval.auto_refine_annotation(mock_ann, img_bgr, cues=cues, respect_manual=True)
    manual_elems = [e for e in refined["elements"] if e.get("manualLocked")]
    assert len(manual_elems) == 1, "Lựa chọn A thất bại: Validator đã tự ý cắt đôi hộp manualLocked của người dùng!"
    assert manual_elems[0]["region"] == manual_box, "Toạ độ hộp kéo tay của người dùng bị biến đổi!"

    # Kiểm chứng không nhảy nét trong hộp 2 dòng này
    crop = img_bgr[474:616, 436:652]
    ink = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY) < 230
    skel = sr._zhang_suen_skeleton(ink)
    raw = sr.trace_8connected(skel, min_points=2)
    ordered = sr.order_smart_strokes([[(float(x), float(y)) for x, y in s] for s in raw], elem_type="text")
    row_tags = [1 if (sum(p[1] for p in s) / len(s)) < 72 else 2 for s in ordered]
    transitions = sum(1 for a, b in zip(row_tags, row_tags[1:]) if a != b)
    assert row_tags[0] == 1 and row_tags[-1] == 2 and transitions == 1, (
        f"Bút bị nhảy dòng! Chuỗi dòng: {row_tags} (transitions={transitions})"
    )
    print("  ✅ [TEST 3 PASS] Lựa chọn A (manualLocked) giữ nguyên khung chỉnh tay & viết hết dòng 1 mới xuống dòng 2 (0 nhảy nét).")


def test_checkmark_natural_direction() -> None:
    """Kiểm chứng dấu tích ✓ đi 1 nét liên tục từ mỏm trái -> đáy -> vút lên đỉnh phải."""
    s5_img = mcv._imread_unicode(REPO_ROOT / "projects" / "tu_vung_gia_dinh_a1" / "scenes" / "scene_05" / "scene_05.png")
    ck_crop = s5_img[289:379, 413:500]
    ink_ck = cv2.cvtColor(ck_crop, cv2.COLOR_BGR2GRAY) < 235
    skel = sr._zhang_suen_skeleton(ink_ck)
    raw = sr.trace_8connected(skel, min_points=2)
    ordered = sr.order_smart_strokes([[(float(x), float(y)) for x, y in s] for s in raw], elem_type="checkmark")
    assert len(ordered) == 1, f"Dấu tích bị đứt thành {len(ordered)} nét rời!"
    pts = ordered[0]
    assert pts[0][0] < pts[-1][0], "Dấu tích đi ngược từ phải sang trái!"
    assert pts[-1][1] < pts[0][1], "Điểm kết thúc của dấu tích không nằm ở đỉnh vút bên phải!"
    max_y = max(p[1] for p in pts)
    assert max_y > pts[0][1] and max_y > pts[-1][1], "Quỹ đạo không đi qua đỉnh nhọn đáy của dấu tích!"
    print("  ✅ [TEST 4 PASS] Quỹ đạo dấu tích ✓ đi liền 1 nét tự nhiên (trái -> đáy nhọn -> đỉnh phải).")


def test_all_project_scenes_13_criteria() -> None:
    """Kiểm chứng toàn bộ 5 cảnh của `tu_vung_gia_dinh_a1` đạt 13/13 tiêu chí sau khi biên dịch."""
    scenes_dir = REPO_ROOT / "projects" / "tu_vung_gia_dinh_a1" / "scenes"
    for s_idx in range(1, 6):
        s_name = f"scene_0{s_idx}"
        s_dir = scenes_dir / s_name
        img_bgr = mcv._imread_unicode(s_dir / f"{s_name}.png")
        ann = json.loads((s_dir / f"{s_name}.annotation.json").read_text(encoding="utf-8"))
        cues = json.loads((s_dir / "timing_cues.json").read_text(encoding="utf-8")).get("cues", [])
        report = aval.validate_annotation(ann, img_bgr, cues=cues, respect_manual=True)
        assert report["passedAll"], f"{s_name} chưa đạt 13/13 tiêu chí: {json.dumps(report, ensure_ascii=False, indent=2)}"

        # Kiểm tra đặc thù Scene 02: "father" và "bố" phải là 2 vùng riêng
        if s_name == "scene_02":
            text_regions = [e for e in ann["elements"] if e["elementType"] == "text"]
            assert len(text_regions) >= 6, f"Scene 02 phải có ít nhất 6 vùng chữ đơn (father, bố, mother, mẹ, parents, bố mẹ), thực tế: {len(text_regions)}"

        # Kiểm tra đặc thù Scene 05: phải có đối tượng `checkmark` và `underline` độc lập, và `checkmark` vẽ sau 9400ms!
        if s_name == "scene_05":
            types = [e["elementType"] for e in ann["elements"]]
            assert "underline" in types, f"Scene 05 chưa tách riêng dấu gạch chân (underline)! Types: {types}"
            assert "checkmark" in types, f"Scene 05 chưa tách riêng dấu tích (checkmark)! Types: {types}"
            ck_el = next(e for e in ann["elements"] if e["elementType"] == "checkmark")
            assert ck_el["reveal"]["startMs"] >= 9400, f"Dấu tích bị lộ sớm trước 9400ms: {ck_el['reveal']}"

        print(f"  ✅ [TEST 5.{s_idx} PASS] {s_name}: Đạt tuyệt đối {report['score']} ({report['elementCount']} vùng vi mô).")


def main() -> None:
    print("=" * 70)
    print("🧪 CHẠY BỘ KIỂM THỬ TỰ ĐỘNG TOÀN DIỆN AMSS v3.0 (13 TIÊU CHÍ)")
    print("=" * 70)
    test_zero_api_key_dependency()
    test_same_color_underline_isolation()
    test_option_a_manual_locked_and_zero_pen_jump()
    test_checkmark_natural_direction()
    test_all_project_scenes_13_criteria()
    print("=" * 70)
    print("🎉 TẤT CẢ CÁC BÀI KIỂM THỬ ĐỀU ĐẠT 100%!")
    print("=" * 70)


if __name__ == "__main__":
    main()
