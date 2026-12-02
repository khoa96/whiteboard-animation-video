---
name: whiteboard-video
description: Phân tích, phân vùng vi mô và hoạt hoạ video vẽ tay bảng trắng (2D Whiteboard Animation, nền #FFFFFF, 60fps) từ cấu trúc đầu vào chuẩn tại projects/<ten_du_an>/ (brief.md, script_draft.srt, storyboard.md, images/scene_XX.png). Khởi tạo dự án mới bằng 1 câu lệnh từ templates/project_template, tạo giọng đọc song ngữ bằng tts-voiceover-engine (Google AI Studio TTS), phân vùng nguyên tử 0% overlap (AI Vision + OpenCV), kết xuất nét bút liền mạch 90:10 và dập phụ đề động theo cấu hình project.json.
---
# Skill Hoạt Hoạ Video Bảng Trắng (Whiteboard Animation Production)

Skill này hướng dẫn AI Agent thực hiện quy trình **khởi tạo dự án, kiểm định nguyên liệu đầu vào, tạo giọng nói (Audio Master Clock), phân vùng vi mô và kết xuất hoạt hoạ bảng trắng** theo chuẩn mới của kho mã nguồn.

**Ngôn ngữ giao tiếp:** Luôn trao đổi, giải thích, đặt nhãn vùng và báo cáo kết quả cho người dùng bằng **tiếng Việt** (trừ khi người dùng yêu cầu ngôn ngữ khác).

---

## 1. Khởi tạo Dự án Mới từ Template (1 Câu Lệnh)

Khi người dùng yêu cầu tạo dự án mới, chạy ngay lệnh khởi tạo từ `templates/project_template/`:

```bash
.venv/bin/python scripts/init_project.py <ten_du_an> --title "Tiêu đề bài giảng"
```

Lệnh này tự động dựng cây thư mục tại `projects/<ten_du_an>/` gồm `project.json` (quy định độ phân giải `1920x1080`, `60fps`, `voice` và style phụ đề `dark_slate_obsidian`), cùng các tệp mẫu chờ người dùng điền nguyên liệu đầu vào.

---

## 2. Cấu Trúc Đầu Vào Chuẩn Của Một Dự Án

Trước khi bắt đầu phân vùng và hoạt hoạ, kiểm tra `projects/<ten_du_an>/` đã có đủ các thành phần sau:

```text
projects/<ten_du_an>/
├── project.json       # Cấu hình độ phân giải, FPS, voice & style phụ đề (sinh sẵn từ template)
├── brief.md           # [BẮT BUỘC 1] Brief, Mục tiêu học tập, Bảng màu, Voice Direction & Scene Matrix
├── script_draft.srt   # [BẮT BUỘC 2] Kịch bản lời thoại chia theo [SCENE 01], [SCENE 02]... (hoặc .txt theo scene)
├── storyboard.md      # [KHUYẾN NGHỊ] Bảng đối chiếu: Câu thoại số mấy <-> Vẽ chi tiết nào (thứ tự 1, 2, 3...)
└── images/            # [BẮT BUỘC 3] Thư mục chứa ảnh tĩnh 16:9 đã tạo & kiểm định
    ├── scene_01.png   # (hoặc .jpg — độ phân giải >= 1376x768, nền trắng #FFFFFF, không vẽ bàn tay)
    ├── scene_02.png
    └── scene_03.png
```

> **Nguyên tắc kiểm tra đầu vào:** Nếu thiếu `images/scene_XX.(png|jpg)` hoặc thiếu lời thoại (`script_draft.srt` / `.txt`), hãy thông báo rõ cho người dùng bổ sung trước khi chạy pipeline. Nếu phát hiện ảnh sai kiến thức, sai chính tả hoặc có nét vẽ xâm phạm nghiêm trọng vùng phụ đề đáy (`Y: 860–1080`), cảnh báo ngay để người dùng thay ảnh đạt chuẩn.

---

## 3. Quy Trình 5 Pha Phân Tích, Phân Vùng & Hoạt Hoạ

Mọi lệnh Python liên quan đến xử lý ảnh/video chạy qua môi trường cô lập `.venv/bin/python` (khởi tạo lần đầu bằng `python3 scripts/prepare_env.py`).

### Pha 1: Phân tích & Chuẩn hóa Đầu vào (`prepare_scenes.py`)
```bash
.venv/bin/python scripts/prepare_scenes.py projects/<ten_du_an>
```
- Kiểm tra tỷ lệ `16:9`, độ phân giải ($\ge 1376 \times 768$) và vùng an toàn phụ đề đáy (`Y: 860–1080`).
- Chuẩn hóa toàn bộ ảnh về `1920x1080` (Lanczos) và khử nhiễu nén JPG trên nền trắng về `#FFFFFF` tuyệt đối $\rightarrow$ `scenes/scene_XX/scene_XX.png`.
- Bóc tách lời thoại từng cảnh từ `script_draft.srt` (theo nhãn `[SCENE XX]` hoặc đối chiếu câu `#` trong `storyboard.md`, tự động bảo toàn khoảng nghỉ $\ge 2.0\text{s}$ thành `[PAUSE X.Xs]`) $\rightarrow$ `scenes/scene_XX/script.txt`.

### Pha 2: Tạo Giọng nói & Audio Master Clock (`batch_generate_voiceover.py`)
```bash
.venv/bin/python scripts/batch_generate_voiceover.py projects/<ten_du_an>
```
- Sử dụng động cơ duy nhất `tts-voiceover-engine` (Google AI Studio TTS) với `custom_voice_id` khai báo trong `project.json` / `.env`.
- Xuất bộ 3 tệp đồng hồ chủ vào từng thư mục `scenes/scene_XX/`:
  - `narration.wav`: Âm thanh lời giảng song ngữ chuẩn.
  - `input.srt`: Phụ đề chuẩn mili-giây của cảnh.
  - `timing_cues.json`: Mốc `startMs`, `endMs`, `durationMs` điều khiển thời gian vẽ từng phần tử.

### Pha 3: Phân vùng Vi mô AMSS v3.0 — Zero API Key & Đồng bộ Nhịp vẽ (`universal_ai_segmenter.py`)
```bash
# Bước 3.1: Tách ứng viên nguyên tử bằng OpenCV (Set-of-Marks, $0 API)
.venv/bin/python scripts/universal_ai_segmenter.py projects/<ten_du_an> --mode prepare-som --force

# Bước 3.2: Khởi chạy Subagents song song (invoke_subagent) cho tất cả các cảnh cùng lúc để tạo scene_XX.semantic_plan.json

# Bước 3.3: Biên dịch & Chạy Cổng Hậu Kiểm 13 Tiêu Chí Vòng 2
.venv/bin/python scripts/universal_ai_segmenter.py projects/<ten_du_an> --mode compile-plan --force
```
*(Trên Windows thay `.venv/bin/python` bằng `.\.venv\Scripts\python.exe`; nếu chạy CLI độc lập ngoài Agent chỉ cần gõ `<VENV_PY> scripts/universal_ai_segmenter.py projects/<ten_du_an> --force`).*
- Kết hợp **Micro-CV Engine (`micro_cv_segmenter.py`)** + **Antigravity Parallel Multimodal Subagents (0 API Key)** + **Cổng Kiểm Định 13 Tiêu Chí (`annotation_validator.py`)** để tạo `scene_XX.annotation.json`, `scene_XX.qa_report.json` và `scene_XX_regions.png`.
- **Quy tắc bất biến (13 Tiêu chí `G1–G4`, `S1–S4`, `P1–P2`, `T1–T3`):**
  1. **Đơn dòng văn bản & tách song ngữ (`S1`):** Mỗi dòng chữ là 1 vùng riêng (ví dụ `father` riêng, `bố` riêng), tuyệt đối không gộp nhiều dòng khi chạy tự động (tôn trọng gộp tay khi có `manualLocked: true` từ `/chinh-vung`).
  2. **Tách độc lập 100% ký hiệu nhấn mạnh (`S4`):** Mọi dấu gạch chân từ khóa (`underline`, cả khác màu lẫn cùng màu chữ), dấu tích đáp án (`checkmark` ✓), vòng khoanh tròn (`circle`), ngoặc/mũi tên nối (`connector`/`arrow`) và tia nhấn (`accent`) bắt buộc tách thành đối tượng độc lập.
  3. **Không gộp bảng nhiều dòng & Khóa đáp án sau `[PAUSE]` (`T1`, `T2`):** Khung viền ngoài gán `container` vẽ đầu; dấu tích `✓` / đáp án chỉ bắt đầu vẽ tại cue công bố đáp án sau khi hết thời gian nghỉ.
  4. **Chỉnh sửa trực quan (nếu cần):** Dùng `/chinh-vung` (`scripts/preview_server.py`) để mở `assets/preview.html`.

### Pha 4: Kết xuất Hoạt hoạ Bảng trắng, Lồng tiếng & Dập Phụ đề
```bash
# Bản nháp nhanh (30fps, 960p) để duyệt tốc độ và thứ tự nét vẽ:
.venv/bin/python scripts/run_production_pipeline.py projects/<ten_du_an> --step render --draft --force

# Bản chính thức chất lượng cao (60fps, Full HD 1920x1080):
.venv/bin/python scripts/run_production_pipeline.py projects/<ten_du_an> --step render --force
```
- Engine `render_stream_whiteboard.py` vẽ nét liền mạch với `assets/drawing-hand.png` trên nền `#FFFFFF` (chữ, khung, mũi tên: 100% `ink`; hình có mảng màu: 90% `ink` + 10% `contour-wipe`).
- Ghép `narration.wav` $\rightarrow$ `scene_XX_voice.mp4`.
- Dập phụ đề ASS tự động qua `subtitle_styler.py` dựa trên cấu hình `"subtitles"` trong `project.json` (mặc định preset `dark_slate_obsidian`) $\rightarrow$ `scene_XX_sub.mp4`. **Tuyệt đối không dùng lệnh FFmpeg hardcode `FontSize=13,MarginV=4` cũ.**

### Pha 5: Ghép Nối Xuất Bản Toàn Bài
```bash
.venv/bin/python scripts/run_production_pipeline.py projects/<ten_du_an> --step stitch
```
- Xuất 2 video thành phẩm tại gốc `projects/<ten_du_an>/`:
  - `full_course_voice.mp4` (có thuyết minh, không dính phụ đề cứng).
  - `full_course_sub.mp4` (bản hoàn chỉnh có thuyết minh + phụ đề chuẩn style `project.json`).

*(Lưu ý: Nếu người dùng yêu cầu chạy tự động toàn bộ từ đầu đến cuối không dừng trung gian, chạy 1 lệnh duy nhất: `.venv/bin/python scripts/run_production_pipeline.py projects/<ten_du_an>`).*

---

## 4. Tham Chiếu Cấu Hình `annotation.json`

```json
{
  "sceneId": "scene_01",
  "imagePath": "scene_01.png",
  "sceneDurationMs": 15200,
  "canvas": { "width": 1920, "height": 1080 },
  "elements": [
    {
      "id": "el-01-title",
      "sequence": 1,
      "label": "Tiêu đề bài học",
      "elementType": "title",
      "type": "title",
      "colorMode": "auto",
      "action": "write_text",
      "region": { "x": 480, "y": 80, "width": 960, "height": 92 },
      "reveal": {
        "startMs": 300,
        "durationMs": 1800,
        "protectedRegions": []
      }
    }
  ]
}
```

- `canvas.width` / `canvas.height`: Khớp chính xác kích thước ảnh chuẩn hóa (`1920x1080`).
- `region`: Số nguyên pixel trên hệ toạ độ gốc trên-trái `(0, 0)`.
- Phạm vi được phép vẽ của một vùng = `region` trừ đi các `region` của vùng vẽ sau (trừ vùng `container` chỉ giữ khung viền ngoài) và `reveal.protectedRegions`, đảm bảo vùng chưa tới lượt hoàn toàn ẩn.

---

## 5. Kiểm Tra Chất Lượng Trước Khi Bàn Giao

- Khung đầu tiên của mỗi cảnh trắng sạch `#FFFFFF`, chưa lộ nét vẽ nào.
- Bàn tay vẽ đúng chi tiết đang được nói tới; đáp án bài tập không bao giờ lộ trước khi hết nhịp `[PAUSE]`.
- Cuối mỗi cảnh giữ khung hình hoàn chỉnh tối thiểu `1.5s – 2.0s`.
- Phụ đề hiển thị đúng preset trong `project.json`, sắc nét, nằm gọn trong vùng đáy `Y: 860–1080` không che lấp nét vẽ.
- Tài liệu chi tiết xem thêm tại [workflow.md](workflow/workflow.md) và [project_setup_guide.md](workflow/project_setup_guide.md).
