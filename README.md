# Hệ Thống Sản Xuất Video Vẽ Tay Bảng Trắng (Whiteboard Animation Engine)

Hệ thống tự động hóa quá trình **phân tích đầu vào, tạo giọng nói song ngữ (Google AI Studio TTS), phân vùng vi mô 0% chồng lấn và kết xuất hoạt hoạ vẽ tay bảng trắng 60fps** kèm phụ đề động chuẩn thiết kế.

---

## 🚀 Cài Đặt Môi Trường (Chạy 1 Lần Đầu)

Yêu cầu máy đã cài sẵn **Python 3.10+**, **Node.js 18+** và **FFmpeg** (có trong `PATH`).

```bash
# 1. Tạo môi trường ảo Python (.venv) và cài OpenCV, NumPy, PyAV, Pillow
python3 scripts/prepare_env.py

# 2. Cài đặt thư viện cho động cơ tạo giọng nói Google AI Studio TTS
cd tts-voiceover-engine && npm install && cd ..

# 3. Tạo file .env và điền GEMINI_API_KEY
cp .env.example .env
```

Mở `.env` để khai báo khóa API từ Google AI Studio và mã giọng đọc của kênh:
```env
GEMINI_API_KEY=your_google_ai_studio_api_key_here
TTS_MODEL_MODE=gemini-3.8-flash-tts
CUSTOM_VOICE_ID=voice_xnxd3uit2744
PREBUILT_FALLBACK_VOICE=Achird
```

---

## 🎬 Quy Trình Tạo Dự Án Mới & Hoạt Hoạ Trong 3 Bước

### Bước 1: Tạo khung dự án từ Template bằng 1 câu lệnh
```bash
.venv/bin/python scripts/init_project.py <ten_du_an> --title "Tiêu đề bài giảng"
```
Lệnh trên tự động khởi tạo thư mục `projects/<ten_du_an>/` theo mẫu chuẩn từ `templates/project_template/` (bao gồm `project.json` quy định sẵn style phụ đề `dark_slate_obsidian`).

### Bước 2: Cung cấp các tệp đầu vào tại `projects/<ten_du_an>/`
```text
projects/<ten_du_an>/
├── project.json       # Sinh tự động từ template (chứa cấu hình video, voice & style phụ đề)
├── brief.md           # [BẮT BUỘC 1] Brief, Mục tiêu học tập, Bảng màu, Voice Direction & Scene Matrix
├── script_draft.srt   # [BẮT BUỘC 2] Kịch bản lời thoại chia theo [SCENE 01], [SCENE 02]... (hoặc .txt theo scene)
├── storyboard.md      # [KHUYẾN NGHỊ] Bảng đối chiếu: Câu thoại số mấy <-> Vẽ chi tiết nào (thứ tự 1, 2, 3...)
└── images/            # [BẮT BUỘC 3] Thư mục chứa ảnh tĩnh 16:9 đã tạo & kiểm định
    ├── scene_01.png   # (hoặc .jpg — độ phân giải >= 1376x768, nền trắng #FFFFFF, không vẽ bàn tay)
    ├── scene_02.png
    └── scene_03.png
```

### Bước 3: Chạy phân tích, phân vùng và hoạt hoạ
```bash
# Chạy bản nháp nhanh (30fps, 960p) để xem thử nhịp vẽ và phụ đề:
.venv/bin/python scripts/run_production_pipeline.py <ten_du_an> --draft

# Chạy bản xuất bản chính thức (60fps, Full HD 1920x1080):
.venv/bin/python scripts/run_production_pipeline.py <ten_du_an> --force
```

Sau khi hoàn tất, 2 video thành phẩm sẽ xuất hiện ngay tại `projects/<ten_du_an>/`:
- `full_course_voice.mp4`: Bản ghép toàn bài có giọng thuyết minh (chưa gắn phụ đề cứng).
- `full_course_sub.mp4`: Bản hoàn chỉnh có thuyết minh + phụ đề động theo `project.json`.

> Có thể chạy tách lẻ từng bước (`--step prepare`, `--step voice`, `--step segment`, `--step render`, `--step stitch`) hoặc mở trình chỉnh sửa vùng trực quan trên trình duyệt qua `.venv/bin/python scripts/preview_server.py --dir projects/<ten_du_an>/scenes/scene_01`.

---

## 📁 Cấu Trúc Kho Mã Nguồn

```text
whiteboard-animation-video/
├── .env                              # Cấu hình API Key Google AI Studio & Voice ID
├── SKILL.md                          # Hướng dẫn vận hành chuẩn cho AI Agent
├── VOICE_OVER_GUIDE.md               # Tài liệu kỹ thuật động cơ TTS & Audio Master Clock
├── VOICES.md                         # Danh mục 30 giọng đọc Google AI Studio
├── assets/
│   ├── drawing-hand.png              # Asset bàn tay cầm bút vẽ
│   ├── fonts/                        # Bộ phông chữ chuẩn (Be Vietnam Pro, Lexend, Montserrat...)
│   └── preview.html                  # Giao diện trình duyệt xem & kéo chỉnh vùng vẽ
├── templates/
│   ├── project_template/             # Khung dự án mẫu (project.json, brief.md, script_draft.srt, storyboard.md)
│   └── image_prompt_master_v2.2.md   # Quy chuẩn Master Prompt tạo ảnh tĩnh đầu vào (tham khảo)
├── tts-voiceover-engine/             # Động cơ tạo giọng nói TypeScript (Google AI Studio TTS)
│   ├── config/voice-persona.json     # Thiết kế chân dung Custom Voice ID của kênh
│   └── src/                          # Mã nguồn TTS, Script Preprocessor & Multimodal Aligner
├── workflow/
│   ├── project_setup_guide.md        # Hướng dẫn tạo dự án 1 câu lệnh & quy chuẩn đầu vào
│   └── workflow.md                   # Quy trình kỹ thuật chi tiết 5 pha hoạt hoạ
├── scripts/
│   ├── prepare_env.py                # Khởi tạo & kiểm tra môi trường Python (.venv)
│   ├── init_project.py               # Lệnh tạo dự án mới từ templates/project_template
│   ├── prepare_scenes.py             # Kiểm định ảnh 16:9, chuẩn hóa 1920x1080 & tách thoại từng cảnh
│   ├── universal_semantic_segmenter.py # Kiểm định vùng an toàn phụ đề đáy & khoảng hở nét CV
│   ├── batch_generate_voiceover.py   # Gọi tts-voiceover-engine hàng loạt cho các cảnh
│   ├── universal_ai_segmenter.py     # Phân vùng vi mô AI Vision + OpenCV (0% overlap)
│   ├── render_annotation_preview.py  # Xuất ảnh đánh số kiểm tra vùng vẽ (_regions.png)
│   ├── preview_server.py             # Máy chủ cục bộ chỉnh sửa trực tiếp annotation trên trình duyệt
│   ├── stream_render.py              # Lõi thuật toán đường bút skeleton & ghép bàn tay vẽ
│   ├── render_stream_whiteboard.py   # Engine kết xuất video bảng trắng 60fps
│   ├── subtitle_styler.py            # Bộ biên dịch & dập phụ đề ASS đọc từ project.json
│   ├── merge_scenes.py               # Ghép nối không suy hao các cảnh MP4
│   └── run_production_pipeline.py    # Điều phối tự động trọn gói Pha 1 -> Pha 5
└── projects/                         # Nơi lưu trữ các dự án sản xuất
```

---

## 📚 Tài Liệu Chi Tiết

- [Hướng dẫn khởi tạo dự án & chuẩn bị đầu vào](workflow/project_setup_guide.md)
- [Quy trình hoạt hoạ 5 pha chi tiết](workflow/workflow.md)
- [Hướng dẫn động cơ Voice-Over (`tts-voiceover-engine`)](VOICE_OVER_GUIDE.md)
- [Thư viện 30 giọng đọc Google AI Studio](VOICES.md)
- [Giấy phép MIT](LICENSE)
