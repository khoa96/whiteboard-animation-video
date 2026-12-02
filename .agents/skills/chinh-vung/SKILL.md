---
name: chinh-vung
description: >-
  Mở giao diện trình duyệt trực quan để người dùng kéo thả chỉnh sửa khung vùng vẽ,
  thứ tự xuất hiện và thời gian vẽ của từng cảnh mà không cần sửa file JSON thủ công.
  Dùng khi người dùng gõ /chinh-vung hoặc muốn sửa lại vùng vẽ trước khi render.
---

# Skill `/chinh-vung` — Chỉnh Sửa Vùng Vẽ Trực Quan Trên Trình Duyệt

Skill này giúp người dùng tự kéo chỉnh khung vùng vẽ, đổi thứ tự (1, 2, 3...) hoặc chỉnh thời gian xuất hiện bằng chuột ngay trên trình duyệt Chrome/Edge.

> **Cơ chế Tôn trọng Chỉnh tay (Manual Lock):** Khi người dùng chủ động kéo giãn một khung bao trên trình duyệt (kể cả gộp 2 dòng chữ liên tiếp vào chung 1 khung) rồi bấm **Lưu cảnh này**, hệ thống tự động gắn cờ `"manualLocked": true` để giữ nguyên 100% khung người dùng vừa kéo (không tự ý cắt đôi lại khung), đồng thời thuật toán đi nét v3.0 vẫn viết tuần tự hết dòng trên rồi mới xuống dòng dưới mà không bao giờ nhảy nét.

## Các bước thực hiện

1. **Xác định dự án và cảnh cần chỉnh sửa:**
   - Mặc định kiểm tra `projects/<ten_du_an>/scenes/scene_01` (hoặc cảnh cụ thể người dùng nêu, ví dụ `scene_02`).

2. **Khởi chạy máy chủ xem trước cục bộ (chạy nền `IsDaemon=true`):**
   - Trên Windows:
     ```powershell
     .\.venv\Scripts\python.exe scripts/preview_server.py
     ```
   - Trên macOS/Linux:
     ```bash
     .venv/bin/python scripts/preview_server.py
     ```
   - Máy chủ tự mở trình duyệt tại `http://localhost:8000/assets/preview.html`.

3. **Hướng dẫn người dùng thao tác nhanh:**
   - **Kéo cạnh/góc khung chữ nhật** trên ảnh để ôm đúng đối tượng cần vẽ (hỗ trợ đầy đủ phân loại: `text`, `title`, `illustration`, `underline`, `checkmark`, `circle`, `connector`, `arrow`, `container`, `accent`).
   - **Kéo thả danh sách bên phải** để đổi thứ tự vẽ (1 → 2 → 3...).
   - **Bấm nút Phát (▶)** để xem mô phỏng thứ tự hiện hình.
   - Sửa xong bấm nút **"Lưu cảnh này"** (hệ thống tự ghi trực tiếp vào `scene_XX.annotation.json` và tự động vẽ lại `scene_XX_regions.png`).

4. **Sau khi người dùng báo đã lưu xong:**
   - Chạy kiểm định tôn trọng chỉnh tay (`scripts/annotation_validator.py projects/<ten_du_an> --auto-fix`) nếu cần cân chỉnh lại mốc thời gian không chồng lấn.
   - Hỏi người dùng có muốn render lại cảnh đó và ghép lại video hoàn chỉnh bằng `/hoat-hoa` không.
