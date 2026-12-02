#!/usr/bin/env python3
"""
scripts/batch_generate_voiceover.py
Bước 2: Tự động sinh Audio Voice-Over (narration.wav) + Phụ đề chuẩn (input.srt)
+ Đồng hồ chủ (timing_cues.json) cho toàn bộ các phân cảnh trong dự án
bằng tts-voiceover-engine (Google AI Studio TTS).
"""

import sys
import json
import subprocess
from pathlib import Path
import argparse

REPO_ROOT = Path(__file__).resolve().parent.parent


def load_project_voice(proj_dir: Path) -> str | None:
    cfg_path = proj_dir / "project.json"
    if cfg_path.exists():
        try:
            data = json.loads(cfg_path.read_text(encoding="utf-8"))
            voice_cfg = data.get("settings", {}).get("voice", {})
            return voice_cfg.get("custom_voice_id") or voice_cfg.get("prebuilt_voice")
        except Exception:
            pass
    return None


def generate_voiceover_for_scene(
    scene_dir: Path,
    voice_id: str | None = None,
    sentence_mode: bool = False,
    force: bool = False
) -> bool:
    script_file = scene_dir / "script.txt"
    if not script_file.exists() or not script_file.read_text(encoding="utf-8").strip():
        print(f"⚠️  Bỏ qua {scene_dir.name}: không tìm thấy script.txt hợp lệ.")
        return False

    wav_file = scene_dir / "narration.wav"
    srt_file = scene_dir / "input.srt"
    cues_file = scene_dir / "timing_cues.json"

    if not force and wav_file.exists() and srt_file.exists() and cues_file.exists() and wav_file.stat().st_size > 1024:
        print(f"  ⚡ [{scene_dir.name}] Đã có sẵn narration.wav & timing_cues.json, bỏ qua (dùng --force để tạo lại).")
        return True

    # Nếu kịch bản có thẻ [PAUSE ...], ưu tiên chế độ từng câu (--sentence) để chèn khoảng lặng cơ học chính xác
    script_content = script_file.read_text(encoding="utf-8")
    has_explicit_pause = "[PAUSE" in script_content.upper() or "[SILENCE" in script_content.upper()
    use_sentence = sentence_mode or has_explicit_pause

    mode_label = "Sentence Master Clock (chèn PAUSE chính xác)" if use_sentence else "Single-Request + Multimodal Align"
    print(f"\n▶ [{scene_dir.name.upper()}] Đang tạo giọng đọc ({mode_label})...")

    cmd = [
        "npm", "--prefix", str(REPO_ROOT / "tts-voiceover-engine"), "run", "generate", "--",
        "--input", str(script_file.resolve()),
        "--output", str(wav_file.resolve()),
        "--srt", str(srt_file.resolve()),
        "--cues", str(cues_file.resolve()),
    ]
    if voice_id:
        cmd.extend(["--voice", voice_id])
    if use_sentence:
        cmd.append("--sentence")
    else:
        cmd.append("--single-request")

    res = subprocess.run(cmd, capture_output=True, text=True, shell=(sys.platform == "win32"))
    if res.returncode != 0:
        err_msg = (res.stderr or res.stdout)[-500:]
        print(f"  ❌ Lỗi sinh voiceover cho {scene_dir.name}:\n{err_msg}")
        return False

    print(f"  ✓ Hoàn tất {scene_dir.name} -> {wav_file.name}, {srt_file.name}, {cues_file.name}")
    return True


def run_batch_voiceover(
    proj_dir: Path,
    scenes: list[str] | None = None,
    voice_override: str | None = None,
    sentence_mode: bool = False,
    force: bool = False
) -> bool:
    proj_dir = proj_dir.resolve()
    scenes_dir = proj_dir / "scenes"
    if not scenes_dir.exists():
        print(f"❌ Không tìm thấy thư mục scenes tại: {scenes_dir} (hãy chạy prepare_scenes.py trước).")
        return False

    scene_dirs = sorted([d for d in scenes_dir.iterdir() if d.is_dir() and d.name.startswith("scene_")])
    if scenes:
        wanted = set(scenes)
        scene_dirs = [d for d in scene_dirs if d.name in wanted]

    if not scene_dirs:
        print(f"❌ Không tìm thấy thư mục scene_XX nào trong {scenes_dir}.")
        return False

    voice_id = voice_override or load_project_voice(proj_dir)

    print("=" * 68)
    print(f"🎙️ BƯỚC 2: TẠO GIỌNG ĐỌC & AUDIO MASTER CLOCK ({len(scene_dirs)} CẢNH)")
    print(f"   • Dự án    : {proj_dir.name}")
    print(f"   • Giọng đọc: {voice_id or '(Mặc định từ .env / voice-persona.json)'}")
    print("=" * 68)

    success_count = 0
    for s_dir in scene_dirs:
        if generate_voiceover_for_scene(s_dir, voice_id=voice_id, sentence_mode=sentence_mode, force=force):
            success_count += 1

    print("\n" + "=" * 68)
    print(f"🎉 KẾT QUẢ VOICE-OVER: Hoàn tất {success_count}/{len(scene_dirs)} phân cảnh!")
    print("=" * 68)
    return success_count == len(scene_dirs)


def main():
    parser = argparse.ArgumentParser(description="Tự động sinh Voice-Over cho các phân cảnh trong dự án.")
    parser.add_argument("project_dir", type=Path, help="Đường dẫn thư mục dự án (VD: projects/ten_du_an)")
    parser.add_argument("--scenes", nargs="*", help="Danh sách scene cụ thể cần chạy (VD: scene_01 scene_02)")
    parser.add_argument("--voice", default=None, help="Ghi đè Custom Voice ID hoặc tên giọng Prebuilt")
    parser.add_argument("--sentence", action="store_true", help="Bắt buộc gọi TTS từng câu thay vì gom 1 request/scene")
    parser.add_argument("--force", action="store_true", help="Bắt buộc tạo lại audio kể cả khi đã có sẵn")
    args = parser.parse_args()

    ok = run_batch_voiceover(
        args.project_dir,
        scenes=args.scenes,
        voice_override=args.voice,
        sentence_mode=args.sentence,
        force=args.force
    )
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
