# PROJECT BRIEF: [Tên Chủ Đề Dự Án]

## 1. Thông tin chung & Thông số kỹ thuật
- **Project Slug:** `new_whiteboard_project`
- **Chủ đề:** [Mô tả ngắn gọn chủ đề bài giảng / giải thích kiến thức]
- **Đối tượng người xem / Trình độ:** [Ví dụ: A1 - Người mới bắt đầu / Học sinh / Người đi làm]
- **Thời lượng mục tiêu:** [Ví dụ: 2 – 4 phút]
- **Tổng số phân cảnh (Scenes):** [Ví dụ: 3 scenes]
- **Khung hình & Vùng an toàn CV:**
  - Chuẩn đầu ra: `1920x1080` (16:9), nền trắng tinh `#FFFFFF`
  - Vùng vẽ hiệu dụng: `Y: 50–850`
  - Vùng an toàn phụ đề đáy (Subtitle Safe Zone): `Y: 860–1080` (để trắng hoàn toàn, không có chữ hay nét vẽ)
- **Bảng 5 mã màu chuẩn:**
  - Nền bảng trắng: `#FFFFFF`
  - Mực chính (Text / Line art): `#202124`
  - Nhấn cấu trúc / Khung hộp / Tiêu đề: `#3478D4`
  - Tích cực / Đáp án đúng / Nhánh phụ: `#22A895`
  - Cảnh báo / Lỗi sai / Gạch chân nhấn (`ACCENT`): `#F5A623`

---

## 2. Định hướng giọng đọc (Voice Direction — Google AI Studio TTS)
- **Động cơ sử dụng:** `tts-voiceover-engine` (cấu hình tại `project.json` và `.env`)
- **Mã giọng đọc (Voice ID):** `voice_xnxd3uit2744` (hoặc tên giọng Prebuilt như `Achird`, `Charon`, `Erinome`...)
- **Sắc thái & Nhịp độ:** Gần gũi, rõ ràng, tốc độ vừa phải (~130–145 từ tiếng Việt/phút); phát âm từ/câu tiếng Anh chuẩn General American, rõ âm cuối; chèn nhịp nghỉ suy nghĩ (`[PAUSE Xs]`) ở các câu hỏi tương tác.

---

## 3. Mục tiêu học tập & Phạm vi kiến thức
- **Mục tiêu học tập (Learning Objectives):**
  - `LO1`: [Mục tiêu số 1 người xem nắm được sau video]
  - `LO2`: [Mục tiêu số 2 người xem nắm được sau video]
  - `LO3`: [Mục tiêu vận dụng / tránh lỗi sai thường gặp]
- **Giới hạn phạm vi:**
  - *Trong phạm vi (In-scope):* [Các quy tắc và ví dụ trọng tâm]
  - *Ngoài phạm vi (Out-of-scope):* [Các ngoại lệ nâng cao không đưa vào để tránh quá tải]

---

## 4. Ma trận phân cảnh tổng thể (Scene Matrix)
| Scene | File ảnh nguồn | Mục đích sư phạm | Thời lượng dự kiến | Bố cục chính (Layout) | Ghi chú đặc biệt |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `SCENE 01` | `images/scene_01.png` | Mở đầu (Hook) & Đặt vấn đề | ~20s | So sánh trực quan / Đặt câu hỏi | — |
| `SCENE 02` | `images/scene_02.png` | Giảng giải quy tắc cốt lõi & Ví dụ | ~40s | Sơ đồ nhánh / 2 cột đối chiếu | — |
| `SCENE 03` | `images/scene_03.png` | Bài tập tương tác & Tổng kết | ~30s | Thẻ câu hỏi + Chốt quy tắc | Nghỉ `[PAUSE 3s]` trước đáp án |
