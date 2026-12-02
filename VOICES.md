# Thư Viện 30 Giọng Đọc Google AI Studio (Gemini TTS)

Tài liệu tổng hợp danh mục 30 giọng nói Prebuilt chuẩn phòng thu của Google AI Studio (mô hình **`gemini-3.8-flash-tts`**) kèm đặc tính âm sắc và gợi ý lựa chọn cho từng thể loại dự án Whiteboard Animation.

---

## 🛠️ Cách Chọn Hoặc Đổi Giọng Đọc Cho Dự Án

### Cách 1: Chọn ngay khi khởi tạo dự án mới
```bash
# Mặc định dùng Custom Voice ID của kênh (voice_xnxd3uit2744):
.venv/bin/python scripts/init_project.py <ten_du_an> --title "Tiêu đề bài giảng"

# Hoặc chỉ định một giọng Prebuilt bất kỳ trong bảng 30 giọng bên dưới:
.venv/bin/python scripts/init_project.py <ten_du_an> --title "Tiêu đề bài giảng" --voice Charon
```

### Cách 2: Chỉnh trong `projects/<ten_du_an>/project.json`
```json
"voice": {
  "engine": "tts-voiceover-engine",
  "custom_voice_id": "voice_xnxd3uit2744",
  "model": "gemini-3.8-flash-tts"
}
```
*(Điền mã `voice_...` hoặc tên giọng Prebuilt như `Achird`, `Charon`, `Erinome`, `Sulafat` vào trường `custom_voice_id`).*

### Cách 3: Đặt mặc định toàn cục trong `.env`
```env
CUSTOM_VOICE_ID=voice_xnxd3uit2744
PREBUILT_FALLBACK_VOICE=Achird
```

---

## 🏆 Gợi Ý Nhanh Theo Thể Loại Video Whiteboard

| Thể loại Video | Giọng Nam khuyên dùng | Giọng Nữ khuyên dùng | Điểm nổi bật |
| :--- | :--- | :--- | :--- |
| **Giáo dục & Tiếng Anh Song ngữ A1–A2** | `Achird`, `Iapetus` | `Erinome`, `Leda` | Nhả rõ chữ, phát âm chuẩn US English, dễ nghe cho người mới |
| **Kinh tế, Chiến lược, Quản trị** | `Charon`, `Rasalgethi` | `Kore`, `Zephyr` | Trầm ấm, điềm đạm, phong thái chuyên gia uy tín |
| **Khoa học, Lập trình, IT & Kỹ thuật** | `Iapetus`, `Sadaltager` | `Erinome`, `Schedar` | Khúc chiết, mạch lạc, chuẩn xác thuật ngữ |
| **Kể chuyện, Động lực & Kỹ năng sống** | `Algieba`, `Puck` | `Sulafat`, `Despina` | Ấm áp, truyền cảm hứng, giàu chất tự sự |

---

## 🎙️ Top 7 Giọng Nam Ấm Áp Phù Hợp Giảng Dạy Nhất

| STT | Tên giọng | Đặc tính âm sắc | Cảm giác khi nghe |
| :-: | :--- | :--- | :--- |
| 1 | **Achird** | Thân mật (Friendly), trẻ trung ~25 tuổi | Tươi tắn, nhiệt huyết như gia sư đồng hành 1-1 |
| 2 | **Algieba** | Mượt mà (Smooth), lịch lãm, truyền cảm | Giọng thầy giáo / người dẫn chuyện êm ái, bắt tai |
| 3 | **Charon** | Trầm ấm sâu (Deep resonance), đĩnh đạc | Dày dặn, thuyết phục, phong thái chuyên gia |
| 4 | **Sadaltager** | Trí tuệ (Knowledgeable), điềm tĩnh | Khoan thai, sâu sắc, tạo độ tin cậy học thuật cao |
| 5 | **Umbriel** | Thư thả (Easy-going), tự nhiên | Gần gũi đời thường, nhẹ nhàng, không gò bó |
| 6 | **Enceladus** | Trầm khẽ (Breathy), êm dịu | Thủ thỉ nhẹ nhàng, lắng đọng, thư giãn |
| 7 | **Zubenelgenubi** | Bình dân (Casual), mộc mạc | Chân chất, giải thích khái niệm khó một cách bình dị |

---

## 📋 Bảng Danh Sách Đầy Đủ 30 Giọng Đọc Prebuilt

| STT | Tên giọng | Giới tính | Đặc điểm chất âm | Thể loại video phù hợp nhất |
| :-: | :--- | :-: | :--- | :--- |
| **1** | **Zephyr** | Nữ | Tươi sáng (Bright), trong trẻo, tự nhiên | Giáo dục kỹ năng mềm, kiến thức thường thức |
| **2** | **Puck** | Nam | Lạc quan (Upbeat), sôi nổi, dí dỏm | Giới thiệu sản phẩm, câu chuyện sáng tạo, startup |
| **3** | **Charon** | Nam | Trầm ấm, điềm đạm, uy quyền (Informative/Deep) | Kinh tế vĩ mô, chiến lược doanh nghiệp, OKR/KPI |
| **4** | **Kore** | Nữ | Quyết đoán, đĩnh đạc, tự tin (Firm) | Đào tạo quản trị, phương pháp học tập, tài chính |
| **5** | **Fenrir** | Nam | Sôi nổi, giàu năng lượng (Excitable) | Truyền động lực mạnh mẽ, xu hướng công nghệ |
| **6** | **Leda** | Nữ | Trẻ trung, linh hoạt, thân thiện (Youthful) | Học ngoại ngữ A1, mẹo học tập, tâm lý đời sống |
| **7** | **Orus** | Nam | Mạnh mẽ, kiên định, rắn rỏi (Firm) | Quy trình kỹ thuật, kỷ luật bản thân, lịch sử |
| **8** | **Aoede** | Nữ | Nhẹ nhàng, thanh thoát (Breezy) | Phong cách sống, sức khỏe tinh thần |
| **9** | **Callirrhoe** | Nữ | Thư thái, tự nhiên, dễ chịu (Easy-going) | Văn hóa, du lịch, chia sẻ trải nghiệm |
| **10** | **Autonoe** | Nữ | Tươi mới, lanh lợi, dứt khoát (Bright) | Bài giảng sinh động, phân tích tình huống ngắn |
| **11** | **Enceladus** | Nam | Trầm khẽ, gần gũi (Breathy) | Tóm tắt sách tâm lý học, kể chuyện lắng đọng |
| **12** | **Iapetus** | Nam | Mạch lạc, chuẩn mực, khúc chiết (Clear) | Lập trình, IT, toán học, phân tích dữ liệu |
| **13** | **Umbriel** | Nam | Thư thả, tự nhiên (Easy-going) | Podcast vẽ tay, giải thích đời thường |
| **14** | **Algieba** | Nam | Mượt mà, lịch lãm, truyền cảm (Smooth) | Bài giảng chuyên nghiệp, giới thiệu giải pháp |
| **15** | **Despina** | Nữ | Êm dịu, thanh lịch, uyển chuyển (Smooth) | Nghệ thuật, lịch sử hội họa, văn học |
| **16** | **Erinome** | Nữ | Sắc sảo, phát âm rõ từng chữ (Clear) | Giáo trình học thuật song ngữ Việt – Anh |
| **17** | **Algenib** | Nam | Hơi khàn, dày dặn, trải đời (Gravelly) | Tiểu sử nhân vật, bài học kinh doanh thực chiến |
| **18** | **Rasalgethi** | Nam | Phong thái chuyên gia, đáng tin cậy (Informative) | Báo cáo thị trường, đào tạo chuyên sâu |
| **19** | **Laomedeia** | Nữ | Vui tươi, phấn khởi, lôi cuốn (Upbeat) | Gamification, hoạt động tương tác, sáng tạo |
| **20** | **Achernar** | Nữ | Dịu dàng, đằm thắm, êm ái (Soft) | Chia sẻ cảm xúc, chăm sóc bản thân |
| **21** | **Alnilam** | Nam | Đĩnh đạc, dứt khoát (Firm) | Định hướng chiến lược, quy tắc lãnh đạo |
| **22** | **Schedar** | Nam | Cân bằng, đều nhịp, trung tính (Even) | Tài liệu khoa học, quy trình vận hành chuẩn (SOP) |
| **23** | **Gacrux** | Nữ | Chững chạc, từng trải (Mature) | Giáo dục gia đình, kinh nghiệm quản lý |
| **24** | **Pulcherrima** | Nam | Trực diện, thẳng thắn, dứt khoát (Forward) | Phản biện tư duy, gỡ bỏ lầm tưởng học tập |
| **25** | **Achird** | Nam | Thân mật, người bạn đồng hành (Friendly) | Whiteboard phong cách gia sư / người hướng dẫn |
| **26** | **Zubenelgenubi** | Nam | Bình dân, gần gũi (Casual) | Giải thích khái niệm phức tạp bằng ngôn ngữ giản dị |
| **27** | **Vindemiatrix** | Nữ | Nhẹ nhàng, kiên nhẫn (Gentle) | Tiếng Anh vỡ lòng A0–A1, giáo dục thiếu nhi |
| **28** | **Sadachbia** | Nam | Nhanh nhẹn, hóm hỉnh, bắt tai (Lively) | Tin tức công nghệ, tổng hợp nhanh |
| **29** | **Sadaltager** | Nam | Trí tuệ, học giả, am tường (Knowledgeable) | Nghiên cứu khoa học, lịch sử, phân tích case-study |
| **30** | **Sulafat** | Nữ | Ấm áp, giàu cảm xúc (Warm) | Truyền động lực, thông điệp tổng kết |
