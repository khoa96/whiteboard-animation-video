---
name: tao-du-an
description: >-
  Khởi tạo nhanh một dự án video Whiteboard Animation mới từ templates/project_template
  mà người dùng không cần nhớ câu lệnh terminal. Dùng khi người dùng gõ /tao-du-an
  hoặc muốn tạo dự án mới với chủ đề, thời lượng và trình độ mong muốn.
---

# Skill `/tao-du-an` — Khởi Tạo Dự Án Whiteboard Animation Mới

Skill này giúp người dùng phổ thông tạo khung dự án chuẩn chỉ bằng cách nói chủ đề (không cần gõ hay nhớ bất kỳ lệnh terminal nào).

## Các bước thực hiện

1. **Xác định thông tin dự án từ lời nhắn của người dùng:**
   - **Tiêu đề bài giảng** (`--title`): Ví dụ `"Từ vựng chủ đề gia đình (A1)"`.
   - **Tên thư mục dự án** (`<ten_du_an>`): Tự chuyển tiêu đề thành slug tiếng Việt không dấu, viết thường, nối bằng gạch dưới `_` (ví dụ: `tu_vung_gia_dinh_a1`).
   - **Giọng đọc** *(tùy chọn)*: Nếu người dùng không yêu cầu giọng riêng, dùng mặc định của kênh trong `templates/project_template/project.json`.

2. **Chạy lệnh khởi tạo tự động (người dùng không cần tự gõ):**
   ```bash
   .venv/bin/python scripts/init_project.py <ten_du_an> --title "<Tiêu đề bài giảng>"
   ```
   *(Nếu cần chỉ định giọng riêng, thêm `--voice <ten_hoac_voice_id>`).*

3. **Cập nhật thông tin ban đầu vào `brief.md` (nếu người dùng đã nêu sẵn chủ đề, thời lượng, đối tượng):**
   - Điền sẵn các thông tin người dùng vừa cung cấp (Chủ đề, Trình độ, Thời lượng mục tiêu) vào phần 1 của `projects/<ten_du_an>/brief.md` để người dùng đỡ phải điền lại.

4. **Hướng dẫn ngắn gọn cho người dùng bước tiếp theo (bằng ngôn ngữ đời thường, dễ hiểu):**
   - Gửi link bấm trực tiếp tới thư mục `projects/<ten_du_an>/` và 4 mục đầu vào cần chuẩn bị:
     1. `brief.md` *(Bắt buộc)* — Mục tiêu bài học, bảng màu & danh sách cảnh.
     2. `script_draft.srt` *(Bắt buộc)* — Lời thoại chia theo `[SCENE 01]`, `[SCENE 02]`...
     3. `storyboard.md` *(Khuyến nghị)* — Bảng đối chiếu câu thoại số mấy vẽ chi tiết nào.
     4. Thư mục `images/` *(Bắt buộc)* — Thả các ảnh `scene_01.png`, `scene_02.png`... (tỉ lệ 16:9, nền trắng, không vẽ bàn tay, để trống 20% đáy cho phụ đề).
   - Nhắc người dùng: *"Khi nào chuẩn bị xong các tệp trên (hoặc muốn tôi hỗ trợ viết khung trước), chỉ cần gõ `/hoat-hoa` để hệ thống tự dựng video!"*

