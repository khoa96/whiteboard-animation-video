# HƯỚNG DẪN CHUẨN BỊ ẢNH NGUỒN CHO DỰ ÁN
## (Source Images Guidelines — `images/`)

Thư mục này chứa các hình ảnh minh hoạ tĩnh gốc cho từng phân cảnh của dự án trước khi đưa vào pipeline phân vùng và hoạt hoạ.

### 1. Quy chuẩn kỹ thuật bắt buộc
- **Tỉ lệ khung hình (Aspect Ratio):** `16:9` ngang.
- **Độ phân giải:** Tối thiểu `>= 1376x768` (khuyến nghị `1920x1080` Full HD hoặc `2560x1440` 2K). Pipeline chuẩn hóa (`prepare_scenes.py`) sẽ tự động đưa về chuẩn `1920x1080`.
- **Màu nền:** Nền trắng thuần khiết (`#FFFFFF`). Tuyệt đối không dùng nền giấy kem, vân giấy, hoa văn hay bóng đổ 3D.
- **Không vẽ bàn tay / cây bút:** Ảnh tĩnh chỉ chứa nội dung nét vẽ trên bảng. Hiệu ứng bàn tay cầm bút vẽ sẽ do engine hoạt hoạ tự động ghép vào khi render.
- **Vùng an toàn phụ đề đáy (Subtitle Safe Zone):** Để trống hoàn toàn dải đáy ảnh (`Y: 860–1080` trên hệ quy chiếu `1920x1080`, tương đương ~20% cạnh dưới) làm nền trắng tinh `#FFFFFF` để phụ đề động trong `project.json` không che khuất nội dung.
- **Khoảng cách tách bạch nét vẽ (Whitespace Clearance):**
  - Các dòng chữ, icon minh họa, mũi tên và đường khung viền cần cách nhau tối thiểu `25px – 40px`.
  - Không để nét chữ chạm dính vào khung hộp hoặc mũi tên đâm xuyên qua chữ.

### 2. Quy tắc đặt tên tệp ảnh
Đặt tên theo đúng số thứ tự phân cảnh khớp với `[SCENE 01]`, `[SCENE 02]`... trong `script_draft.srt`:
- `scene_01.png` *(hoặc `.jpg`, `.jpeg`, `.webp`)*
- `scene_02.png`
- `scene_03.png`
- ...
