# 🎙️ HƯỚNG DẪN ĐỘNG CƠ VOICE-OVER (`tts-voiceover-engine`)
> **Động cơ tạo giọng nói Google AI Studio TTS thống nhất duy nhất cho toàn bộ dự án Whiteboard Animation**

---

## 1. Kiến Trúc Tổng Quan

Toàn bộ dự án sử dụng duy nhất động cơ TypeScript đặt tại `tts-voiceover-engine/`:

```text
whiteboard-animation-video/
├── .env                                 # Khai báo GEMINI_API_KEY & CUSTOM_VOICE_ID toàn cục
├── projects/<ten_du_an>/project.json    # Cấu hình giọng đọc cấp dự án (settings.voice)
└── tts-voiceover-engine/                # Động cơ Voice-Over trung tâm
    ├── config/voice-persona.json        # Thiết kế chân dung Custom Voice ID độc quyền của kênh
    ├── src/
    │   ├── voice-manager.ts             # Google AI Studio Voice Design API
    │   ├── tts-client.ts                # Gemini TTS Client (tự động backoff & retry 429/503)
    │   ├── script-preprocessor.ts       # Tách câu, xử lý thẻ phát âm & nhịp dừng [PAUSE Xs]
    │   ├── multimodal-aligner.ts        # Đồng bộ mốc thời gian từng câu bằng Gemini Multimodal
    │   ├── audio-utils.ts               # Xử lý PCM L16 24kHz Mono -> WAV chuẩn
    │   └── index.ts                     # CLI xuất narration.wav, input.srt & timing_cues.json
    └── inputs/sample-script.txt         # Kịch bản mẫu kiểm tra nhanh
```

---

## 2. Hai Chế Độ Sinh Audio Master Clock Trong Pipeline

Khi chạy bước tạo giọng nói cho một dự án (`scripts/batch_generate_voiceover.py`), hệ thống tự động chọn chế độ tối ưu cho từng phân cảnh:

### Chế độ 1: Single-Request + Multimodal Alignment (`--single-request` — Mặc định)
- Gom toàn bộ lời thoại của 1 cảnh gửi lên Gemini TTS (`gemini-3.8-flash-tts`) trong **1 lượt gọi duy nhất** để mạch cảm xúc và ngữ điệu giữa các câu liền lạc tự nhiên nhất, đồng thời tiết kiệm tối đa hạn mức RPM/RPD.
- Sau đó dùng `MultimodalAligner` nghe lại file âm thanh vừa tạo để trích xuất chính xác mốc `startMs` và `endMs` của từng câu thoại ra `timing_cues.json` và `input.srt`.

### Chế độ 2: Sentence-by-Sentence Master Clock (`--sentence`)
- Tự động kích hoạt khi trong `scenes/scene_XX/script.txt` có thẻ dừng tương tác `[PAUSE X SECONDS]` (ví dụ dừng 3–4 giây chờ người học trả lời câu hỏi), hoặc khi truyền cờ `--sentence`.
- Tổng hợp âm thanh từng câu và chèn đệm khoảng lặng kỹ thuật chính xác tuyệt đối tới từng mili-giây, đảm bảo đáp án trên bảng trắng không bao giờ bị lộ sớm trước khi hết giờ suy nghĩ.

---

## 3. Cấu Hình Giọng Đọc Cho Dự Án

Thứ tự ưu tiên nhận diện giọng đọc:
1. Cờ dòng lệnh `--voice <voice_id_hoac_ten>` khi chạy script.
2. Cấu hình `settings.voice.custom_voice_id` trong `projects/<ten_du_an>/project.json`.
3. Mã giọng thương hiệu tại `tts-voiceover-engine/config/voice-persona.json` và biến `CUSTOM_VOICE_ID` / `PREBUILT_FALLBACK_VOICE` trong `.env`.

### Khởi tạo mới Custom Voice ID từ bản mô tả `voice-persona.json` *(Chỉ chạy khi muốn tạo mã giọng mới)*:
```bash
cd tts-voiceover-engine
npm run init-voice
```

---

## 4. Các Câu Lệnh Thường Dùng

### 1. Sinh giọng nói hàng loạt cho toàn bộ phân cảnh của một dự án *(Khuyên dùng)*
Sau khi đã chuẩn hóa kịch bản bằng `prepare_scenes.py`:
```bash
.venv/bin/python scripts/batch_generate_voiceover.py projects/<ten_du_an>

# Chỉ chạy lại cho 1 cảnh cụ thể (ghi đè file cũ):
.venv/bin/python scripts/batch_generate_voiceover.py projects/<ten_du_an> --scenes scene_02 --force
```

### 2. Gọi trực tiếp CLI của `tts-voiceover-engine` cho 1 file văn bản lẻ
```bash
npm --prefix tts-voiceover-engine run generate -- \
  --input projects/<ten_du_an>/scenes/scene_01/script.txt \
  --output projects/<ten_du_an>/scenes/scene_01/narration.wav \
  --srt projects/<ten_du_an>/scenes/scene_01/input.srt \
  --cues projects/<ten_du_an>/scenes/scene_01/timing_cues.json \
  --single-request
```

---

## 5. Quy Tắc Soạn Thoại Trong `script_draft.srt` Để Giọng Đọc Mượt Nhất

1. **Câu ngắn gọn, dễ thở:** Mỗi câu phụ đề dài khoảng `3.0s – 5.0s` (dưới 15–18 từ tiếng Việt) để vừa khớp nhịp vẽ trên bảng, vừa vừa vặn 1 dòng phụ đề `dark_slate_obsidian`.
2. **Không viết phiên âm tiếng Anh bồi:** Viết đúng chính tả tiếng Anh chuẩn (`an apple`, `a university`, `There are three chairs`) để model tự chuyển sang phát âm General American chuẩn xác.
3. **Thẻ hỗ trợ phát âm & nhịp nghỉ:**
   - `[PAUSE 3 SECONDS]`: Chèn khoảng lặng 3 giây không lời đọc (hoặc đặt khoảng hở thời gian $\ge 2.0\text{s}$ giữa 2 câu trong `script_draft.srt`, `prepare_scenes.py` sẽ tự động chuyển thành thẻ `[PAUSE]`).
   - `[DRILL: book... cat... desk]` hoặc `[A1: I want to take a break]`: Nhấn rõ âm cuối phục vụ luyện nghe trình độ A1.
   - `[NATURAL: ...]`: Đọc trôi chảy tự nhiên theo ngữ điệu hội thoại bản xứ.
