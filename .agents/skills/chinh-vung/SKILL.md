---
name: chinh-vung
description: >-
  Mở giao diện trình duyệt trực quan để người dùng kéo thả chỉnh sửa khung vùng vẽ,
  thứ tự xuất hiện và thời gian vẽ của từng cảnh mà không cần sửa file JSON thủ công.
  Dùng khi người dùng gõ /chinh-vung hoặc muốn sửa lại vùng vẽ trước khi render.
---

# Skill `/chinh-vung` — Chỉnh Sửa Vùng Vẽ Trực Quan Trên Trình Duyệt

Skill này giúp người dùng phổ thông tự kéo chỉnh khung vùng vẽ, đổi thứ tự (1, 2, 3...) hoặc chỉnh thời gian xuất hiện bằng chuột ngay trên trình duyệt Chrome/Edge.

## Các bước thực hiện

1. **Xác định dự án và cảnh cần chỉnh sửa:**
   - Mặc định kiểm tra `projects/<ten_du_an>/scenes/scene_01` (hoặc cảnh cụ thể người dùng nêu, ví dụ `scene_02`).

2. **Khởi chạy máy chủ xem trước cục bộ (chạy nền IsDaemon=true):**
   ```bash
   .venv/bin/python scripts/preview_server.py --dir projects/<ten_du_an>/scenes/<scene_XX>
   ```
   - Máy chủ sẽ tự mở trình duyệt tại `http://localhost:8000` kèm ảnh và khung vùng của cảnh.

3. **Hướng dẫn người dùng thao tác nhanh:**
   - **Kéo cạnh/góc khung chữ nhật** trên ảnh để ôm đúng đối tượng cần vẽ.
   - **Kéo thả danh sách bên phải** để đổi thứ tự vẽ (1 → 2 → 3...).
   - **Bấm nút Phát (Play)** để xem mô phỏng thứ tự hiện hình.
   - Sửa xong bấm nút **"Lưu cảnh này"** (hệ thống tự ghi trực tiếp vào file `scene_XX.annotation.json`).

4. **Sau khi người dùng báo đã lưu xong:**
   - Xuất lại ảnh kiểm tra `scene_XX_regions.png` bằng `scripts/render_annotation_preview.py`.
   - Hỏi người dùng có muốn render lại cảnh đó và ghép lại video hoàn chỉnh bằng `/hoat-hoa` không.

