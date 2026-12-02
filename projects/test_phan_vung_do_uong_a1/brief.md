# CREATIVE BRIEF — DRINKS VOCABULARY (TEST AMSS v3.0 — 2 SCENES)

## 1. Tổng quan dự án
- **Tên dự án:** `test_phan_vung_do_uong_a1`
- **Chủ đề:** Từ vựng Đồ uống quen thuộc (`water`, `milk`, `juice`) + Mẫu câu `I like ...`
- **Mục tiêu kiểm thử thuật toán AMSS v3.0:**
  - **Scene 01 (~35s):** Kiểm tra tách **khung viền rỗng (`container`)**, tách **từng cột/từng dòng song ngữ (`water` / `nước`, `milk` / `sữa`, `juice` / `nước ép`)** không nhảy nét, và tách **tia nhấn / gạch chân** độc lập.
  - **Scene 02 (~35s):** Kiểm tra **khóa đáp án sau nhịp nghỉ `[PAUSE 3 SECONDS]`**, tách độc lập **dấu tích đáp án đúng (`✓`)**, và tách **gạch chân nhấn mạnh từ khóa (`underline`)** dưới câu mẫu `I like juice.`.
- **Định dạng:** 2D Whiteboard Animation, 16:9 (`1920x1080`), nền trắng thuần `#FFFFFF`.

## 2. Bảng màu chuẩn
- `#FFFFFF`: Nền bảng trắng thuần
- `#202124`: Đen mực (tiêu đề, viền nhân vật, câu mẫu)
- `#3478D4`: Xanh dương (từ vựng tiếng Anh)
- `#22A895`: Xanh cổ vịt (nghĩa tiếng Việt & dấu tích `✓`)
- `#F5A623`: Cam nhấn mạnh (gạch chân từ khóa, tia nhấn)

## 3. Vùng an toàn phụ đề
- Giữ trống hoàn toàn dải đáy **`Y = 860–1080 px`** (màu trắng `#FFFFFF`).

## 4. Scene Matrix
| Scene | Thời lượng | Mục tiêu | Nội dung hiển thị chính |
|---|---:|---|---|
| **SCENE 01** | ~35s | Học 3 từ vựng đồ uống trong khung | Tiêu đề `DRINKS` (`Đồ uống`), khung chữ nhật bo góc, 3 cột: cốc nước (`water` / `nước`), hộp sữa (`milk` / `sữa`), ly nước ép (`juice` / `nước ép`) |
| **SCENE 02** | ~35s | Kiểm tra ghi nhớ + Mẫu câu | Câu hỏi `WHAT IS THIS?`, hình ly nước ép, 2 đáp án `milk` và `juice`, dấu tích `✓` ở `juice`, câu mẫu `I like juice.` (gạch chân cam dưới `juice`) |
