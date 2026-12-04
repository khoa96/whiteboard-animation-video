
Analyzed subtitle_styler.py:L1-300
Analyzed prepare_scenes.py:L1-300
Analyzed merge_scenes.py:L1-108
Analyzed stream_render.py:L1-160
Analyzed subtitle_styler.py:L400-600
Analyzed run_production_pipeline.py:L1-260
Searched YouTube monetization policy 2025 2026 inauthentic content mass produced repetitious AI voice educational videos
Ran check hand scaling in stream_render.py

Dưới đây là **Bản Kế Hoạch Tổng Thể Cải Tiến & Nâng Cấp Hệ Thống Whiteboard Animation** được thẩm định từ 4 góc nhìn chuyên môn (*Đạo diễn Whiteboard Animation*, *Chuyên gia Sư phạm Tiếng Anh Beginner A1*, *Kỹ sư Hậu kỳ Video*, và *Chuyên gia Thuật toán & Chính sách YouTube 2025–2026*), bám sát đúng ranh giới bạn đề ra: **repo này chỉ tập trung chuyên sâu vào Hoạt họa, Hậu kỳ âm thanh–hình ảnh và Render video; toàn bộ tiền kỳ làm ở bên ngoài rồi đưa file đầu vào theo chuẩn quy định.**

---

# BẢN KẾ HOẠCH NÂNG CẤP HỆ THỐNG WHITEBOARD ANIMATION (V3.0)

## PHẦN 1. PHÂN TÍCH KÍCH THƯỚC CHỮ, MẬT ĐỘ THÔNG TIN, BÀN TAY & PHỤ ĐỀ

### 1.1. Chẩn đoán thực tế trên [image_prompt_master_v2.2.md](file:///c:/Users/PC/Documents/whiteboard-video-main/templates/image_prompt_master_v2.2.md) và mã nguồn hiện tại

Cảm nhận của bạn là **hoàn toàn chính xác**: 1 ảnh hiện tại đang chứa ít thông tin và các đối tượng/chữ bị quá to so với chuẩn video giải thích hiện đại (*TED-Ed, RSA Animate, English with Lucy*). Nguyên nhân đến từ **4 điểm nghẽn định lượng cụ thể**:

1. **Mất tới 42% chiều cao màn hình trước khi vẽ nội dung chính:**

   - Trong [image_prompt_master_v2.2.md](file:///c:/Users/PC/Documents/whiteboard-video-main/templates/image_prompt_master_v2.2.md), phần tiêu đề `T0` (`64–72 px`) + phụ đề `T5` (`27–32 px`) + khoảng cách đệm (`35–50 px`) chiếm ngay **`~230 px`** phía trên.
   - Đáy màn hình đang bị phong tỏa **`220 px`** (`Y = 860–1080`, và còn mâu thuẫn nội bộ trong chính file này: mục 4/6 ghi `200 px / Y: 880–1080`, còn mục 2 Law 4 ghi `220 px / Y: 860–1080`). Trong [prepare_scenes.py](file:///c:/Users/PC/Documents/whiteboard-video-main/scripts/prepare_scenes.py#L257), hệ thống đang cắt cứng ở `Y = 865`.
   - Tổng diện tích bị trừ = **`450 px / 1080 px`** (41.7% chiều cao). Nếu có thêm khung `container` đệm trong `45 px × 2 = 90 px`, phần ruột thực vẽ chỉ còn **`~540 px`** → buộc ảnh phải dàn trải ít chữ, ít ví dụ, nhìn giống *thẻ học flashcard cho trẻ em* hơn là bảng giảng bài sinh động.
2. **Thang cỡ chữ `T0–T9` và khoảng hở CV đang quá bảo thủ so với năng lực mới của AMSS v3.0:**

   - Bộ quy chuẩn v2.2 được viết khi thuật toán OpenCV cũ dễ dính nét nên ép đệm cực rộng (`35–50 px` giữa mọi dòng, `40 px` padding khung, `T0 = 68 px`, `T2 = 54 px`).
   - Sau đợt nâng cấp vừa rồi (AMSS v3.0 + Hollow Container Safe Mask + Bridged-CC Pixel Splitter trong [render_stream_whiteboard.py](file:///c:/Users/PC/Documents/whiteboard-video-main/scripts/render_stream_whiteboard.py)), động cơ đã tách được khoảng hở **`18–25 px`** cực kỳ an toàn → hoàn toàn có thể thu gọn cỡ chữ ~20% để tăng mật độ kiến thức lên **1.5–1.8 lần** mà vẫn sắc nét trên màn hình điện thoại 6 inch.
3. **Phụ đề và vùng trống đáy hiện tại bị thừa diện tích và nặng thị giác:**

   - Trong [subtitle_styler.py](file:///c:/Users/PC/Documents/whiteboard-video-main/scripts/subtitle_styler.py#L166-L200), preset `dark_slate_obsidian` đặt `anchor_y = 980`, `font_size = 60` (`max_lines = 1`), `pad_y = 16` → chiều cao thực của hộp phụ đề chỉ **`~92–100 px`** (`Y = 930..1030`).
   - Khoảng từ `Y = 860` tới `Y = 930` dư thừa **`70 px` trắng chết**, cộng thêm lề prompt (`Y ≤ 820`) là **`110 px` bị bỏ phí**.
   - Về mỹ thuật: thanh màu tối `#14171F` cỡ `60pt` nằm trên nền trắng tinh `#FFFFFF` tạo thành một "thanh gạch đen" hơi nặng và kéo ánh mắt khỏi nét bút đang vẽ; chưa có highlight màu cho từ khóa tiếng Anh trong câu phụ đề tiếng Việt; xuất hiện/biến mất bị giật cứng (chưa có fade nhẹ).
4. **Phát hiện lỗi kỹ thuật về kích thước bàn tay trong [stream_render.py](file:///c:/Users/PC/Documents/whiteboard-video-main/scripts/stream_render.py#L65):**

   - `target_hand_height = 493` đang **cố định theo pixel tuyệt đối**, không nhân theo tỷ lệ khung hình!
   - Ở `1080p`: bàn tay cao `493 px` (**45.6%** chiều cao màn hình — hơi to, che nhiều chi tiết bên dưới).
   - Ở bản nháp `960×540`: bàn tay vẫn cao `493 px` (**91.3%** chiều cao màn hình — chiếm gần trọn màn hình như ảnh bạn vừa gửi!).

---

### 1.2. Bảng đề xuất thay đổi cụ thể (Chuẩn v2.2 → v3.0)

#### A. Cập nhật [templates/image_prompt_master_v2.2.md](file:///c:/Users/PC/Documents/whiteboard-video-main/templates/image_prompt_master_v2.2.md) → `v3.0` (cho khâu tiền kỳ bên ngoài)

| Thông số                                           |                  Hiện tại (v2.2)                  |                                                  Đề xuất mới (v3.0)                                                  | Tác dụng thực tế                                                                                 |
| :--------------------------------------------------- | :-------------------------------------------------: | :----------------------------------------------------------------------------------------------------------------------: | :--------------------------------------------------------------------------------------------------- |
| **Subtitle Safe Zone (đáy)**                 | `200–220 px` (`Y: 860–1080`, bị mâu thuẫn) |                Thống nhất**`155 px`** (`Y: 925–1080`), nội dung kết thúc ở `Y ≤ 910`                | Thu hồi**`+65 px`** chiều cao (~8% diện tích bảng)                                      |
| **Lề trên (Top Margin)**                     |                   `Y = 50–70`                   |                                                 **`Y = 30–40`**                                                 | Thu hồi thêm**`+25 px`** ở đỉnh bảng                                                   |
| **`T0` Scene Title**                         |                 `64–72 px` (68)                 | **`46–54 px` (50)** — bỏ dòng phụ đề dài bên dưới hoặc đặt gọn cùng hàng `TITLE · Phụ đề` | Giảm chiều cao cụm Header từ`230 px` xuống **`115 px`** (lợi **`+115 px`**!) |
| **`T1` Block Heading**                       |                 `40–46 px` (44)                 |                                               **`32–38 px` (35)**                                               | Cân đối với lưới 2–3 vùng nội dung                                                          |
| **`T2` Primary Learning Item**               |                 `50–58 px` (54)                 |                                               **`38–44 px` (42)**                                               | Rõ ràng trên mobile, không choán chỗ                                                           |
| **`T3` Rule / Formula**                      |                 `46–54 px` (50)                 |                                               **`34–40 px` (36)**                                               | Viết được công thức đầy đủ trên 1 dòng                                                   |
| **`T4` Example Sentence**                    |                 `34–40 px` (36)                 |                                               **`28–33 px` (30)**                                               | Cho phép đặt**2 câu ví dụ** mỗi quy tắc thay vì 1                                     |
| **`T5` Supporting / Tiếng Việt**           |                 `27–32 px` (30)                 |                                               **`22–26 px` (24)**                                               | Tạo phân cấp thị giác rõ giữa Anh và Việt                                                   |
| **`T6` Micro-label / IPA**                   |                 `24–28 px` (26)                 |                                               **`19–23 px` (21)**                                               | Đủ chỗ gắn thêm phiên âm IPA`/ə bʊk/` cho A1                                              |
| **Độ dày nét bút (Stroke)**               | Không định lượng (AI hay vẽ dày`7–9 px`) |                    Chỉ định rõ:**medium-fine whiteboard marker (`3.5–4.5 px` ở 1920p)**                    | Nét thanh thoát, chuyên nghiệp, ít dính nét khi nén                                          |
| **Padding trong Container**                    |                    `≥ 40 px`                    |                                                 **`28–32 px`**                                                 | Tối ưu không gian bên trong bảng tổng kết/thẻ                                                |
| **Khoảng hở Chữ ↔ Hình / Dòng ↔ Dòng** |              `35–50 px` / `35 px`              |                                    **`25–35 px`** / **`22–26 px`**                                    | Đủ tách 100% cho AMSS v3.0 mà không bị loãng                                                  |
| **Khoảng hở Gạch chân cam**                |                    `15–25 px`                    |                                **`12–16 px`** (không chạm đuôi `g, y, p`)                                | Gạch chân gắn thị giác chặt hơn với từ khóa                                                |

> **Tổng diện tích vẽ thu hồi được:** `+65 px` (đáy) + `+115 px` (đỉnh/header) + giảm cỡ chữ ~20% ⇒ **không gian hữu dụng tăng ~35–45%**, đủ chứa 1 bố cục giảng dạy giàu thông tin (ví dụ + phản ví dụ + IPA + câu ngữ cảnh) mà vẫn thoáng mắt!

#### B. Cập nhật Phụ đề & Chuẩn hóa ảnh trong mã nguồn ([subtitle_styler.py](file:///c:/Users/PC/Documents/whiteboard-video-main/scripts/subtitle_styler.py), [prepare_scenes.py](file:///c:/Users/PC/Documents/whiteboard-video-main/scripts/prepare_scenes.py), [project.json](file:///c:/Users/PC/Documents/whiteboard-video-main/templates/project_template/project.json))

- **`prepare_scenes.py`:** Nâng `safe_limit_y` từ `865` → **`915`**, `top_pad` từ `36` → **`28`**, `side_pad` từ `64` → **`48`**.
- **`subtitle_styler.py` (Nâng cấp preset `dark_slate_obsidian` v2 + thêm preset `whiteboard_soft_pill`):**
  - Thu gọn chiều cao thanh phụ đề: `font_size: 48` (`min: 38`, `max: 50`), `anchor_y: 1012`, `background_padding_y: 11`, `background_padding_x: 34`, `background_radius: 16` → hộp phụ đề chỉ nằm gọn trong **`Y = 974–1050`** (cách vùng vẽ `Y ≤ 915` tận **`59 px`** rất thoáng).
  - Thêm hiệu ứng chuyển mượt **`\fad(90,70)`** để phụ đề không bị nháy gắt.
  - **Tự động tô màu từ khóa tiếng Anh (Bilingual Keyword Highlight):** Tự nhận diện cụm tiếng Anh/từ khóa trong câu tiếng Việt (hoặc theo danh sách `keywords` từ `brief.md`) và tô màu cam nhấn `#F5A623` / xanh sáng `#60A5FA` ngay trong phụ đề.
  - **Xuất thêm `full_course.srt` tổng hợp** (đồng bộ chuẩn thời gian toàn video sau khi ghép) để bạn có thể đăng bản sạch `full_course_voice.mp4` kèm **CC gốc của YouTube** cho video ngang (tốt cho SEO YouTube & người học bật/tắt tùy ý), còn bản hardsub `full_course_sub.mp4` dùng cho Shorts/Facebook/TikTok!
- **`render_stream_whiteboard.py` & `stream_render.py`:**
  - Sửa `target_hand_height` theo tỷ lệ độ phân giải: `int(round(self.out_h * 0.36))` (`~388 px` ở `1080p`, `~194 px` ở bản nháp `540p`).

---

## PHẦN 2. TỐI ƯU THỜI LƯỢNG & LƯỢNG KIẾN THỨC MỖI SCENE (CHUẨN SƯ PHẠM A1)

### 2.1. Đánh giá hiện trạng

- Ở dự án `mao_tu_a_an_the_a1` (60s): 3 scene × 20s — tốc độ cắt cảnh tốt cho video ngắn, nhưng mỗi quy tắc mới chỉ có **1 ví dụ đơn lẻ** (`a book`, `an apple`, `the sun`), chưa có **câu bẫy thường gặp của người Việt** và chưa có **nhịp kiểm tra chủ động (Active Recall)**.
- Ở dự án `tu_vung_gia_dinh_a1` (3 phút): có cảnh kéo dài tới **40–50 giây** trên 1 mặt bảng cố định — quá lâu trên YouTube, dễ làm biểu đồ giữ chân (Retention Curve) tụt mạnh từ giây thứ 25 của cảnh đó.

### 2.2. Khung chuẩn Thời lượng & Mật độ Kiến thức (Theo Lý thuyết Tải nhận thức — Cognitive Load Theory)

| Định dạng video                                                               | Tổng thời lượng | Số Scene khuyến nghị |                      Thời lượng tối ưu / Scene                      | Mật độ kiến thức / Scene                                                                                                        |
| :------------------------------------------------------------------------------- | :-----------------: | :---------------------: | :----------------------------------------------------------------------: | :----------------------------------------------------------------------------------------------------------------------------------- |
| **Micro-lesson / Shorts / Reels**                                          | `55 – 60 giây` |    `3 – 4 scenes`    |                       **`14 – 20 giây`**                       | 1 ý chính + 2 ví dụ ngắn đối chiếu (hoặc 1 câu hỏi phản xạ 3s)                                                          |
| **Bài giảng YouTube tiêu chuẩn (Khuyên dùng để bật kiếm tiền)** |  `3 – 5 phút`  |   `8 – 12 scenes`   | **`18 – 28 giây`** *(điểm ngọt: 22s; trần cứng ≤ 32s)* | **1 tiểu mục sư phạm duy nhất** (2–4 đơn vị kiến thức: quy tắc + 2–3 ví dụ/phản ví dụ hoặc 1 mini-dialogue) |

### 2.3. Kiến trúc sư phạm "6 Nhịp Giữ Chân" cho 1 bài giảng A1 (3–5 phút)

*(Áp dụng ở khâu tiền kỳ bên ngoài để cấp đầu vào cho hệ thống hoạt họa này)*:

1. **Scene 1 — Hook bằng Lỗi sai thực tế (15–18s):** Đánh thẳng vào lỗi người Việt hay mắc (*"Vì sao nói `I want a apple` hay `I go to the bed` lại sai?"*) thay vì câu chào chung chung *"Chào mừng các bạn đến với bài học hôm nay..."*.
2. **Scene 2–5 — Giảng tách nhỏ từng quy tắc (20–26s/cảnh):** Mỗi cảnh 1 bảng mới (visual reset hoàn toàn), gồm: `Công thức ngắn` + `2 ví dụ thực tế kèm IPA` + `1 nhịp nghe & đọc lại (Listen & Repeat ~1.5s)`.
3. **Scene 6 — Góc "Bẫy người Việt" (22–28s):** So sánh trực diện tư duy tiếng Việt vs. tiếng Anh (VD: *"Âm chứ không phải mặt chữ: `an hour` / `a university`"*). Đây là điểm tạo **giá trị sư phạm độc bản** mà video AI chung chung không có.
4. **Scene 7 — Hội thoại ngữ cảnh 3 câu (22–26s):** Đưa kiến thức vào tình huống thật (quán cà phê, sân bay, công sở) với 2 nhân vật nhỏ.
5. **Scene 8–9 — Kiểm tra phản xạ Active Recall (25–28s):** 2 câu điền từ/trắc nghiệm có nhịp nghỉ `[PAUSE 3 SECONDS]` + tiếng đếm nhịp + dấu tích `✓` bật sau khi hết giờ.
6. **Scene 10 — Scene Tổng Kết 1 Trang (Cheat Sheet) + Câu hỏi Comment (20–24s):** Bảng tóm tắt 1 màn hình + để lại **1 câu hỏi bonus chưa giải đáp** kêu gọi người xem bình luận (kích hoạt tín hiệu tương tác cho thuật toán YouTube).

---

## PHẦN 3. PHÂN TÍCH RỦI RO THUẬT TOÁN & CHÍNH SÁCH YOUTUBE (2025–2026) VÀ HƯỚNG KHẮC PHỤC

### 3.1. Bối cảnh chính sách YouTube hiện hành

Từ nửa cuối 2025 sang 2026, YouTube đã đổi tên và siết chặt chính sách *"Repetitious Content"* thành **"Inauthentic Content" (Nội dung không chân thực / sản xuất hàng loạt)** kết hợp quy định bắt buộc gắn nhãn **"Altered or Synthetic Content"**.

- **Sự thật quan trọng:** YouTube **KHÔNG cấm giọng nói AI** (tool-agnostic). Tuy nhiên, YouTube sẽ **tắt kiếm tiền / từ chối YPP / bóp đề xuất** nếu tổ hợp *[Giọng AI + Ảnh tĩnh/Template lặp lại + Âm thanh khô + Kịch bản chung chung]* tạo ra cảm giác **"content farm / AI slop"**.

### 3.2. Ma trận Đánh giá Rủi ro của hệ thống hiện tại

| Nhóm lỗi YouTube                                                                                      |        Mức rủi ro hiện tại        | Vì sao video Whiteboard hiện tại dễ dính?                                                                                                                                                                                                                                          |
| :------------------------------------------------------------------------------------------------------ | :-----------------------------------: | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **1. Sản xuất hàng loạt / Lặp lại** *(Mass-produced / Templated)*                         |      **RẤT CAO (8.5/10)**      | Mọi video đều 1 nền trắng tĩnh tuyệt đối, 1 góc máy chết (static locked frame), 1 bàn tay duy nhất, cắt cảnh cứng (`hard cut`), bố cục cột lặp đi lặp lại không có nhịp biến tấu hình ảnh.                                                             |
| **2. Nội dung chung chung** *(Generic / Low original value)*                                   |        **CAO (7.5/10)**        | Nếu kịch bản chỉ đọc lại định nghĩa ngữ pháp sách giáo khoa (`a book`, `an apple`, `the sun`) bằng giọng AI, hệ thống đánh giá chất lượng (và nhân viên duyệt YPP) coi đây là kiến thức sao chép phổ thông thiếu góc nhìn gốc.            |
| **3. Gây khó chịu / Thiếu thỏa mãn** *(Unsatisfying / Off-putting)*                       | **TRUNG BÌNH – CAO (6.5/10)** | Bàn tay quá to &**biến mất/dịch chuyển tức thời (teleport)** giữa các vùng; không gian âm thanh **trống rỗng khô khốc** (không tiếng bút viết, không nhạc nền dịu, không SFX phản hồi); lỗi lộ nét sớm (vừa khắc phục xong ở Scene 03). |
| **4. Nội dung không trung thực / Vi phạm nhãn AI** *(Inauthentic / Undisclosed Synthetic)* |        **CAO (7.5/10)**        | Dùng giọng AI giống người thật nhưng không khai báo nhãn*Altered/Synthetic Content* hoặc không chứng minh được dấu ấn biên tập/giảng dạy của con người trong video.                                                                                          |

### 3.3. Chiến lược "Kháng Thuật Toán" Toàn Diện (Chia rõ 2 tầng)

#### Tầng 1 — Những gì **Hệ thống Hoạt họa & Render này** sẽ tự động làm để xóa bỏ cảm giác "AI hàng loạt"

1. **Chuyển động tay tự nhiên (Hand Physics & Glide):**
   - Bỏ kiểu tay đột ngột xuất hiện/biến mất giữa các vùng; thêm quỹ đạo **lướt tay mượt (cubic ease-in-out `120–180ms`)** từ vùng vừa vẽ sang vùng tiếp theo, và rút tay xuống khỏi khung khi nghỉ lâu (`> 0.8s`).
   - Hỗ trợ chọn nhiều bộ tay/bút trong `assets/hands/` để đa dạng sắc thái kênh.
2. **Camera 2D ảo (Virtual Whiteboard Camera — Phá vỡ sự tĩnh lặng của Slideshow):**
   - Trong lúc vẽ từng cụm quan trọng (ví dụ cột `A`, rồi pan sang cột `AN`, rồi pan sang cột `THE`), camera có thể **zoom nhẹ `1.04x – 1.12x` và trượt mượt (ease-in-out) theo vùng đang vẽ**, cuối cảnh mới **pull-back về `1.0x`** để người học nhìn toàn bảng!
   - Đây là điểm khác biệt số 1 giữa *video whiteboard thủ công cao cấp* và *AI slideshow tĩnh*.
3. **Chuyển cảnh kiểu Bảng trắng vô cực (Infinite Canvas Transitions trong [merge_scenes.py](file:///c:/Users/PC/Documents/whiteboard-video-main/scripts/merge_scenes.py)):**
   - Thay cắt cứng (`hard cut`) bằng chuyển cảnh **trượt bảng (`slide-left` / `slide-up` 0.35s)** hoặc **lau bảng / crossfade mềm 0.25s** kèm âm thanh trượt giấy/bảng.
4. **Thiết kế Âm thanh Đa tầng (Sound Design & Mastering Engine — Tạo cảm giác vật lý có thật):**
   - **Marker Foley tự động:** Trộn tiếng bút dạ viết bảng trắng cực êm (`-28 dB`, lọc tần số cao để không chói tai) đồng bộ chính xác với những frame `ink_frames` đang hạ bút, tự ngắt khi tay nhấc lên!
   - **Micro-SFX theo vai trò `role`:**
     - `checkmark` / `answer_reveal` → tiếng *ding/chime* nhẹ tích cực.
     - `underline` / `accent` → tiếng *swoosh* bút nhấn nhẹ.
     - `[PAUSE Xs]` câu hỏi → tiếng *tick-tock* đồng hồ đếm ngược 3 giây.
     - Chuyển cảnh → tiếng *whoosh / paper slide* êm.
   - **Nhạc nền thông minh (Auto-Ducking BGM):** Cho phép đặt nhạc nền lo-fi/acoustic nhẹ không bản quyền, tự động nén xuống `-26 dB` khi có giọng nói và nâng nhẹ lên `-18 dB` trong khoảng nghỉ, sau đó chuẩn hóa tổng thể về **`-14 LUFS / -1.0 dBTP`** đúng chuẩn âm lượng YouTube.
5. **Hỗ trợ Giọng nói Lai & Giọng Người Thật (Human / Hybrid Audio Ready):**
   - Mở rộng pipeline nhận trực tiếp file `audio/scene_XX.wav` (hoặc `audio/full_narration.wav`) do **chính bạn thu âm thật** (hoặc **bạn thu thật 15s mở đầu + 15s kết bài**, phần giữa dùng TTS hoặc ngược lại) → vẫn tự động chạy `MultimodalAligner` để trích `timing_cues.json` + `input.srt` và hoạt họa khớp từng mili-giây!
   - *Mẹo cực mạnh cho YPP:* Chỉ cần **giọng người thật** ở Intro/Outro hoặc xen kẽ ví dụ bản xứ + thiết kế âm thanh vật lý + chuyển động camera mượt, tỷ lệ duyệt bật kiếm tiền YouTube tăng vọt gần như tuyệt đối.

#### Tầng 2 — Quy chuẩn cho **Khâu Tiền kỳ bên ngoài** & Khi đăng YouTube

1. **Đa dạng hóa Visual Archetypes (Chống lặp Template):** Không lặp 1 kiểu bố cục 3 cột ở mọi video; luân phiên tối thiểu **5 mẫu bố cục**: *(1) Bảng đối chiếu Đúng/Sai `❌ vs ✅`, (2) Dòng thời gian / Quy trình mũi tên `A → B → C`, (3) Truyện tranh hội thoại 2 nhân vật, (4) Sơ đồ tư duy nhánh tỏa tròn, (5) Bảng Cheat Sheet tổng kết*.
2. **Dấu ấn Sư phạm Độc bản (Chống "Generic"):** Mọi video phải có góc nhìn riêng cho người Việt (mẹo nhớ cá nhân, lỗi dịch từng chữ từ tiếng Việt sang tiếng Anh, ví dụ đời sống thực tế tại Việt Nam như *a banh mi, an iced coffee, the traffic*).
3. **Khai báo minh bạch & Quản lý nhịp đăng:**
   - Khi dùng giọng AI nghe giống người thật: **tích chọn ô "Altered or synthetic content"** trong YouTube Studio (YouTube xác nhận tích nhãn này **không bị bóp reach** nếu nội dung giàu giá trị gốc, nhưng giấu nhãn sẽ bị phạt nặng).
   - Không xả 3–5 video/ngày kiểu công nghiệp; giữ nhịp chất lượng cao (**2–3 video/tuần**, thời lượng ưu tiên **3–6 phút** để tối ưu Watch Time & RPM).

---

## PHẦN 4. KIẾN TRÚC ĐẦU VÀO ĐỘC LẬP & LỘ TRÌNH NÂNG CẤP TRONG REPO NÀY

Để dự án vận hành đúng vai trò **Cỗ máy Hoạt họa & Render chuyên nghiệp (Post-Handoff Engine)** tách biệt hoàn toàn với khâu tiền kỳ bên ngoài:

### 4.1. Chuẩn hóa "Hợp đồng Đầu vào" (`projects/<ten_du_an>/`)

Khâu tiền kỳ bên ngoài chỉ cần bàn giao đúng gói thư mục gồm:

- `project.json` *(cấu hình FPS, style phụ đề, camera on/off, transition, BGM/SFX on/off)*
- `brief.md` + `storyboard.md` *(ngữ cảnh đối chiếu thứ tự vẽ)*
- `images/scene_01.png, scene_02.png...` *(tạo theo chuẩn v3.0 mới)*
- **Một trong 2 nguồn âm thanh:**
  - `script_draft.srt` (nếu dùng TTS tự động), **HOẶC**
  - `audio/scene_01.wav...` + `script_draft.srt` (nếu dùng **giọng người thật / giọng lai** đã thu sẵn ở ngoài).

### 4.2. Lộ trình Triển khai Đề xuất (3 Giai đoạn — Thực thi gọn, kiểm chứng từng bước)

| Giai đoạn                                                                            |          Mức ưu tiên          | Hạng mục triển khai & File tác động                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   | Kết quả đo được                                                                                                             |
| :------------------------------------------------------------------------------------- | :-------------------------------: | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | :-------------------------------------------------------------------------------------------------------------------------------- |
| **Giai đoạn 1 (P0): Sửa tỷ lệ hình ảnh, bàn tay & phụ đề**            |        **Làm ngay**        | •[stream_render.py](file:///c:/Users/PC/Documents/whiteboard-video-main/scripts/stream_render.py) & [render_stream_whiteboard.py](file:///c:/Users/PC/Documents/whiteboard-video-main/scripts/render_stream_whiteboard.py): Sửa kích thước bàn tay tự co giãn `36%` chiều cao khung + thêm **lướt tay mượt (hand glide)** giữa các vùng.• [prepare_scenes.py](file:///c:/Users/PC/Documents/whiteboard-video-main/scripts/prepare_scenes.py): Nâng `safe_limit_y = 915`, `top_pad = 28`.• [subtitle_styler.py](file:///c:/Users/PC/Documents/whiteboard-video-main/scripts/subtitle_styler.py) & [project.json](file:///c:/Users/PC/Documents/whiteboard-video-main/templates/project_template/project.json): Tinh gọn phụ đề (`48pt`, `anchor_y = 1012`, `\fad(90,70)`, tự highlight từ khóa tiếng Anh) + xuất kèm `full_course.srt`.• Tạo `templates/image_prompt_master_v3.0.md` chuẩn mật độ mới cho khâu tiền kỳ bên ngoài. | Hết hẳn bàn tay khổng lồ & teleport; tăng ~40% không gian vẽ; phụ đề gọn, sang, hỗ trợ cả hardsub lẫn CC YouTube. |
| **Giai đoạn 2 (P1): Âm thanh vật lý, Chuyển cảnh & Giọng người thật** | **Quan trọng cho YouTube** | • Thêm`scripts/audio_postprocess.py`: Tự động sinh/trộn **tiếng bút viết đồng bộ `ink_frames`**, **SFX theo `role`** (`checkmark`, `underline`, `[PAUSE]` tick-tock, transition whoosh), **auto-ducking BGM** và chuẩn hóa **`-14 LUFS`**.• Nâng cấp [merge_scenes.py](file:///c:/Users/PC/Documents/whiteboard-video-main/scripts/merge_scenes.py): Thêm chuyển cảnh **`slide-left` / `crossfade`** mượt (chọn trong `project.json`).• Nâng cấp [batch_generate_voiceover.py](file:///c:/Users/PC/Documents/whiteboard-video-main/scripts/batch_generate_voiceover.py): Hỗ trợ chế độ **nhận sẵn audio thu âm thật (`audio/scene_XX.wav`)** và tự chạy align lấy `timing_cues.json`.                                                                                                                                                                                                     | Xóa cảm giác "AI video khô khốc"; tăng mạnh thời gian xem trung bình (AVD) và độ an toàn khi duyệt YPP.             |
| **Giai đoạn 3 (P2): Virtual 2D Camera & Nhận diện kênh**                    |     **Nâng tầm Pro**     | • Nâng cấp[render_stream_whiteboard.py](file:///c:/Users/PC/Documents/whiteboard-video-main/scripts/render_stream_whiteboard.py): Thêm tùy chọn **Virtual 2D Camera** (zoom nhẹ `1.05x–1.12x` và pan mượt theo cụm đang vẽ, kéo rộng về `1.0x` cuối cảnh).• Thêm thanh tiến trình mỏng (`3px`) & nhãn số phần ở góc trên (tắt/bật qua `project.json`).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         | Biến video từ "bảng tĩnh" thành trải nghiệm whiteboard sống động ngang tầm studio chuyên nghiệp.                     |

---

### Các điểm cần bạn chốt trước khi tôi bắt tay nâng cấp code

1. **Phạm vi triển khai:** Bạn muốn tôi làm cuốn chiếu **Giai đoạn 1 (P0)** trước để chạy thử kiểm chứng trên chính dự án `mao_tu_a_an_the_a1`, hay triển khai luôn **Giai đoạn 1 + Giai đoạn 2 (P0 + P1)**?
2. **Âm thanh (Audio Strategy):** Ở các video tới, bạn có dự định dùng **BGM + SFX (tiếng bút, tiếng ding, tiếng chuyển cảnh)** không? Nếu có, tôi sẽ thiết kế bộ SFX tổng hợp sạch không dính bản quyền (procedural WAV) tích hợp sẵn vào `assets/audio/` và cấu hình bật/tắt ngay trong `project.json`.
3. **Phong cách phụ đề mặc định:** Bạn thích giữ hộp kính mờ tối gọn hơn (`dark_slate_obsidian` v2 — `48pt`, `Y: 974–1050`) hay muốn thử kiểu chữ mực sạch trên nền sáng (`whiteboard_clean_pill` nền xám nhạt `#F1F5F9`, chữ đậm `#0F172A`, hòa hợp 100% với bảng trắng)?
