#!/usr/bin/env python3
"""
scripts/init_project.py
Khởi tạo cấu trúc dự án mới từ templates/project_template chỉ bằng 1 câu lệnh.

Cách dùng:
    python3 scripts/init_project.py <ten_du_an> [--title "Tiêu đề bài giảng"] [--voice "voice_id_hoac_ten"] [-f]

Ví dụ:
    python3 scripts/init_project.py thi_hien_tai_don --title "Thì Hiện Tại Đơn (A1)"
"""

import sys
import json
import argparse
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = REPO_ROOT / "templates" / "project_template"


def init_project(target_path_str: str, title: str | None = None, voice: str | None = None, force: bool = False) -> Path:
    target_path = Path(target_path_str)

    # Nếu chỉ truyền tên dự án đơn lẻ -> tự động đặt trong projects/<ten_du_an>
    if not target_path.is_absolute() and len(target_path.parts) == 1:
        target_dir = REPO_ROOT / "projects" / target_path
    else:
        target_dir = target_path if target_path.is_absolute() else (REPO_ROOT / target_path)

    project_name = target_dir.name
    project_title = title if title else project_name.replace("_", " ").replace("-", " ").title()

    print("=" * 68)
    print(f"🎬 KHỞI TẠO DỰ ÁN WHITEBOARD ANIMATION: {project_name}")
    print(f"📁 Thư mục dự án: {target_dir}")
    print("=" * 68)

    if target_dir.exists():
        if not force and any(target_dir.iterdir()):
            print(f"⚠️  Thư mục '{target_dir}' đã tồn tại và không rỗng!")
            print("   Sử dụng cờ --force (-f) nếu bạn muốn khởi tạo đè các tệp mẫu.")
            sys.exit(1)
    else:
        target_dir.mkdir(parents=True, exist_ok=True)

    images_dir = target_dir / "images"
    scenes_dir = target_dir / "scenes"
    images_dir.mkdir(parents=True, exist_ok=True)
    scenes_dir.mkdir(parents=True, exist_ok=True)

    # 1. Sao chép & điền thông tin project.json trực tiếp từ templates/project_template/project.json
    tmpl_json_path = TEMPLATE_DIR / "project.json"
    if tmpl_json_path.exists():
        project_cfg = json.loads(tmpl_json_path.read_text(encoding="utf-8"))
    else:
        project_cfg = {"project_name": project_name, "title": project_title, "version": "1.0.0", "settings": {}}

    project_cfg["project_name"] = project_name
    project_cfg["title"] = project_title

    voice_cfg = project_cfg.setdefault("settings", {}).setdefault("voice", {})
    default_voice = voice_cfg.get("custom_voice_id", "voice_xnxd3uit2744")
    selected_voice = voice if voice else default_voice
    voice_cfg["custom_voice_id"] = selected_voice

    (target_dir / "project.json").write_text(
        json.dumps(project_cfg, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )
    print("  ✓ Đã tạo: project.json      (Cấu hình độ phân giải, FPS, voice & style phụ đề)")

    # Hàm tiện ích render placeholder cho các file văn bản từ template
    def render_template_file(rel_src: str, dst_path: Path, label: str):
        src_file = TEMPLATE_DIR / rel_src
        content = src_file.read_text(encoding="utf-8") if src_file.exists() else ""
        content = (
            content
            .replace("new_whiteboard_project", project_name)
            .replace("[Tên Chủ Đề Dự Án]", project_title)
            .replace("voice_xnxd3uit2744", selected_voice)
        )
        dst_path.write_text(content, encoding="utf-8")
        print(f"  ✓ Đã tạo: {label}")

    # 2. Tạo brief.md, script_draft.srt, storyboard.md, images/README.md
    render_template_file("brief.md", target_dir / "brief.md", "brief.md          ([BẮT BUỘC 1] Brief, bảng màu, voice & Scene Matrix)")
    render_template_file("script_draft.srt", target_dir / "script_draft.srt", "script_draft.srt  ([BẮT BUỘC 2] Kịch bản lời thoại chia theo [SCENE XX])")
    render_template_file("storyboard.md", target_dir / "storyboard.md", "storyboard.md     ([KHUYẾN NGHỊ] Bảng đối chiếu câu thoại <-> chi tiết vẽ)")
    render_template_file("images/README.md", images_dir / "README.md", "images/README.md  ([BẮT BUỘC 3] Thư mục đặt ảnh tĩnh 16:9 scene_XX.png)")
    print("  ✓ Đã tạo: scenes/           (Thư mục làm việc tự động cho từng phân cảnh)")

    rel_proj = target_dir.relative_to(REPO_ROOT) if target_dir.is_relative_to(REPO_ROOT) else target_dir
    print("\n" + "-" * 68)
    print("✨ CẤU TRÚC DỰ ÁN ĐÃ SẴN SÀNG! BƯỚC TIẾP THEO:")
    print(f"  1. Điền nội dung vào:  {rel_proj}/brief.md")
    print(f"  2. Điền lời thoại vào: {rel_proj}/script_draft.srt (hoặc storyboard.md)")
    print(f"  3. Đặt ảnh 16:9 vào:   {rel_proj}/images/scene_01.png, scene_02.png...")
    print(f"  4. Chạy hoạt hoạ:      .venv/bin/python scripts/run_production_pipeline.py {rel_proj}")
    print("-" * 68 + "\n")
    return target_dir


def main():
    parser = argparse.ArgumentParser(description="Khởi tạo dự án Whiteboard Animation mới từ templates/project_template.")
    parser.add_argument("project_path", help="Tên dự án (tự lưu vào projects/<tên>) hoặc đường dẫn thư mục đích")
    parser.add_argument("--title", help="Tiêu đề bài giảng hiển thị trong project.json và brief.md")
    parser.add_argument("--voice", default=None, help="Ghi đè Custom Voice ID hoặc tên Prebuilt Voice")
    parser.add_argument("-f", "--force", action="store_true", help="Ghi đè các tệp mẫu nếu thư mục dự án đã tồn tại")

    args = parser.parse_args()
    init_project(args.project_path, title=args.title, voice=args.voice, force=args.force)


if __name__ == "__main__":
    main()
