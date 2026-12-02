---
name: hoat-hoa
description: >-
  Tự động kiểm tra đầu vào, chuẩn hóa ảnh, tạo giọng đọc Google AI Studio TTS,
  phân vùng vi mô và kết xuất video hoạt hoạ bảng trắng có phụ đề chuẩn project.json.
  Dùng khi người dùng gõ /hoat-hoa hoặc báo đã bỏ đủ file đầu vào và muốn chạy dựng video.
---

# Skill `/hoat-hoa` — Tự Động Dựng Video Whiteboard Animation

Skill này thay người dùng chạy toàn bộ pipeline hoạt hoạ mà không cần nhớ bất kỳ lệnh terminal nào, đồng thời dừng ở các mốc quan trọng để người dùng dễ kiểm soát chất lượng.

## Các bước thực hiện

1. **Xác định dự án cần hoạt hoạ:**
   - Nếu người dùng ghi rõ tên dự án (VD: `/hoat-hoa tu_vung_gia_dinh_a1`), dùng `projects/<ten_du_an>`.
   - Nếu người dùng không ghi tên, tự kiểm tra thư mục `projects/`. Nếu chỉ có 1 dự án thì chọn luôn; nếu có nhiều dự án thì hỏi người dùng chọn dự án nào.

2. **Kiểm tra nguyên liệu đầu vào & chạy Pha 1 (Chuẩn hóa):**
   ```bash
   .venv/bin/python scripts/prepare_scenes.py projects/<ten_du_an>
   ```
   - Nếu thiếu ảnh trong `images/` hoặc thiếu lời thoại trong `script_draft.srt` / `storyboard.md`, dừng lại và báo rõ cho người dùng biết đang thiếu tệp nào (bằng tiếng Việt dễ hiểu).
   - Nếu ảnh vi phạm vùng phụ đề đáy (`Y >= 860`), cảnh báo rõ để người dùng quyết định thay ảnh hay tiếp tục.

3. **Chạy Pha 2 (Tạo giọng đọc Google AI Studio TTS & Audio Master Clock):**
   ```bash
   .venv/bin/python scripts/batch_generate_voiceover.py projects/<ten_du_an>
   ```
   - Báo cho người dùng tổng số cảnh đã tạo xong giọng đọc (`narration.wav`, `input.srt`, `timing_cues.json`) kèm đường dẫn để nghe thử nếu muốn.

4. **Chạy Pha 3 (Phân vùng vi mô AI Vision + OpenCV):**
   ```bash
   .venv/bin/python scripts/universal_ai_segmenter.py projects/<ten_du_an>
   ```
   - Gửi đường dẫn các ảnh kiểm tra vùng `scenes/scene_XX/scene_XX_regions.png` để người dùng xem nhanh thứ tự vẽ (1, 2, 3...).
   - **Điểm dừng duyệt nhẹ:** Hỏi người dùng xác nhận 1 trong 3 lựa chọn:
     - **"Chạy nháp nhanh"** (30fps, ~10 giây/cảnh để xem thử nhịp vẽ & phụ đề trước).
     - **"Xuất bản chính thức luôn"** (60fps, Full HD 1920x1080).
     - **"Muốn chỉnh lại vùng vẽ"** (gợi ý gõ `/chinh-vung` để mở giao diện kéo thả trên trình duyệt).

5. **Chạy Pha 4 & Pha 5 (Render hoạt hoạ, lồng tiếng, dập phụ đề theo `project.json` & ghép full video):**
   - Nếu người dùng chọn **Chạy nháp nhanh**:
     ```bash
     .venv/bin/python scripts/run_production_pipeline.py projects/<ten_du_an> --step render --draft --force
     .venv/bin/python scripts/run_production_pipeline.py projects/<ten_du_an> --step stitch
     ```
   - Nếu người dùng chọn **Xuất bản chính thức (60fps Full HD)**:
     ```bash
     .venv/bin/python scripts/run_production_pipeline.py projects/<ten_du_an> --step render --force
     .venv/bin/python scripts/run_production_pipeline.py projects/<ten_du_an> --step stitch
     ```
   - Lưu ý: Phụ đề luôn tự động đọc cấu hình từ `projects/<ten_du_an>/project.json` thông qua `scripts/subtitle_styler.py`.

6. **Bàn giao thành phẩm:**
   - Gửi link bấm trực tiếp tới 2 tệp video hoàn chỉnh tại gốc dự án:
     - `projects/<ten_du_an>/full_course_sub.mp4` *(Bản hoàn chỉnh có tiếng + phụ đề)*
     - `projects/<ten_du_an>/full_course_voice.mp4` *(Bản sạch có tiếng, không hardsub)*

