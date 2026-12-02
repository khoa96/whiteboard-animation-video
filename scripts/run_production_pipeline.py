#!/usr/bin/env python3
"""
scripts/run_production_pipeline.py
Bộ điều phối hoạt hoạ tự động End-to-End cho bất kỳ dự án nào trong projects/<ten_du_an>/:
  - Pha 1 (prepare) : Kiểm định ảnh 16:9, chuẩn hóa 1920x1080 #FFFFFF & tách lời thoại từng cảnh.
  - Pha 2 (voice)   : Tạo giọng nói Google AI Studio TTS (narration.wav + input.srt + timing_cues.json).
  - Pha 3 (segment) : Phân vùng vi mô AI Vision + OpenCV 0% overlap (scene_XX.annotation.json + _regions.png).
  - Pha 4 (render)  : Hoạt hoạ nét vẽ 60fps (hoặc 30fps --draft), ghép voice & burn phụ đề theo project.json.
  - Pha 5 (stitch)  : Ghép nối các cảnh thành full_course_voice.mp4 và full_course_sub.mp4.

Cách dùng:
    .venv/bin/python scripts/run_production_pipeline.py projects/<ten_du_an>
    .venv/bin/python scripts/run_production_pipeline.py <ten_du_an> --draft
    .venv/bin/python scripts/run_production_pipeline.py <ten_du_an> --step render --scenes scene_01
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import List

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import prepare_scenes  # noqa: E402
import batch_generate_voiceover  # noqa: E402
import universal_ai_segmenter  # noqa: E402
import subtitle_styler  # noqa: E402

HAND_PATH = REPO_ROOT / "assets" / "drawing-hand.png"
_WIN_PY = REPO_ROOT / ".venv" / "Scripts" / "python.exe"
_UNIX_PY = REPO_ROOT / ".venv" / "bin" / "python"
PYTHON_BIN = str(_WIN_PY) if _WIN_PY.exists() else (str(_UNIX_PY) if _UNIX_PY.exists() else sys.executable)


def resolve_project_dir(raw_path: str) -> Path:
    p = Path(raw_path)
    if p.exists():
        return p.resolve()
    candidate = REPO_ROOT / "projects" / raw_path
    if candidate.exists():
        return candidate.resolve()
    print(f"❌ Không tìm thấy thư mục dự án tại '{raw_path}' hoặc '{candidate}'.")
    sys.exit(1)


def load_project_settings(proj_dir: Path) -> dict:
    cfg_file = proj_dir / "project.json"
    if cfg_file.exists():
        try:
            return json.loads(cfg_file.read_text(encoding="utf-8")).get("settings", {})
        except Exception as e:
            print(f"⚠️  Lỗi đọc project.json ({e}), dùng thông số mặc định.")
    return {}


def get_scene_names(proj_dir: Path, filter_scenes: List[str] | None = None) -> List[str]:
    scenes_dir = proj_dir / "scenes"
    if not scenes_dir.exists():
        return []
    names = sorted([d.name for d in scenes_dir.iterdir() if d.is_dir() and d.name.startswith("scene_")])
    if filter_scenes:
        wanted = set(filter_scenes)
        names = [n for n in names if n in wanted]
    return names


def render_and_composite_scene(
    proj_dir: Path,
    scene_name: str,
    settings: dict,
    draft: bool = False,
    ink_path: str = "skeleton",
    color_fill: str = "contour-wipe",
    force: bool = False,
) -> bool:
    scene_dir = proj_dir / "scenes" / scene_name
    img_path = scene_dir / f"{scene_name}.png"
    ann_path = scene_dir / f"{scene_name}.annotation.json"
    raw_mp4 = scene_dir / f"{scene_name}.mp4"
    voice_mp4 = scene_dir / f"{scene_name}_voice.mp4"
    sub_mp4 = scene_dir / f"{scene_name}_sub.mp4"
    srt_path = scene_dir / "input.srt"
    audio_path = (scene_dir / "narration.wav") if (scene_dir / "narration.wav").exists() else (scene_dir / "narration.m4a")

    if not img_path.exists() or not ann_path.exists():
        print(f"  ❌ [{scene_name}] Thiếu {img_path.name} hoặc {ann_path.name}!")
        return False

    canvas_hex = settings.get("canvas_color", "#FFFFFF")
    fps = int(settings.get("draft_fps", 30) if draft else settings.get("production_fps", 60))
    long_edge = 960 if draft else int(settings.get("resolution", {}).get("width", 1920))

    # 1. Render nét vẽ tay
    if not force and raw_mp4.exists() and raw_mp4.stat().st_size > 100_000:
        print(f"  ⚡ [{scene_name}] Đã có video hoạt hoạ {raw_mp4.name}, bỏ qua render (dùng --force để render lại).")
    else:
        tier_label = f"DRAFT {fps}fps ({long_edge}p)" if draft else f"PRODUCTION {fps}fps ({long_edge}p)"
        print(f"  🎬 [{scene_name}] Đang render hoạt hoạ ({tier_label}, ink={ink_path})...")
        cmd_render = [
            PYTHON_BIN,
            str(REPO_ROOT / "scripts" / "render_stream_whiteboard.py"),
            str(img_path),
            str(ann_path),
            str(raw_mp4),
            str(HAND_PATH),
            "--canvas-hex", canvas_hex,
            "--fps", str(fps),
            "--cap-long-edge", str(long_edge),
            "--ink-path", ink_path,
            "--color-fill", color_fill,
        ]
        t0 = time.time()
        res = subprocess.run(cmd_render, capture_output=True, text=True)
        if res.returncode != 0:
            print(f"  ❌ [{scene_name}] Lỗi render:\n{(res.stderr or res.stdout)[-500:]}")
            return False
        print(f"  ✓ [{scene_name}] Render xong trong {time.time() - t0:.1f}s -> {raw_mp4.name}")

    # 2. Ghép Audio Master Clock
    if not audio_path.exists():
        print(f"  ⚠️  [{scene_name}] Chưa có file âm thanh narration.wav, dừng ở video không tiếng.")
        return True

    cmd_mux = [
        "ffmpeg", "-y",
        "-i", str(raw_mp4),
        "-i", str(audio_path),
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        str(voice_mp4),
    ]
    res_mux = subprocess.run(cmd_mux, capture_output=True, text=True)
    if res_mux.returncode != 0:
        print(f"  ❌ [{scene_name}] Lỗi ghép âm thanh:\n{res_mux.stderr[-400:]}")
        return False
    print(f"  ✓ [{scene_name}] Đã ghép thuyết minh -> {voice_mp4.name}")

    # 3. Burn phụ đề chuẩn theo project.json
    sub_enabled = settings.get("subtitles", {}).get("enabled", True)
    if sub_enabled and srt_path.exists():
        ok = subtitle_styler.burn_subtitles_to_video(
            input_video=voice_mp4,
            srt_or_ass=srt_path,
            output_video=sub_mp4,
            project_dir=proj_dir,
        )
        if not ok:
            print(f"  ❌ [{scene_name}] Lỗi dập phụ đề!")
            return False
        preset_name = settings.get("subtitles", {}).get("preset", "dark_slate_obsidian")
        print(f"  ✓ [{scene_name}] Đã burn phụ đề (preset={preset_name}) -> {sub_mp4.name}")

    return True


def stitch_project_videos(proj_dir: Path, scene_names: List[str]) -> bool:
    if not scene_names:
        print("❌ Không có scene nào để ghép nối.")
        return False

    print("\n" + "=" * 68)
    print(f"🎞️  BƯỚC 5: GHÉP NỐI {len(scene_names)} PHÂN CẢNH THÀNH VIDEO HOÀN CHỈNH")
    print("=" * 68)

    merge_script = REPO_ROOT / "scripts" / "merge_scenes.py"

    # 1. Ghép bản có giọng đọc (không hardsub): full_course_voice.mp4
    voice_inputs = [proj_dir / "scenes" / s / f"{s}_voice.mp4" for s in scene_names]
    if all(p.exists() for p in voice_inputs):
        out_voice = proj_dir / "full_course_voice.mp4"
        cmd_v = [PYTHON_BIN, str(merge_script), "--inputs", *[str(p) for p in voice_inputs], "--output", str(out_voice)]
        res_v = subprocess.run(cmd_v, capture_output=True, text=True)
        if res_v.returncode != 0:
            print(f"❌ Lỗi ghép full_course_voice.mp4:\n{res_v.stderr[-400:]}")
            return False
        print(f"  ✓ Xuất thành công bản sạch có tiếng : {out_voice.name} ({out_voice.stat().st_size / 1024 / 1024:.2f} MB)")

    # 2. Ghép bản hoàn chỉnh có phụ đề: full_course_sub.mp4
    sub_inputs = [proj_dir / "scenes" / s / f"{s}_sub.mp4" for s in scene_names]
    if all(p.exists() for p in sub_inputs):
        out_sub = proj_dir / "full_course_sub.mp4"
        cmd_s = [PYTHON_BIN, str(merge_script), "--inputs", *[str(p) for p in sub_inputs], "--output", str(out_sub)]
        res_s = subprocess.run(cmd_s, capture_output=True, text=True)
        if res_s.returncode != 0:
            print(f"❌ Lỗi ghép full_course_sub.mp4:\n{res_s.stderr[-400:]}")
            return False
        print(f"  ✓ Xuất thành công bản kèm phụ đề    : {out_sub.name} ({out_sub.stat().st_size / 1024 / 1024:.2f} MB)")

    return True


def main():
    parser = argparse.ArgumentParser(description="Pipeline sản xuất tự động Whiteboard Animation theo cấu trúc dự án mới.")
    parser.add_argument("project", help="Tên dự án hoặc đường dẫn thư mục dự án (VD: projects/ten_du_an)")
    parser.add_argument(
        "--step",
        choices=["all", "prepare", "voice", "segment", "render", "stitch"],
        default="all",
        help="Chạy trọn gói (all) hoặc chỉ chạy 1 bước cụ thể",
    )
    parser.add_argument("--scenes", nargs="*", default=None, help="Chỉ xử lý các scene chỉ định (VD: scene_01 scene_02)")
    parser.add_argument("--draft", action="store_true", help="Chế độ xem thử nhanh (30fps, 960p)")
    parser.add_argument("--ink-path", choices=["skeleton", "grid"], default="skeleton", help="Thuật toán đi nét bút (mặc định: skeleton)")
    parser.add_argument("--color-fill", choices=["contour-wipe", "brush"], default="contour-wipe", help="Kiểu tô màu (mặc định: contour-wipe)")
    parser.add_argument("--sentence-tts", action="store_true", help="Buộc gọi TTS từng câu riêng biệt ở bước voice")
    parser.add_argument("--force", action="store_true", help="Bắt buộc chạy lại từ đầu các file đã tồn tại ở bước tương ứng")
    args = parser.parse_args()

    proj_dir = resolve_project_dir(args.project)
    settings = load_project_settings(proj_dir)

    print("=" * 68)
    print(f"🚀 PIPELINE HOẠT HOẠ WHITEBOARD ANIMATION — DỰ ÁN: {proj_dir.name}")
    print(f"   • Chế độ chạy : step={args.step} | {'DRAFT PREVIEW' if args.draft else 'PRODUCTION MASTER'}")
    print("=" * 68)

    # BƯỚC 1: Chuẩn hóa ảnh & tách lời thoại
    if args.step in ("all", "prepare"):
        prepare_scenes.prepare_project(proj_dir, target_scenes=args.scenes)

    scene_names = get_scene_names(proj_dir, args.scenes)
    if not scene_names:
        print("❌ Không tìm thấy phân cảnh nào để xử lý!")
        sys.exit(1)

    # BƯỚC 2: Tạo giọng đọc & Audio Master Clock
    if args.step in ("all", "voice"):
        ok_voice = batch_generate_voiceover.run_batch_voiceover(
            proj_dir,
            scenes=scene_names,
            sentence_mode=args.sentence_tts,
            force=args.force,
        )
        if not ok_voice:
            sys.exit(1)

    # BƯỚC 3: Phân vùng vi mô AI + OpenCV
    if args.step in ("all", "segment"):
        print("\n" + "=" * 68)
        print(f"🔍 BƯỚC 3: PHÂN VÙNG VI MÔ & ĐỒNG BỘ NHỊP VẼ ({len(scene_names)} CẢNH)")
        print("=" * 68)
        for s_name in scene_names:
            if not universal_ai_segmenter.segment_scene(proj_dir / "scenes" / s_name, proj_dir, force=args.force):
                sys.exit(1)

    # BƯỚC 4: Render video vẽ tay, ghép voice & burn phụ đề
    if args.step in ("all", "render"):
        print("\n" + "=" * 68)
        print(f"🎬 BƯỚC 4: KẾT XUẤT HOẠT HOẠ, LỒNG TIẾNG & DẬP PHỤ ĐỀ ({len(scene_names)} CẢNH)")
        print("=" * 68)
        for s_name in scene_names:
            print(f"\n▶ ĐANG XỬ LÝ [{s_name.upper()}]...")
            ok_render = render_and_composite_scene(
                proj_dir=proj_dir,
                scene_name=s_name,
                settings=settings,
                draft=args.draft,
                ink_path=args.ink_path,
                color_fill=args.color_fill,
                force=args.force,
            )
            if not ok_render:
                sys.exit(1)

    # BƯỚC 5: Ghép thành video bài giảng hoàn chỉnh (khi chạy toàn bộ các cảnh hoặc chỉ định --step stitch)
    all_existing_scenes = get_scene_names(proj_dir, None)
    if args.step == "stitch" or (args.step == "all" and len(scene_names) == len(all_existing_scenes)):
        if not stitch_project_videos(proj_dir, all_existing_scenes if args.step == "stitch" else scene_names):
            sys.exit(1)

    print("\n" + "=" * 68)
    print(f"🎉 HOÀN TẤT QUY TRÌNH CHO DỰ ÁN: {proj_dir}")
    print("=" * 68)


if __name__ == "__main__":
    main()
