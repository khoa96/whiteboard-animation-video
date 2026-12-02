---
name: hoat-hoa
description: >-
  Tự động kiểm tra đầu vào, chuẩn hóa ảnh, tạo giọng đọc Google AI Studio TTS,
  phân vùng vi mô AMSS v3.0 (0 API Key, Subagent song song + Hậu kiểm 13 tiêu chí)
  và kết xuất video hoạt hoạ bảng trắng có phụ đề chuẩn project.json.
  Dùng khi người dùng gõ /hoat-hoa hoặc báo đã bỏ đủ file đầu vào và muốn chạy dựng video.
---

# Skill `/hoat-hoa` — Tự Động Dựng Video Whiteboard Animation (AMSS v3.0)

Skill này thay người dùng chạy toàn bộ pipeline hoạt hoạ mà không cần nhớ lệnh terminal, **không tốn bất kỳ lệnh gọi API Key nào ở bước phân vùng ảnh**, mặc định chạy **Subagent song song** cho toàn bộ các cảnh và nghiệm thu qua **13 tiêu chí bất biến**.

> **Lưu ý môi trường Python:** Trên Windows dùng `.\.venv\Scripts\python.exe`, trên macOS/Linux dùng `.venv/bin/python` (dưới đây ký hiệu chung là `<VENV_PY>`).

## Các bước thực hiện

1. **Xác định dự án cần hoạt hoạ:**
   - Nếu người dùng ghi rõ tên dự án (VD: `/hoat-hoa tu_vung_gia_dinh_a1`), dùng `projects/<ten_du_an>`.
   - Nếu người dùng không ghi tên, tự kiểm tra thư mục `projects/`. Nếu chỉ có 1 dự án thì chọn luôn; nếu có nhiều dự án thì hỏi người dùng chọn dự án nào.

2. **Kiểm tra nguyên liệu đầu vào & chạy Pha 1 (Chuẩn hóa):**
   ```bash
   <VENV_PY> scripts/prepare_scenes.py projects/<ten_du_an>
   ```
   - Nếu thiếu ảnh trong `images/` hoặc thiếu lời thoại trong `script_draft.srt` / `storyboard.md`, dừng lại và báo rõ cho người dùng biết đang thiếu tệp nào (bằng tiếng Việt dễ hiểu).
   - Nếu ảnh vi phạm vùng phụ đề đáy (`Y >= 860`), cảnh báo rõ để người dùng quyết định thay ảnh hay tiếp tục.

3. **Chạy Pha 2 (Tạo giọng đọc Google AI Studio TTS & Audio Master Clock):**
   ```bash
   <VENV_PY> scripts/batch_generate_voiceover.py projects/<ten_du_an>
   ```
   - Báo cho người dùng tổng số cảnh đã tạo xong giọng đọc (`narration.wav`, `input.srt`, `timing_cues.json`) kèm đường dẫn để nghe thử nếu muốn.

4. **Chạy Pha 3 — Phân vùng Vi mô AMSS v3.0 (Zero API Key + Subagents Song Song + Cổng Kiểm Thử 13 Tiêu Chí):**
   - **Bước 4.1 — Tách ứng viên nguyên tử bằng OpenCV (`Set-of-Marks`, \$0 API):**
     ```bash
     <VENV_PY> scripts/universal_ai_segmenter.py projects/<ten_du_an> --mode prepare-som --force
     ```
     Lệnh này sinh tức thì `scene_XX.candidates.json`, `scene_XX_candidates.png` và `scene_XX.som_context.json` cho mọi cảnh với độ phủ mực 100%.
   - **Bước 4.2 — Điều phối Subagent Song Song (Mặc định cho toàn bộ các cảnh cùng lúc):**
     - Khởi chạy **song song trong cùng 1 lượt** các lệnh `invoke_subagent` (`TypeName="self"`, khuyến nghị đặt `Model="flash"` để xử lý siêu tốc trong 10–15 giây cho toàn bộ các cảnh cùng lúc).
     - Giao nhiệm vụ rõ cho mỗi Subagent của `scene_XX`:
       1. Dùng `read_file` mở xem trực tiếp ảnh `scenes/scene_XX/scene_XX_candidates.png` và tệp `scenes/scene_XX/scene_XX.som_context.json`.
       2. Đối chiếu từng mã ứng viên `C01, C02...` với `storyboardContext` và `cues`, sau đó ghi tệp `scenes/scene_XX/scene_XX.semantic_plan.json` theo cấu trúc:
          ```json
          {
            "elements": [
              {
                "sources": ["C02"],
                "label": "Tiêu đề: PARENTS",
                "role": "title",
                "cue_index": 1
              }
            ]
          }
          ```
       3. **Quy tắc ngữ nghĩa bắt buộc khi lập `semantic_plan.json`:**
          - **Tách riêng từng dòng chữ song ngữ / đa dòng (`S1`):** Tuyệt đối không gộp từ tiếng Anh (`father`) và nghĩa tiếng Việt (`bố`) vào chung 1 phần tử; phải tách thành 2 phần tử liên tiếp (`Hình minh họa` → `Từ tiếng Anh` → `Nghĩa tiếng Việt`).
          - **Tách độc lập 100% các dấu nhấn & ký hiệu đánh dấu (`S4`):** Mọi dấu gạch chân từ khóa (`role: "underline"`), dấu tích đáp án đúng (`role: "checkmark"` ✓), vòng khoanh tròn (`role: "circle"`), dấu ngoặc/mũi tên nối (`role: "connector"` / `"arrow"`), tia nhấn (`role: "accent"`) phải là **1 đối tượng độc lập riêng biệt**, vẽ sau từ khóa tương ứng.
          - **Khóa bảo mật đáp án bài tập (`T2`):** Dấu tích `✓` hoặc đáp án điền khuyết chỉ được gắn vào `cue_index` công bố đáp án **sau khi kết thúc nhịp `[PAUSE]` / đếm ngược suy nghĩ**.
          - **Tính nguyên khối hình minh họa (`S3`) & Khung bao (`T1`):** Nếu 1 bức tranh nhóm (VD: gia đình 4 người được kịch bản gọi chung) tách thành nhiều mã `Cxx` sát nhau, gộp vào `sources: ["C06", "C07", "C08"]`; khung viền ngoài đặt `role: "container"` ở đầu nhóm.
          - Đảm bảo **100% mọi mã `C01..Cn`** trong `som_context.json` đều được đưa vào `elements`.
   - **Bước 4.3 — Biên dịch & Chạy Cổng Kiểm Thử 13 Tiêu Chí Vòng 2:**
     Sau khi các Subagents song song hoàn tất ghi `semantic_plan.json`, chạy:
     ```bash
     <VENV_PY> scripts/universal_ai_segmenter.py projects/<ten_du_an> --mode compile-plan --force
     ```
     - Kiểm tra kết quả đầu ra phải đạt **`PASS 13/13`** trên toàn bộ các cảnh (`G1–G4`, `S1–S4`, `P1–P2`, `T1–T3`) và mở xem nhanh `scene_XX_regions.png`.
   - **Điểm dừng duyệt nhẹ:** Gửi đường dẫn các ảnh `scenes/scene_XX/scene_XX_regions.png` kèm điểm kiểm định `13/13` và hỏi người dùng chọn 1 trong 3 lựa chọn:
     - **"Chạy nháp nhanh"** (30fps, ~10 giây/cảnh để xem thử nhịp vẽ & phụ đề trước).
     - **"Xuất bản chính thức luôn"** (60fps, Full HD 1920x1080).
     - **"Muốn chỉnh lại vùng vẽ"** (gợi ý gõ `/chinh-vung` để mở giao diện kéo thả trên trình duyệt).

5. **Chạy Pha 4 & Pha 5 (Render hoạt hoạ, lồng tiếng, dập phụ đề theo `project.json` & ghép full video):**
   - Nếu người dùng chọn **Chạy nháp nhanh**:
     ```bash
     <VENV_PY> scripts/run_production_pipeline.py projects/<ten_du_an> --step render --draft --force
     <VENV_PY> scripts/run_production_pipeline.py projects/<ten_du_an> --step stitch
     ```
   - Nếu người dùng chọn **Xuất bản chính thức (60fps Full HD)**:
     ```bash
     <VENV_PY> scripts/run_production_pipeline.py projects/<ten_du_an> --step render --force
     <VENV_PY> scripts/run_production_pipeline.py projects/<ten_du_an> --step stitch
     ```
   - Lưu ý: Phụ đề luôn tự động đọc cấu hình từ `projects/<ten_du_an>/project.json` thông qua `scripts/subtitle_styler.py`.

6. **Bàn giao thành phẩm:**
   - Gửi link bấm trực tiếp tới 2 tệp video hoàn chỉnh tại gốc dự án:
     - `projects/<ten_du_an>/full_course_sub.mp4` *(Bản hoàn chỉnh có tiếng + phụ đề)*
     - `projects/<ten_du_an>/full_course_voice.mp4` *(Bản sạch có tiếng, không hardsub)*
