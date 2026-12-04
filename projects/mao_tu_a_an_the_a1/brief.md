# PROJECT BRIEF: CÁCH DÙNG MẠO TỪ A, AN VÀ THE (A1 — 60 GIÂY)

## 1. Thông tin chung & Thông số kỹ thuật
- **Project Slug:** `mao_tu_a_an_the_a1`
- **Chủ đề:** Phân biệt và sử dụng 3 mạo từ cơ bản trong tiếng Anh: **a**, **an**, và **the** (Articles: A, An, The)
- **Đối tượng người xem / Trình độ:** CEFR A1 — Người Việt mới bắt đầu học tiếng Anh, học sinh mất gốc cần nắm nhanh quy tắc cốt lõi trong 1 phút.
- **Thời lượng mục tiêu:** ~60 giây (`00:01:00`)
- **Tổng số phân cảnh (Scenes):** 3 phân cảnh (trong đó **SCENE 03** là **Scene Tổng Kết** cô đọng toàn bài)
- **Khung hình & Vùng an toàn CV:**
  - Chuẩn đầu ra: `1920x1080` (16:9), nền trắng tinh `#FFFFFF`
  - Vùng vẽ hiệu dụng: `Y: 50–860`
  - Vùng an toàn phụ đề đáy (Subtitle Safe Zone): `Y: 860–1080` (để trắng hoàn toàn `#FFFFFF`, tuyệt đối không có chữ, viền hay nét vẽ xâm phạm)
- **Bảng 5 mã màu chuẩn:**
  - Nền bảng trắng: `#FFFFFF`
  - Mực chính (Text / Line art / Viền khung): `#202124`
  - Xanh dương giáo dục (Mạo từ trọng tâm `a`, `an`, `the`, mũi tên dẫn hướng, chi tiết nhấn): `#3478D4`
  - Xanh cổ vịt (Nghĩa tiếng Việt, nhãn chú thích phân loại): `#22A895`
  - Cam nhấn mạnh (Gạch chân nhấn mạnh, điểm nhấn minh họa chọn lọc): `#F5A623`

---

## 2. Định hướng giọng đọc (Voice Direction — Google AI Studio TTS)
- **Động cơ sử dụng:** `tts-voiceover-engine` (cấu hình tại `project.json`)
- **Mã giọng đọc (Voice ID):** `voice_xnxd3uit2744` (Model: `gemini-3.8-flash-tts`)
- **Sắc thái & Nhịp độ:** Gần gũi, sáng rõ, hào hứng vừa phải; tốc độ ~130–140 từ tiếng Việt/phút phù hợp nhịp video 60 giây ngắn gọn.
- **Phát âm tiếng Anh:** Chuẩn General American; đọc rõ và nhấn nhẹ vào các cụm trọng tâm (`a book`, `an apple`, `I see a dog`, `The dog is cute`, `the sun`). Mỗi câu thoại ngắn gọn (39–58 ký tự) để vừa vặn 1 dòng phụ đề `dark_slate_obsidian` không bị co chữ.

---

## 3. Mục tiêu học tập & Phạm vi kiến thức
- **Mục tiêu học tập (Learning Objectives):**
  - `LO1`: Hiểu bản chất **a / an** đều mang nghĩa *"một"* và dùng cho danh từ số ít **chưa xác định / bất kỳ**.
  - `LO2`: Phân biệt được khi nào dùng **a** (trước **âm phụ âm**, vd: `a book`) và khi nào dùng **an** (trước **âm nguyên âm**, vd: `an apple`).
  - `LO3`: Hiểu 2 trường hợp cốt lõi dùng **the** cho vật **đã xác định**: (1) vật đã được nhắc tới trước đó (`I see a dog.` → `The dog is cute.`), và (2) vật duy nhất (`the sun`).
  - `LO4`: Ghi nhớ nhanh bảng tổng kết 3 cột và mẹo cốt lõi ở cảnh cuối: **`A / AN = bất kỳ`** vs. **`THE = đã xác định`**.
- **Giới hạn phạm vi (Scope Control cho video 60s):**
  - *Trong phạm vi (In-scope):* Quy tắc âm phụ âm (`a book`), âm nguyên âm (`an apple`), nhắc lại lần 2 (`a dog` → `the dog`), vật duy nhất (`the sun`), và bảng tổng kết 3 mạo từ.
  - *Ngoài phạm vi (Out-of-scope):* Không đưa vào các ngoại lệ nâng cao (`an hour`, `a university`), mạo từ rỗng (zero article), tên quốc gia/sông/núi hay danh từ không đếm được để tránh quá tải trong 60 giây.

---

## 4. Ma trận phân cảnh tổng thể (Scene Matrix)

| Scene | Khung thời gian | Thời lượng | File ảnh nguồn | Mục đích sư phạm | Nội dung hiển thị chính & Bố cục (Layout) | Nhịp dẫn chuyện (Narration Beat) |
| :--- | :---: | :---: | :--- | :--- | :--- | :--- |
| **`SCENE 01`** | `00:00 – 00:20` | ~20s | `images/scene_01.png` | Mở đầu (Hook) & Phân biệt **`A` vs. `AN`** | Tiêu đề `A & AN` (`Một cái bất kỳ`). Bố cục 2 cột thoáng đối xứng:<br>• **Trái:** `a` (gạch chân cam) → `+ âm phụ âm` → hình quyển sách → `a book` / `một quyển sách`<br>• **Phải:** `an` (gạch chân cam) → `+ âm nguyên âm` → hình quả táo → `an apple` / `một quả táo` | Hứa hẹn học xong trong 1 phút; giải thích `a`/`an` đều là "một" chưa xác định; đối chiếu `a book` và `an apple`. |
| **`SCENE 02`** | `00:20 – 00:40` | ~20s | `images/scene_02.png` | Giảng giải **`THE`** (Đã xác định & Duy nhất) | Tiêu đề `THE` (`Đã xác định`). Bố cục 2 tầng rõ ràng:<br>• **Tầng trên (trái → phải):** hình chú chó + `I see a dog.` (`Lần đầu (chưa rõ)`) → mũi tên xanh `→` → hình chú chó vui vẻ + `The dog is cute.` (gạch chân cam dưới `The`, nhãn `Nhắc lại (đã rõ)`)<br>• **Tầng dưới (giữa):** hình mặt trời + `the sun` / `mặt trời (duy nhất)` | Chuyển sang `the`; minh họa chuyển biến từ `a dog` (lần đầu) sang `the dog` (nhắc lại); bổ sung vật duy nhất `the sun`. |
| **`SCENE 03`** | `00:40 – 01:00` | ~20s | `images/scene_03.png` | **Scene Tổng Kết (Summary)** & Chốt mẹo nhớ nhanh | Tiêu đề `SUMMARY` (`Tổng kết: A, AN, THE`). 1 khung bo góc lớn (đệm lề trong ≥45px) chứa 3 cột gọn gàng:<br>• **Cột 1:** `A` / `+ âm phụ âm` / icon sách / `a book`<br>• **Cột 2:** `AN` / `+ âm nguyên âm` / icon táo / `an apple`<br>• **Cột 3:** `THE` / `đã xác định` / icon mặt trời / `the sun`<br>• **Chân bảng (trên Y=860):** Mẹo chốt `A / AN = bất kỳ` và `THE = đã xác định` (gạch chân cam) | Điểm lại nhanh 1–2–3 cho `A`, `AN`, `THE`; chốt công thức ghi nhớ trong 1 câu ngắn gọn và kết bài tích cực. |

---

## 5. Quy tắc đồng bộ Hình – Tiếng & Kiểm định CV (AMSS v3.0)
- **Tách vùng nguyên tử (Isolated Ink Islands):** Mọi tiêu đề, chữ ví dụ, nghĩa tiếng Việt, hình minh họa, mũi tên và gạch chân cam phải cách nhau ít nhất `35–50 px` nền trắng `#FFFFFF`, tuyệt đối không dính nét.
- **Khung hộp 2 thì ở Scene 03:** Khung viền bo góc lớn vẽ rỗng trước (`container`), sau đó mới lần lượt vẽ từng cột `A` → `AN` → `THE` theo đúng nhịp đọc "Một là... Hai là... Ba là...".
- **Vẽ đúng lúc đọc:** Tiêu đề xuất hiện ở câu mở cảnh; từng ví dụ và hình minh họa chỉ bắt đầu vẽ đúng câu thoại nhắc tới nó; mẹo chốt cuối Scene 03 chỉ xuất hiện ở câu chốt `#13`.
- **Giữ khung cuối cảnh:** Giữ hình hoàn chỉnh tối thiểu `1.0s – 1.5s` ở cuối mỗi cảnh để người xem kịp đọc và ghi nhớ.
