# QUY TRÌNH HOẠT HOẠ VIDEO WHITEBOARD ANIMATION (CHUẨN MỚI)
## (Post-Handoff Analysis, Segmentation & Animation Master Workflow)

---

## I. TỔNG QUAN & TRIẾT LÝ VẬN HÀNH

Quy trình này nhận **bộ nguyên liệu tiền kỳ đã kiểm định** trong `projects/<ten_du_an>/` (`brief.md`, `script_draft.srt`, `storyboard.md`, `images/scene_XX.png`) và chuyển hóa thành video diễn hoạt bảng trắng hoàn chỉnh có thuyết minh song ngữ và phụ đề động.

### 4 Nguyên tắc kỹ thuật bất biến
1. **Audio Master Clock (Âm thanh dẫn nhịp tuyệt đối):** Luôn sinh giọng nói thật bằng `tts-voiceover-engine` (Google AI Studio TTS) trước để lấy mốc mili-giây thực tế (`timing_cues.json` & `input.srt`), sau đó mới gắn thời gian vẽ cho từng vùng hình ảnh.
2. **Atomic Segmentation & Zero Overlap (Phân vùng vi mô 0% chồng lấn):** Không bao giờ gộp cả một bảng/thẻ lớn thành một vùng duy nhất. Mọi cảnh được tách thành khung viền rỗng (`container` vẽ đầu), từng dòng nội dung (`item_row`), hình vẽ (`illustration`), câu hỏi (`question_prompt`) và đáp án (`answer_reveal` vẽ sau nhịp nghỉ).
3. **Pure White & 90:10 Stream Drawing:** Toàn bộ canvas chuẩn hóa `1920x1080` nền trắng tinh `#FFFFFF`. Chữ viết, khung, mũi tên đi nét mực 100% (`ink`); hình minh họa có màu đi nét 90% thời lượng rồi quét màu nhanh 10% (`contour-wipe`).
4. **Template-Driven Subtitle Styling:** Kiểu dáng phụ đề được quản lý tập trung tại `project.json` (mặc định preset `dark_slate_obsidian` — viên nang kính mờ bo góc Bézier, chữ `Be Vietnam Pro Bold`), kết xuất qua `subtitle_styler.py` hoàn toàn nằm trong vùng trống đáy `Y: 860–1080`.

---

## II. SƠ ĐỒ QUY TRÌNH TỔNG THỂ

```mermaid
flowchart TD
    INIT["BƯỚC 0: Khởi tạo dự án từ Template<br/>.venv/bin/python scripts/init_project.py ten_du_an --title '...'"] --> INPUT["Đầu vào tại projects/ten_du_an/<br/>• brief.md + project.json<br/>• script_draft.srt (hoặc .txt)<br/>• storyboard.md<br/>• images/scene_01.png, scene_02.png..."]
    INPUT --> P1["PHA 1: Chuẩn hóa Đầu vào (prepare_scenes.py)<br/>• Kiểm định ảnh 16:9, Safe Zone Y:860-1080<br/>• Resize 1920x1080 & khử nhiễu nền #FFFFFF<br/>• Tách thoại từng cảnh -> scenes/scene_XX/script.txt"]
    P1 --> P2["PHA 2: Giọng đọc & Đồng hồ chủ (batch_generate_voiceover.py)<br/>• Gọi tts-voiceover-engine (Google AI Studio TTS)<br/>• Xuất narration.wav, input.srt & timing_cues.json"]
    P2 --> P3["PHA 3: Phân vùng Vi mô AI + CV (universal_ai_segmenter.py)<br/>• Đọc ảnh + storyboard.md + timing_cues.json<br/>• Snap nét mực OpenCV -> scene_XX.annotation.json & _regions.png"]
    P3 --> QA3{"Kiểm tra / Tinh chỉnh vùng?<br/>(Tùy chọn)"}
    QA3 -- "Chỉnh tay trên trình duyệt" --> PREV["preview_server.py (assets/preview.html)<br/>Kéo chỉnh khung / thứ tự / thời gian & Lưu"]
    PREV --> P4
    QA3 -- "Đạt chuẩn" --> P4["PHA 4: Kết xuất Hoạt hoạ & Phụ đề<br/>• render_stream_whiteboard.py -> scene_XX.mp4<br/>• FFmpeg mux audio -> scene_XX_voice.mp4<br/>• subtitle_styler.py -> scene_XX_sub.mp4"]
    P4 --> P5["PHA 5: Ghép Xuất bản Toàn Bài (merge_scenes.py)<br/>• full_course_voice.mp4 (có tiếng, không hardsub)<br/>• full_course_sub.mp4 (có tiếng + phụ đề chuẩn)"]
```

---

## III. CHI TIẾT TỪNG PHA THỰC HIỆN

> **Chạy tự động trọn gói toàn bộ Pha 1 $\rightarrow$ Pha 5 bằng 1 lệnh:**
> ```bash
> .venv/bin/python scripts/run_production_pipeline.py <ten_du_an>
> ```
> Khi cần kiểm soát chất lượng từng khâu (hoặc chạy qua AI Agent có bước duyệt trung gian), thực hiện tuần tự từng pha dưới đây:

---

### BƯỚC 0: KHỞI TẠO DỰ ÁN & CUNG CẤP ĐẦU VÀO
```bash
.venv/bin/python scripts/init_project.py <ten_du_an> --title "Tiêu đề bài học"
```
Người dùng cung cấp `brief.md`, `script_draft.srt` (hoặc `.txt`), `storyboard.md` và ảnh `images/scene_XX.png` (hoặc `.jpg`). Xem chi tiết tại [project_setup_guide.md](file:///Users/nguyendangkhoa/Documents/whiteboard-animation-video/workflow/project_setup_guide.md).

---

### PHA 1: PHÂN TÍCH, KIỂM ĐỊNH & CHUẨN HÓA SCENE (`prepare_scenes.py`)
- **Mục tiêu:** Đưa mọi ảnh nguồn và kịch bản thô về cấu trúc làm việc đồng nhất trong `projects/<ten_du_an>/scenes/scene_XX/`.
- **Lệnh thực thi:**
  ```bash
  .venv/bin/python scripts/prepare_scenes.py projects/<ten_du_an>
  # Thêm --strict nếu muốn dừng ngay khi phát hiện nét vẽ xâm phạm vùng phụ đề Y >= 860
  ```
- **Xử lý tự động:**
  1. Kiểm tra tỷ lệ `16:9` và độ phân giải ($\ge 1376 \times 768$).
  2. Resize Lanczos về `1920x1080` (theo `project.json`) và khử nhiễu nén JPG trên nền trắng về đúng `RGB(255, 255, 255)` (`#FFFFFF`).
  3. Quét kiểm định `Subtitle Safe Zone` (`Y: 860–1080`) và cảnh báo nếu các cụm nét đặt quá sát nhau.
  4. Tách lời thoại từ `script_draft.srt` (theo thẻ `[SCENE XX]` hoặc theo bảng câu `#` trong `storyboard.md`, tự động bảo toàn khoảng nghỉ $\ge 2.0\text{s}$ thành `[PAUSE X.Xs]`) vào `scenes/scene_XX/script.txt`.

---

### PHA 2: TẠO GIỌNG NÓI & AUDIO MASTER CLOCK (`batch_generate_voiceover.py`)
- **Mục tiêu:** Sinh lời giảng song ngữ tự nhiên bằng Google AI Studio TTS và trích xuất mốc thời gian mili-giây chính xác cho từng câu thoại.
- **Lệnh thực thi:**
  ```bash
  .venv/bin/python scripts/batch_generate_voiceover.py projects/<ten_du_an>
  ```
- **Cơ chế hoạt động:**
  - Tự động đọc `custom_voice_id` từ `project.json` (hoặc `.env` / `tts-voiceover-engine/config/voice-persona.json`).
  - Với cảnh thông thường: chạy chế độ `--single-request` (sinh liền mạch cả cảnh trong 1 lượt gọi TTS + đồng bộ mili-giây qua Gemini Multimodal Aligner để giữ ngữ điệu tự nhiên và tiết kiệm quota).
  - Với cảnh có thẻ `[PAUSE ...]` (câu hỏi tương tác dừng chờ người học suy nghĩ): tự động chuyển sang chế độ `--sentence` để chèn khoảng lặng cơ học chuẩn từng mili-giây.
- **Đầu ra tại mỗi `scenes/scene_XX/`:** `narration.wav`, `input.srt`, `timing_cues.json`.

---

### PHA 3: PHÂN VÙNG VI MÔ & GẮN NHỊP HOẠT HOẠ (`universal_ai_segmenter.py`)
- **Mục tiêu:** Phân tích hình ảnh `scene_XX.png` đối chiếu với `storyboard.md`, `brief.md` và `timing_cues.json` để tạo danh sách vùng vẽ nguyên tử.
- **Lệnh thực thi:**
  ```bash
  .venv/bin/python scripts/universal_ai_segmenter.py projects/<ten_du_an>
  ```
- **Đầu ra tại mỗi `scenes/scene_XX/`:**
  - `scene_XX.annotation.json`: Chứa tọa độ pixel nguyên đã được OpenCV co khít 100% theo nét mực thật, gán `sequence`, `type`, `startMs`, `durationMs`.
  - `scene_XX_regions.png`: Ảnh bản đồ phân vùng trực quan (khung `container` chỉ vẽ viền rỗng không che nội dung con, từng phần tử có nhãn `[sequence] label (startMs-endMs)`).

#### Bước kiểm tra & tinh chỉnh trực quan *(Khi cần hiệu chỉnh tay)*:
1. Mở xem các ảnh `scenes/scene_XX/scene_XX_regions.png` để kiểm tra thứ tự vẽ và khung bao.
2. Nếu muốn kéo chỉnh khung vùng, đổi thứ tự hoặc chỉnh tay mili-giây trên trình duyệt, khởi chạy server xem trước cục bộ:
   ```bash
   .venv/bin/python scripts/preview_server.py --dir projects/<ten_du_an>/scenes/scene_01
   ```
   Sau khi bấm **Lưu** trên trình duyệt (hoặc sửa file JSON), có thể xuất lại ảnh kiểm tra vùng bằng:
   ```bash
   .venv/bin/python scripts/render_annotation_preview.py \
     projects/<ten_du_an>/scenes/scene_01/scene_01.png \
     projects/<ten_du_an>/scenes/scene_01/scene_01.annotation.json \
     projects/<ten_du_an>/scenes/scene_01/scene_01_regions.png
   ```

---

### PHA 4: HOẠT HOẠ BẢNG TRẮNG, LỒNG TIẾNG & DẬP PHỤ ĐỀ
- **Mục tiêu:** Kết xuất hiệu ứng bàn tay cầm bút vẽ mượt mà, ghép âm thanh `narration.wav` và burn phụ đề ASS theo đúng thiết kế trong `project.json`.
- **Lệnh thực thi nhanh (cho toàn dự án hoặc từng cảnh):**
  ```bash
  # Chế độ xem thử nhanh (30fps, 960p — mất ~8-12s/cảnh):
  .venv/bin/python scripts/run_production_pipeline.py projects/<ten_du_an> --step render --draft --force

  # Chế độ xuất bản chính thức (60fps, Full HD 1920x1080):
  .venv/bin/python scripts/run_production_pipeline.py projects/<ten_du_an> --step render --force
  ```
- *(Hoặc gọi lẻ từng công cụ nếu cần tinh chỉnh sâu một cảnh đơn lẻ)*:
  ```bash
  # 1. Render hoạt hoạ bảng trắng 60fps
  .venv/bin/python scripts/render_stream_whiteboard.py \
    scenes/scene_01/scene_01.png scenes/scene_01/scene_01.annotation.json \
    scenes/scene_01/scene_01.mp4 assets/drawing-hand.png \
    --canvas-hex "#FFFFFF" --fps 60 --cap-long-edge 1920 --ink-path skeleton --color-fill contour-wipe

  # 2. Mux âm thanh thuyết minh
  ffmpeg -y -i scenes/scene_01/scene_01.mp4 -i scenes/scene_01/narration.wav -c:v copy -c:a aac -b:a 192k scenes/scene_01/scene_01_voice.mp4

  # 3. Burn phụ đề theo style của project.json
  .venv/bin/python scripts/subtitle_styler.py burn \
    scenes/scene_01/scene_01_voice.mp4 scenes/scene_01/input.srt scenes/scene_01/scene_01_sub.mp4 \
    --project projects/<ten_du_an>
  ```

---

### PHA 5: GHÉP NỐI XUẤT BẢN VIDEO HOÀN CHỈNH
- **Lệnh thực thi:**
  ```bash
  .venv/bin/python scripts/run_production_pipeline.py projects/<ten_du_an> --step stitch
  ```
- **Hai sản phẩm bàn giao tại gốc `projects/<ten_du_an>/`:**
  1. `full_course_voice.mp4`: Video hoàn chỉnh đã ghép mọi phân cảnh và giọng thuyết minh (không dính phụ đề cứng — dùng khi đăng nền tảng cần bật/tắt CC).
  2. `full_course_sub.mp4`: Video xuất bản cuối cùng đã nhúng phụ đề động sắc nét theo cấu hình `project.json`.

---

## IV. CẤU TRÚC TỆP CHUẨN CỦA MỘT DỰ ÁN SAU KHI HOÀN TẤT

```text
projects/<ten_du_an>/
├── project.json                        # Cấu hình dự án & style phụ đề
├── brief.md                            # [Đầu vào 1] Brief & Scene Matrix
├── script_draft.srt                    # [Đầu vào 2] Kịch bản lời thoại gốc
├── storyboard.md                       # [Đầu vào khuyến nghị] Bảng đồng bộ câu thoại <-> nét vẽ
├── images/                             # [Đầu vào 3] Ảnh tĩnh gốc 16:9
│   ├── scene_01.png
│   └── scene_02.png
├── scenes/                             # Thư mục sản xuất tự động từng cảnh
│   └── scene_01/
│       ├── scene_01.png                # Ảnh đã chuẩn hóa 1920x1080 #FFFFFF
│       ├── script.txt                  # Lời thoại riêng của cảnh
│       ├── narration.wav               # Âm thanh Google AI Studio TTS
│       ├── input.srt                   # Phụ đề chuẩn mili-giây của cảnh
│       ├── input.ass                   # Phụ đề ASS biên dịch từ project.json
│       ├── timing_cues.json            # Đồng hồ chủ điều khiển nét vẽ
│       ├── scene_01.annotation.json    # Tọa độ & kịch bản vùng vẽ vi mô
│       ├── scene_01_regions.png        # Ảnh kiểm định các vùng vẽ
│       ├── scene_01.mp4                # Video hoạt hoạ thô (silent)
│       ├── scene_01_voice.mp4          # Video cảnh đã ghép giọng đọc
│       └── scene_01_sub.mp4            # Video cảnh đã gắn phụ đề
├── full_course_voice.mp4               # Thành phẩm toàn bài (có tiếng, không hardsub)
└── full_course_sub.mp4                 # Thành phẩm xuất bản cuối cùng (có tiếng + phụ đề)
```

---

## V. DANH MỤC NGHIỆM THU CHẤT LƯỢNG (QA CHECKLIST)

Trước khi bàn giao `full_course_sub.mp4`, kiểm tra nhanh 5 tiêu chí:
- [ ] **Khung đầu tiên của mỗi cảnh:** Trắng tinh `#FFFFFF`, không lộ trước bất kỳ nét mực hay màu sắc nào của các vùng vẽ sau.
- [ ] **Đồng bộ Hình – Tiếng:** Bút vẽ đúng chi tiết đang được nhắc tới trong lời giảng; ở cảnh câu hỏi tương tác, đáp án/dấu tick chỉ hiện ra **sau** khi hết thời gian dừng suy nghĩ.
- [ ] **Chuyển động nét bút:** Chữ viết và khung viền đi nét mượt, không giật cục hay nhấp nháy màu cuối cảnh.
- [ ] **Hiển thị phụ đề:** Phụ đề nằm gọn trong vùng trắng đáy màn hình (`Y: 860–1080`), không đè lên hình vẽ hay chữ trên bảng.
- [ ] **Âm thanh xuyên suốt:** Giọng đọc rõ ràng, phát âm tiếng Anh chuẩn xác, giữ khung hình hoàn chỉnh ở cuối mỗi cảnh tối thiểu `1.5s – 2.0s` trước khi chuyển cảnh.
