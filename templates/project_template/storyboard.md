# STORYBOARD ĐỐI CHIẾU ÂM THANH & HÌNH VẼ: [Tên Chủ Đề Dự Án]

> Tài liệu này đối chiếu từng câu thoại trong `script_draft.srt` với thứ tự xuất hiện của các chi tiết vẽ trên từng ảnh `images/scene_XX.png`. Bộ phân vùng AI (`universal_ai_segmenter.py`) sẽ đọc trực tiếp bảng này để gán `sequence` và mốc `startMs` chuẩn xác.

---

## [SCENE 01] — Mở đầu (`images/scene_01.png`)

| Thứ tự vẽ | Câu thoại `#` | Từ khóa kích hoạt | Chi tiết vẽ trên bảng | Loại đối tượng (`role`) |
| :---: | :---: | :--- | :--- | :---: |
| 1 | `#1` | `"bài học hôm nay"` | Tiêu đề chính trên cùng của cảnh | `title` |
| 2 | `#2` | `"ví dụ quen thuộc"` | Hình minh họa / cụm ngữ liệu đặt vấn đề | `illustration` |
| 3 | `#3` | `"nguyên tắc cốt lõi"` | Nhãn nhấn mạnh hoặc gạch chân trọng tâm | `accent` |

---

## [SCENE 02] — Giảng giải chính (`images/scene_02.png`)

| Thứ tự vẽ | Câu thoại `#` | Từ khóa kích hoạt | Chi tiết vẽ trên bảng | Loại đối tượng (`role`) |
| :---: | :---: | :--- | :--- | :---: |
| 1 | `#4` | `"quy tắc quan trọng"` | Khung viền / tiêu đề quy tắc trung tâm | `container` |
| 2 | `#4` | `"ghi nhớ"` | Nội dung công thức hoặc dòng quy tắc số 1 | `text` |
| 3 | `#5` | `"hai trường hợp"` | Nhánh / Cột ví dụ đối chiếu trái và phải | `item_row` |

---

## [SCENE 03] — Luyện tập & Tổng kết (`images/scene_03.png`)

> Lưu ý với cảnh có câu hỏi tương tác: Luôn tách riêng **Đề bài** (vẽ trước khi dừng suy nghĩ) và **Đáp án / Dấu tick ✔** (chỉ vẽ khi đọc tới câu công bố đáp án).

| Thứ tự vẽ | Câu thoại `#` | Từ khóa kích hoạt | Chi tiết vẽ trên bảng | Loại đối tượng (`role`) |
| :---: | :---: | :--- | :--- | :---: |
| 1 | `#6` | `"phản xạ nhanh"` | Tiêu đề bài tập & khung câu hỏi | `container` |
| 2 | `#7` | `"chọn đáp án"` | Nội dung đề bài và các lựa chọn (chưa lộ đáp án) | `question_prompt` |
| 3 | `#8` | `"Đáp án chính xác"` | Dấu tick `✓` / khoanh tròn đáp án đúng & chốt quy tắc | `answer_reveal` |

