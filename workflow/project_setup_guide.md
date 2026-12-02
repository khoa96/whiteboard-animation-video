# HƯỚNG DẪN KHỞI TẠO DỰ ÁN MỚI & CHUẨN BỊ ĐẦU VÀO
## (Project Scaffolding & Input Specification Guide)

Tài liệu này hướng dẫn cách tạo nhanh một dự án mới từ mẫu chuẩn (`templates/project_template`) chỉ bằng **1 câu lệnh duy nhất**, cách chuẩn bị các tệp đầu vào và kích hoạt quá trình hoạt hoạ.

---

## I. TẠO DỰ ÁN MỚI BẰNG 1 CÂU LỆNH ĐƠN GIẢN

Mở terminal tại thư mục gốc của kho mã nguồn và chạy:

```bash
.venv/bin/python scripts/init_project.py <ten_du_an> --title "Tiêu đề bài giảng"
```

**Ví dụ thực tế:**
```bash
.venv/bin/python scripts/init_project.py thi_hien_tai_don_a1 --title "Thì Hiện Tại Đơn trong Tiếng Anh (A1)"
```

*(Nếu muốn đổi giọng đọc riêng cho dự án ngay từ lúc tạo, thêm cờ `--voice <voice_id_hoac_ten_prebuilt>`).*

> **Mẹo dùng với AI Agent:** Bạn chỉ cần nhắn: *"Tạo dự án mới `thi_hien_tai_don_a1` với tiêu đề `Thì Hiện Tại Đơn trong Tiếng Anh (A1)`"*, Agent sẽ tự động chạy lệnh trên cho bạn.

---

## II. CẤU TRÚC THƯ MỤC ĐƯỢC SINH TỰ ĐỘNG

Ngay sau khi chạy lệnh, hệ thống sao chép nguyên bản cấu hình từ `templates/project_template/` sang `projects/<ten_du_an>/`:

```text
projects/<ten_du_an>/
├── project.json       # Cấu hình kỹ thuật dự án, giọng đọc & style phụ đề (kế thừa từ template)
├── brief.md           # [BẮT BUỘC 1] Brief, Mục tiêu học tập, Bảng màu, Voice Direction & Scene Matrix
├── script_draft.srt   # [BẮT BUỘC 2] Kịch bản lời thoại chia theo [SCENE 01], [SCENE 02]... (hoặc .txt)
├── storyboard.md      # [KHUYẾN NGHỊ] Bảng đối chiếu: Câu thoại số mấy <-> Vẽ chi tiết nào (1, 2, 3...)
├── images/            # [BẮT BUỘC 3] Thư mục đặt ảnh tĩnh 16:9 đã tạo & kiểm định
│   └── README.md      # Quy chuẩn ảnh nguồn
└── scenes/            # Thư mục làm việc tự động sinh ra khi bắt đầu phân vùng & hoạt hoạ
```

---

## III. QUY CHUẨN CÁC TỆP ĐẦU VÀO TRƯỚC KHI HOẠT HOẠ

Sau khi có khung thư mục, bạn cập nhật/cung cấp các thành phần đầu vào sau:

### 1. `brief.md` — `[BẮT BUỘC 1]`
- Chứa thông tin tổng quan bài giảng, mục tiêu học tập (`LO1`, `LO2`...), bảng 5 mã màu chuẩn (`#FFFFFF`, `#202124`, `#3478D4`, `#22A895`, `#F5A623`), định hướng giọng đọc (**Voice Direction**) và bảng **Scene Matrix** tổng thể.
- Giúp hệ thống và AI nắm ngữ cảnh sư phạm xuyên suốt toàn bài.

### 2. `script_draft.srt` — `[BẮT BUỘC 2]`
- Chứa kịch bản lời thoại của toàn video. Hỗ trợ linh hoạt 3 cách cung cấp:
  1. **Cách khuyên dùng:** Đánh dấu `[SCENE 01]`, `[SCENE 02]`, `[SCENE 03]`... ngay đầu câu thoại mở màn của mỗi cảnh trong `script_draft.srt` (hoặc `script_draft.txt`).
  2. **Đối chiếu qua `storyboard.md`:** Giữ `script_draft.srt` sạch không có thẻ `[SCENE XX]`, và ghi số câu thoại `#1`, `#2`... trong bảng của từng `## [SCENE XX]` tại `storyboard.md`.
  3. **Tệp rời theo cảnh:** Đặt trực tiếp `scenes/scene_01/script.txt`, `scenes/scene_02/script.txt`...
- **Nhịp dừng tương tác (Thinking Pause):** Nếu trong `script_draft.srt` có khoảng cách thời gian giữa 2 câu liên tiếp $\ge 2.0\text{s}$ (ví dụ dừng 3–4 giây chờ học viên chọn đáp án), hoặc bạn viết dòng `[PAUSE 3 SECONDS]`, pipeline sẽ tự động chèn đúng khoảng lặng đó vào âm thanh thật.

### 3. `storyboard.md` — `[KHUYẾN NGHỊ]`
- Bảng đối chiếu chi tiết cho từng cảnh: **Thứ tự vẽ (1, 2, 3...)** $\leftrightarrow$ **Câu thoại số mấy (`#1`, `#2`...)** $\leftrightarrow$ **Chi tiết nào trên ảnh được vẽ ra** $\leftrightarrow$ **Vai trò (`title`, `container`, `item_row`, `illustration`, `question_prompt`, `answer_reveal`, `accent`)**.
- Đặc biệt quan trọng với các cảnh có **câu hỏi trắc nghiệm / điền từ**: giúp bộ phân vùng AI tách rời hoàn toàn phần *Đề bài* (vẽ trước khi nghỉ) và phần *Đáp án / Dấu tick `✓`* (chỉ vẽ khi đọc tới câu giải đáp).

### 4. Thư mục `images/` — `[BẮT BUỘC 3]`
- Đặt các ảnh tĩnh minh họa từng cảnh: `scene_01.png` (hoặc `.jpg`), `scene_02.png`, `scene_03.png`...
- **Tiêu chuẩn bắt buộc của ảnh:**
  - Tỉ lệ `16:9`, độ phân giải $\ge 1376 \times 768$ (hệ thống tự chuẩn hóa Lanczos về `1920x1080`).
  - Nền trắng thuần `#FFFFFF`, không vân giấy, không bóng đổ, **không vẽ sẵn bàn tay hay cây bút**.
  - **Subtitle Safe Zone:** Để trống hoàn toàn dải đáy ảnh (`Y: 860–1080` trên hệ `1920x1080`) để phụ đề không bao giờ đè lên hình vẽ.
  - Các chữ, khung viền, mũi tên và icon tách rời thoáng đãng ($\ge 25\text{px}$), không dính nét.

### 5. Tùy chỉnh Style Phụ đề tại `project.json` *(Tùy chọn)*
Mặc định mọi dự án mới kế thừa style phụ đề chính thức `dark_slate_obsidian` từ `templates/project_template/project.json` (viên nang kính mờ `#14171F` độ mở 75%, viền `#334155`, chữ trắng `Be Vietnam Pro Bold` 60pt tự co giãn vừa 1 hàng). Nếu muốn đổi preset (`whiteboard_modern`, `pastel_capsule`, `crisp_white_card`...) hoặc cỡ chữ, chỉ cần chỉnh mục `"subtitles"` trong `project.json`.

---

## IV. KÍCH HOẠT HOẠT HOẠ SAU KHI CÓ ĐỦ ĐẦU VÀO

Khi đã đặt đủ các tệp đầu vào vào `projects/<ten_du_an>/`, bạn có thể:

1. **Chạy bản nháp nhanh (30fps, 960p) để kiểm tra nhịp vẽ & phụ đề:**
   ```bash
   .venv/bin/python scripts/run_production_pipeline.py <ten_du_an> --draft
   ```
2. **Chạy bản xuất bản chính thức (60fps, Full HD 1920x1080):**
   ```bash
   .venv/bin/python scripts/run_production_pipeline.py <ten_du_an> --force
   ```

Chi tiết từng pha xử lý kỹ thuật xem tại [workflow.md](file:///Users/nguyendangkhoa/Documents/whiteboard-animation-video/workflow/workflow.md).
