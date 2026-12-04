# IMAGE GENERATION PROMPTS — CÁCH DÙNG MẠO TỪ A, AN VÀ THE (A1, 60 GIÂY)

## Hướng dẫn chung trước khi tạo ảnh

- Tạo **1 ảnh hoàn chỉnh cho mỗi cảnh** (chứa sẵn toàn bộ chữ, hình minh họa, khung viền, mũi tên và gạch chân theo đúng bảng kiểm văn bản).
- Lưu 3 ảnh đã tạo (tỷ lệ `16:9`, khuyến nghị `1920 × 1080` hoặc ≥ `1376 × 768`) vào đúng đường dẫn:
  - `projects/mao_tu_a_an_the_a1/images/scene_01.png`
  - `projects/mao_tu_a_an_the_a1/images/scene_02.png`
  - `projects/mao_tu_a_an_the_a1/images/scene_03.png`
- **Tiêu chuẩn bắt buộc (Gates A–H — Master Prompt v2.2):**
  - Nền trắng thuần `#FFFFFF`, tuyệt đối không có vân giấy, bóng đổ, gradient hay viền khung ngoài.
  - Chỉ dùng đúng 5 màu: `#FFFFFF`, `#202124`, `#3478D4`, `#22A895`, `#F5A623`.
  - **Không vẽ bàn tay, cánh tay hay cây bút** trong ảnh.
  - **Vùng an toàn phụ đề đáy (`Y = 860–1080`, ~20–22% đáy ảnh):** để trắng hoàn toàn `#FFFFFF`.
  - Kiểm tra kỹ chính tả tiếng Anh & dấu tiếng Việt trước khi lưu; nếu ảnh bị sai chữ, dính nét hoặc xâm phạm vùng đáy, hãy tạo lại.

---

# SCENE 01 — `A` vs. `AN` (`images/scene_01.png`)

## 1. Scene Overview
- **Scene ID:** `SCENE 01` (`00:00 – 00:20`)
- **Learning objective:** Phân biệt `a` (đi với âm phụ âm — `a book`) và `an` (đi với âm nguyên âm — `an apple`), cả hai đều mang nghĩa "một cái bất kỳ".
- **Atomic visual elements (14 vùng vẽ độc lập):**
  1. Tiêu đề `A & AN`
  2. Phụ đề tiếng Việt `Một cái bất kỳ`
  3. Cột trái: `a`, gạch chân cam dưới `a`, `+ âm phụ âm`, hình quyển sách, `a book`, `một quyển sách`
  4. Cột phải: `an`, gạch chân cam dưới `an`, `+ âm nguyên âm`, hình quả táo, `an apple`, `một quả táo`

### Exact Text Inventory (Scene 01)

| ID | Exact visible text | Style ID | Target height & color | Function / location |
| :--- | :--- | :---: | :--- | :--- |
| TX01 | `A & AN` | T0 | 64–72 px, `#202124` | Scene title (top center) |
| TX02 | `Một cái bất kỳ` | T5 | 27–32 px, `#22A895` | Vietnamese subtitle (below title) |
| TX03 | `a` | T2 | 50–58 px, `#3478D4` | Primary learning item (left column, with floating `#F5A623` underline) |
| TX04 | `+ âm phụ âm` | T5 | 27–32 px, `#202124` | Rule explanation (left column) |
| TX05 | `a book` | T4 (+ T9) | 34–40 px, `#202124` (`a` in `#3478D4`) | Example phrase (left column) |
| TX06 | `một quyển sách` | T5 | 27–32 px, `#22A895` | Vietnamese meaning (left column) |
| TX07 | `an` | T2 | 50–58 px, `#3478D4` | Primary learning item (right column, with floating `#F5A623` underline) |
| TX08 | `+ âm nguyên âm` | T5 | 27–32 px, `#202124` | Rule explanation (right column) |
| TX09 | `an apple` | T4 (+ T9) | 34–40 px, `#202124` (`an` in `#3478D4`) | Example phrase (right column) |
| TX10 | `một quả táo` | T5 | 27–32 px, `#22A895` | Vietnamese meaning (right column) |

## 2. Complete Image Generation Prompt (English)

```text
[Overall Art Style & Palette]
Professional educational whiteboard animation graphic for an A1 English grammar lesson contrasting the articles "a" and "an". 16:9 widescreen landscape canvas (1920 × 1080 pixels), clean monoline hand-drawn marker drawing on an exact solid pure white background (#FFFFFF). Color palette limited strictly to: Pure White #FFFFFF, Marker Black #202124, Educational Blue #3478D4, Teal Green #22A895, and Accent Orange #F5A623. Flat 2D vector-like marker line art, consistent stroke weight, selective flat fills only inside outlines, zero gradients, zero shadows, no 3D effects, no paper texture, no grid, no border frame.

[Subtitle Safe Zone Mandate]
CRITICAL COMPOSITION RULE: The bottom 220 pixels of the 16:9 canvas (Y: 860 to 1080) must remain 100% EMPTY, UNTOUCHED PURE WHITE SPACE (#FFFFFF) reserved for dynamic subtitles. All illustrations, text, and underlines must be positioned strictly within the upper and middle canvas (Y: 50 to 830).

[Typography Lock]
TYPOGRAPHY LOCK — use this same lettering system for every scene and every text element. Render all text as neat, hand-printed whiteboard-marker lettering made from separate upright characters. The lettering must visibly feel drawn by the same person with the same marker: clean monoline strokes, slightly rounded hand-drawn terminals, simple open letterforms, controlled natural character variation, and a consistent baseline and spacing rhythm. It must look hand-printed rather than computer-typeset. Do not switch to an Arial-like or Helvetica-like digital sans-serif, serif typeface, cursive handwriting, italic lettering, calligraphy, decorative display lettering, or typewriter style. Use one lettering style for titles, keywords, labels, sentences, numerals, and formulas; hierarchy may change size and capitalization only, never the underlying lettering style, slant, stroke character, or typographic personality. Keep the lettering stroke weight near-uniform and visually compatible with the black marker outlines. Use `#202124` for text unless a scene explicitly assigns an approved emphasis color. Render every required word, number, label, question, answer option, formula, and punctuation exactly as quoted in the scene-specific instructions, preserving spelling, capitalization, quantities, and punctuation. Do not omit, duplicate, misspell, paraphrase, translate, or invent any written content. Keep the three typography levels visually distinct by size only: Main Idea, Keyword, and Label. The orange marker underline must float cleanly below the emphasized word with a 20-pixel gap, never touching letter descenders.

[Text Role Assignments]
These roles control hierarchy only. Preserve the exact same natural handwritten whiteboard-marker personality defined above; do not turn the lettering into a rigid geometric or computer-typeset font.
- TX01 exact text “A & AN”: T0 Scene title, target character height 64–72 px, #202124, largest text in the scene, no bold.
- TX02 exact text “Một cái bất kỳ”: T5 Supporting text / Vietnamese subtitle, target character height 27–32 px, #22A895.
- TX03 exact text “a”: T2 Primary learning item, target character height 50–58 px, #3478D4, paired with a separate floating orange (#F5A623) underline 20 px beneath it.
- TX04 exact text “+ âm phụ âm”: T5 Supporting rule text, target character height 27–32 px, #202124.
- TX05 exact text “a book”: T4 Example phrase, target character height 34–40 px, #202124, with T9 inline emphasis coloring only the word “a” in #3478D4 (same height, same stroke weight, no underline).
- TX06 exact text “một quyển sách”: T5 Vietnamese meaning, target character height 27–32 px, #22A895.
- TX07 exact text “an”: T2 Primary learning item, target character height 50–58 px, #3478D4, paired with a separate floating orange (#F5A623) underline 20 px beneath it.
- TX08 exact text “+ âm nguyên âm”: T5 Supporting rule text, target character height 27–32 px, #202124.
- TX09 exact text “an apple”: T4 Example phrase, target character height 34–40 px, #202124, with T9 inline emphasis coloring only the word “an” in #3478D4 (same height, same stroke weight, no underline).
- TX10 exact text “một quả táo”: T5 Vietnamese meaning, target character height 27–32 px, #22A895.
Do not add, omit, duplicate, or invent any other words, letters, numbers, or symbols.

[Stage Layout & Micro-Atomic Elements]
Open, spacious, symmetrical two-column whiteboard layout with NO outer frames, NO boxes, and NO dividing line. Maintain at least 40–50 px of clean white space between every independent element (isolated ink islands):
1. [HEADER — Top Center, Y: 65–215]: Place “A & AN” centered at Y: 70–140. Place “Một cái bất kỳ” centered directly beneath it at Y: 175–210, separated by at least 35 px of white space.
2. [LEFT COLUMN — X: 220–820, Y: 265–820]: Vertically centered column for “a”:
   - Top of column (Y: 265–325): Hand-printed blue word “a” with a clean horizontal orange underline (#F5A623) floating 20 px below it (zero contact).
   - Rule line (Y: 380–415): “+ âm phụ âm” in black marker lettering, at least 35 px below the orange underline.
   - Illustration (Y: 465–645): One simple, cohesive 2D flat marker illustration of a closed book (deep black #202124 monoline outline with selective flat educational blue #3478D4 cover accent and white pages). Keep at least 45 px of pure white space above and below the book.
   - Example phrase (Y: 695–735): “a book” directly below the book illustration (“a” in #3478D4, “book” in #202124).
   - Vietnamese meaning (Y: 775–810): “một quyển sách” in teal (#22A895), at least 35 px below “a book”.
3. [RIGHT COLUMN — X: 1100–1700, Y: 265–820]: Symmetrical vertically centered column for “an”, separated from the left column by a wide 280 px central white gutter:
   - Top of column (Y: 265–325): Hand-printed blue word “an” with a clean horizontal orange underline (#F5A623) floating 20 px below it (zero contact).
   - Rule line (Y: 380–415): “+ âm nguyên âm” in black marker lettering, at least 35 px below the orange underline.
   - Illustration (Y: 465–645): One simple, cohesive 2D flat marker illustration of a whole round apple with a small stem and leaf (deep black #202124 monoline outline, selective flat orange #F5A623 fill on the apple body, teal #22A895 fill on the leaf — strictly within the 5-color palette, no red). Keep at least 45 px of pure white space above and below the apple.
   - Example phrase (Y: 695–735): “an apple” directly below the apple illustration (“an” in #3478D4, “apple” in #202124).
   - Vietnamese meaning (Y: 775–810): “một quả táo” in teal (#22A895), at least 35 px below “an apple”.

[Strict Negative Rules]
No drawing hands, no marker pens, no human arms visible in frame. No red color or extra colors outside the approved 5-color palette. No boxes, no cards, no vertical divider lines. No elements touching each other, no overlapping outlines, no connected strokes between text and illustrations, no text touching underlines, no elements placed below Y=860 (bottom 220 px completely pure white). No photorealism, no 3D shading, no gradients, no drop shadows, no paper grain, no blurred edges, no misspellings or missing Vietnamese diacritics.
```

## 3. Optional Negative Prompt (English)

```text
hand, pen, marker in hand, drawing hand, arm, realistic skin, red color, unapproved colors, container box, card border, vertical divider line, touching elements, connected strokes between text and illustration, underline touching letters, crowded layout, overlapping bounding boxes, tangent lines, graphics in bottom 220px, content below Y=860, dark background, off-white, paper grain, texture, grid, vignette, 3D rendering, drop shadow, bevel, gradients, photorealism, cursive, script, serif, digital sans-serif, typos, misspelled words, missing Vietnamese diacritics, pseudo-text, gibberish, watermark, logo
```

## 4. CV & Layout Verification Guide (Scene 01)
- **Subtitle Safe Zone:** `Y = 860–1080` hoàn toàn trắng tinh `#FFFFFF` (nhãn `một quyển sách` và `một quả táo` kết thúc ở `Y ≤ 820`).
- **Tách vùng độc lập:** Gạch chân cam dưới `a` và `an` nổi rời ≥15–25 px; sách và táo cách chữ trên/dưới ≥40 px; khoảng trắng giữa cột trái và cột phải ≥200 px.
- **Chính tả tiếng Việt:** Kiểm tra đủ dấu cho `Một cái bất kỳ`, `+ âm phụ âm`, `+ âm nguyên âm`, `một quyển sách`, `một quả táo`.

---

# SCENE 02 — `THE` (`images/scene_02.png`)

## 1. Scene Overview
- **Scene ID:** `SCENE 02` (`00:20 – 00:40`)
- **Learning objective:** Hiểu 2 cách dùng cốt lõi của `the` (đã xác định): (1) nhắc lại lần hai (`I see a dog.` → `The dog is cute.`), và (2) vật duy nhất (`the sun`).
- **Atomic visual elements (13 vùng vẽ độc lập):**
  1. Tiêu đề `THE` & phụ đề `Đã xác định`
  2. Tầng trên bên trái: hình chú chó + `I see a dog.` + `Lần đầu (chưa rõ)`
  3. Mũi tên xanh `→` ở giữa
  4. Tầng trên bên phải: hình chú chó vui vẻ + `The dog is cute.` + gạch chân cam dưới `The` + `Nhắc lại (đã rõ)`
  5. Tầng dưới ở giữa: hình mặt trời + `the sun` + `mặt trời (duy nhất)`

### Exact Text Inventory (Scene 02)

| ID | Exact visible text | Style ID | Target height & color | Function / location |
| :--- | :--- | :---: | :--- | :--- |
| TX01 | `THE` | T0 | 64–72 px, `#202124` | Scene title (top center) |
| TX02 | `Đã xác định` | T5 | 27–32 px, `#22A895` | Vietnamese subtitle (below title) |
| TX03 | `I see a dog.` | T4 (+ T9) | 34–40 px, `#202124` (`a` in `#3478D4`) | First-mention example (upper-middle left) |
| TX04 | `Lần đầu (chưa rõ)` | T6 | 24–28 px, `#22A895` | Micro-label (below left sentence) |
| TX05 | `The dog is cute.` | T4 (+ T9) | 34–40 px, `#202124` (floating `#F5A623` underline under `The`) | Second-mention example (upper-middle right) |
| TX06 | `Nhắc lại (đã rõ)` | T6 | 24–28 px, `#22A895` | Micro-label (below right sentence & underline) |
| TX07 | `the sun` | T2 | 50–58 px, `#3478D4` | Unique-object example (lower-middle center-right) |
| TX08 | `mặt trời (duy nhất)` | T5 | 27–32 px, `#22A895` | Vietnamese meaning & note (below `the sun`) |

## 2. Complete Image Generation Prompt (English)

```text
[Overall Art Style & Palette]
Professional educational whiteboard animation graphic for an A1 English grammar lesson teaching the definite article "the". 16:9 widescreen landscape canvas (1920 × 1080 pixels), clean monoline hand-drawn marker drawing on an exact solid pure white background (#FFFFFF). Color palette limited strictly to: Pure White #FFFFFF, Marker Black #202124, Educational Blue #3478D4, Teal Green #22A895, and Accent Orange #F5A623. Flat 2D vector-like marker line art, consistent stroke weight, selective flat fills only inside outlines, zero gradients, zero shadows, no 3D effects, no paper texture, no grid, no border frame.

[Subtitle Safe Zone Mandate]
CRITICAL COMPOSITION RULE: The bottom 220 pixels of the 16:9 canvas (Y: 860 to 1080) must remain 100% EMPTY, UNTOUCHED PURE WHITE SPACE (#FFFFFF) reserved for dynamic subtitles. All illustrations, text, arrows, and underlines must be positioned strictly within the upper and middle canvas (Y: 50 to 835).

[Typography Lock]
TYPOGRAPHY LOCK — use this same lettering system for every scene and every text element. Render all text as neat, hand-printed whiteboard-marker lettering made from separate upright characters. The lettering must visibly feel drawn by the same person with the same marker: clean monoline strokes, slightly rounded hand-drawn terminals, simple open letterforms, controlled natural character variation, and a consistent baseline and spacing rhythm. It must look hand-printed rather than computer-typeset. Do not switch to an Arial-like or Helvetica-like digital sans-serif, serif typeface, cursive handwriting, italic lettering, calligraphy, decorative display lettering, or typewriter style. Use one lettering style for titles, keywords, labels, sentences, numerals, and formulas; hierarchy may change size and capitalization only, never the underlying lettering style, slant, stroke character, or typographic personality. Keep the lettering stroke weight near-uniform and visually compatible with the black marker outlines. Use `#202124` for text unless a scene explicitly assigns an approved emphasis color. Render every required word, number, label, question, answer option, formula, and punctuation exactly as quoted in the scene-specific instructions, preserving spelling, capitalization, quantities, and punctuation. Do not omit, duplicate, misspell, paraphrase, translate, or invent any written content. Keep the three typography levels visually distinct by size only: Main Idea, Keyword, and Label. The orange marker underline must float cleanly below the emphasized word with a 20-pixel gap, never touching letter descenders.

[Text Role Assignments]
These roles control hierarchy only. Preserve the exact same natural handwritten whiteboard-marker personality defined above; do not turn the lettering into a rigid geometric or computer-typeset font.
- TX01 exact text “THE”: T0 Scene title, target character height 64–72 px, #202124, largest text in the scene, no bold.
- TX02 exact text “Đã xác định”: T5 Supporting text / Vietnamese subtitle, target character height 27–32 px, #22A895.
- TX03 exact text “I see a dog.”: T4 Example sentence, target character height 34–40 px, #202124, with T9 inline emphasis coloring only the word “a” in #3478D4 (same height, same stroke weight, no underline).
- TX04 exact text “Lần đầu (chưa rõ)”: T6 Micro-label, target character height 24–28 px, #22A895.
- TX05 exact text “The dog is cute.”: T4 Example sentence, target character height 34–40 px, #202124 (all letters in #202124, including “The”), with a separate floating orange (#F5A623) underline positioned cleanly 20 px beneath only the word “The” (zero contact with letters).
- TX06 exact text “Nhắc lại (đã rõ)”: T6 Micro-label, target character height 24–28 px, #22A895.
- TX07 exact text “the sun”: T2 Primary learning item, target character height 50–58 px, #3478D4.
- TX08 exact text “mặt trời (duy nhất)”: T5 Vietnamese meaning and supporting note, target character height 27–32 px, #22A895.
Do not add, omit, duplicate, or invent any other words, letters, numbers, or symbols.

[Stage Layout & Micro-Atomic Elements]
Clean two-tier whiteboard composition with NO boxes or frames. Every visual object and text block must be an isolated ink island with at least 35–50 px of white space separating all elements:
1. [HEADER — Top Center, Y: 60–205]: Place “THE” centered at Y: 65–135. Place “Đã xác định” centered directly beneath it at Y: 170–205, separated by at least 35 px.
2. [UPPER TIER — Mentioned Before Flow, Y: 255–575]:
   - [LEFT STEP — X: 180–760]:
     * Simple, cute, single-cohesive 2D marker illustration of a sitting puppy/dog (deep black #202124 outline with selective blue #3478D4 collar accent; head, ears, body, and tail drawn as one connected cohesive figure) at Y: 255–420.
     * At least 40 px below the dog (Y: 465–505): Example sentence “I see a dog.” (“a” in #3478D4, remaining words in #202124).
     * At least 35 px below the sentence (Y: 540–570): Micro-label “Lần đầu (chưa rõ)” in teal (#22A895).
   - [CENTER ARROW — X: 830–1090, Y: 325–365]: One clean hand-drawn horizontal right-pointing arrow “→” in educational blue (#3478D4), floating with at least 45 px of white space separating it from both dog illustrations and all text.
   - [RIGHT STEP — X: 1160–1740]:
     * Same cute sitting puppy/dog drawn as a single cohesive 2D marker figure looking extra happy and friendly (deep black #202124 outline, selective blue #3478D4 collar, subtle happy wagging expression, NO brown or extra colors) at Y: 255–420.
     * At least 40 px below the dog (Y: 465–505): Example sentence “The dog is cute.” in #202124, with a crisp horizontal orange underline (#F5A623) floating cleanly 20 px beneath “The” (zero contact).
     * At least 35 px below the orange underline (Y: 550–580): Micro-label “Nhắc lại (đã rõ)” in teal (#22A895).
3. [LOWER TIER — Unique Object Example, Y: 645–825, Centered horizontally X: 540–1380]:
   - Separated vertically by at least 65 px of white space below the upper tier.
   - [LEFT OF CENTER — X: 560–730, Y: 650–815]: One simple, cohesive 2D marker illustration of a bright sun (round circle with clean rays; black #202124 outlines and selective flat orange #F5A623 fill inside the sun, no face needed).
   - [RIGHT OF SUN — X: 810–1360, separated horizontally from the sun by at least 60 px]:
     * Top line (Y: 675–735): Primary learning item “the sun” in educational blue (#3478D4).
     * Below it by at least 35 px (Y: 775–810): Supporting text “mặt trời (duy nhất)” in teal (#22A895).

[Strict Negative Rules]
No drawing hands, no marker pens, no human arms visible in frame. No brown, yellow, pink, or any colors outside the approved 5-color palette. No container boxes, no divider lines, no speech bubbles. No elements touching each other, no overlapping outlines, no connected strokes between text and illustrations, no arrow touching dogs or text, no text touching underlines, no elements placed below Y=860 (bottom 220 px completely pure white). No photorealism, no 3D shading, no gradients, no drop shadows, no paper texture, no misspellings or missing Vietnamese diacritics.
```

## 3. Optional Negative Prompt (English)

```text
hand, pen, marker in hand, drawing hand, arm, realistic skin, brown fur, pink tongue, yellow fill, unapproved colors, container box, card border, divider line, speech bubble, touching elements, connected strokes between text and illustration, arrow touching illustration, underline touching letters, crowded layout, overlapping bounding boxes, tangent lines, graphics in bottom 220px, content below Y=860, dark background, off-white, paper grain, texture, grid, vignette, 3D rendering, drop shadow, bevel, gradients, photorealism, cursive, script, serif, digital sans-serif, typos, misspelled words, missing Vietnamese diacritics, pseudo-text, gibberish, watermark, logo
```

## 4. CV & Layout Verification Guide (Scene 02)
- **Subtitle Safe Zone:** `Y = 860–1080` hoàn toàn trắng tinh `#FFFFFF` (nhóm `the sun` / `mặt trời (duy nhất)` kết thúc ở `Y ≤ 825`).
- **Tách vùng độc lập:** Hai chú chó là 2 khối minh họa nguyên khối riêng biệt; mũi tên xanh `→` cách cả hai chú chó ≥45 px; gạch chân cam dưới `The` nổi rời 20 px và tách rõ khỏi nhãn `Nhắc lại (đã rõ)`.
- **Màu sắc:** Chú chó chỉ dùng nét đen `#202124` + vòng cổ xanh `#3478D4` (không dùng màu nâu); mặt trời chỉ dùng nét đen + cam `#F5A623`.

---

# SCENE 03 — SCENE TỔNG KẾT `SUMMARY` (`images/scene_03.png`)

## 1. Scene Overview
- **Scene ID:** `SCENE 03` (`00:40 – 01:00`) — **Scene Tổng Kết Cuối Cùng**
- **Learning objective:** Hệ thống hóa nhanh 3 mạo từ `A`, `AN`, `THE` trong một bảng tổng kết 3 cột trực quan và chốt quy tắc vàng `A / AN = bất kỳ` vs. `THE = đã xác định`.
- **Atomic visual elements (19 vùng vẽ độc lập — áp dụng 2-Phase Container Rule):**
  1. Tiêu đề `SUMMARY` & phụ đề `Tổng kết: A, AN, THE`
  2. Khung viền bo góc lớn (`container` — vẽ rỗng đầu tiên, đệm lề trong ≥45 px trên cả 4 phía)
  3. Cột 1: `A`, `+ âm phụ âm`, icon sách, `a book`
  4. Cột 2: `AN`, `+ âm nguyên âm`, icon táo, `an apple`
  5. Cột 3: `THE`, `đã xác định`, icon mặt trời, `the sun`
  6. Thanh chốt mẹo nhớ bên dưới khung: `A / AN = bất kỳ` (+ gạch chân cam dưới `bất kỳ`) và `THE = đã xác định` (+ gạch chân cam dưới `đã xác định`)

### Exact Text Inventory (Scene 03)

| ID | Exact visible text | Style ID | Target height & color | Function / location |
| :--- | :--- | :---: | :--- | :--- |
| TX01 | `SUMMARY` | T0 | 64–72 px, `#202124` | Scene title (top center) |
| TX02 | `Tổng kết: A, AN, THE` | T5 | 27–32 px, `#22A895` | Vietnamese subtitle (below title) |
| TX03 | `A` | T2 | 50–58 px, `#3478D4` | Column 1 header |
| TX04 | `+ âm phụ âm` | T5 | 27–32 px, `#202124` | Column 1 rule |
| TX05 | `a book` | T4 (+ T9) | 34–40 px, `#202124` (`a` in `#3478D4`) | Column 1 example |
| TX06 | `AN` | T2 | 50–58 px, `#3478D4` | Column 2 header |
| TX07 | `+ âm nguyên âm` | T5 | 27–32 px, `#202124` | Column 2 rule |
| TX08 | `an apple` | T4 (+ T9) | 34–40 px, `#202124` (`an` in `#3478D4`) | Column 2 example |
| TX09 | `THE` | T2 | 50–58 px, `#3478D4` | Column 3 header |
| TX10 | `đã xác định` | T5 | 27–32 px, `#202124` | Column 3 rule |
| TX11 | `the sun` | T4 (+ T9) | 34–40 px, `#202124` (`the` in `#3478D4`) | Column 3 example |
| TX12 | `A / AN = bất kỳ` | T3 | 46–54 px, `#202124` (floating `#F5A623` underline under `bất kỳ`) | Key takeaway formula (bottom-left of stage) |
| TX13 | `THE = đã xác định` | T3 | 46–54 px, `#202124` (floating `#F5A623` underline under `đã xác định`) | Key takeaway formula (bottom-right of stage) |

## 2. Complete Image Generation Prompt (English)

```text
[Overall Art Style & Palette]
Professional educational whiteboard animation summary graphic for an A1 English grammar lesson recapping "a", "an", and "the". 16:9 widescreen landscape canvas (1920 × 1080 pixels), clean monoline hand-drawn marker drawing on an exact solid pure white background (#FFFFFF). Color palette limited strictly to: Pure White #FFFFFF, Marker Black #202124, Educational Blue #3478D4, Teal Green #22A895, and Accent Orange #F5A623. Flat 2D vector-like marker line art, consistent stroke weight, selective flat fills only inside outlines, zero gradients, zero shadows, no 3D effects, no paper texture, no grid.

[Subtitle Safe Zone Mandate]
CRITICAL COMPOSITION RULE: The bottom 220 pixels of the 16:9 canvas (Y: 860 to 1080) must remain 100% EMPTY, UNTOUCHED PURE WHITE SPACE (#FFFFFF) reserved for dynamic subtitles. All container borders, illustrations, text, and underlines must end strictly above Y: 840.

[Typography Lock]
TYPOGRAPHY LOCK — use this same lettering system for every scene and every text element. Render all text as neat, hand-printed whiteboard-marker lettering made from separate upright characters. The lettering must visibly feel drawn by the same person with the same marker: clean monoline strokes, slightly rounded hand-drawn terminals, simple open letterforms, controlled natural character variation, and a consistent baseline and spacing rhythm. It must look hand-printed rather than computer-typeset. Do not switch to an Arial-like or Helvetica-like digital sans-serif, serif typeface, cursive handwriting, italic lettering, calligraphy, decorative display lettering, or typewriter style. Use one lettering style for titles, keywords, labels, sentences, numerals, and formulas; hierarchy may change size and capitalization only, never the underlying lettering style, slant, stroke character, or typographic personality. Keep the lettering stroke weight near-uniform and visually compatible with the black marker outlines. Use `#202124` for text unless a scene explicitly assigns an approved emphasis color. Render every required word, number, label, question, answer option, formula, and punctuation exactly as quoted in the scene-specific instructions, preserving spelling, capitalization, quantities, and punctuation. Do not omit, duplicate, misspell, paraphrase, translate, or invent any written content. Keep the three typography levels visually distinct by size only: Main Idea, Keyword, and Label. The orange marker underline must float cleanly below the emphasized word with a 20-pixel gap, never touching letter descenders.

[Text Role Assignments]
These roles control hierarchy only. Preserve the exact same natural handwritten whiteboard-marker personality defined above; do not turn the lettering into a rigid geometric or computer-typeset font.
- TX01 exact text “SUMMARY”: T0 Scene title, target character height 64–72 px, #202124, largest text in the scene, no bold.
- TX02 exact text “Tổng kết: A, AN, THE”: T5 Supporting text / Vietnamese subtitle, target character height 27–32 px, #22A895.
- TX03 exact text “A”: T2 Primary learning item, target character height 50–58 px, #3478D4.
- TX04 exact text “+ âm phụ âm”: T5 Supporting rule text, target character height 27–32 px, #202124.
- TX05 exact text “a book”: T4 Example phrase, target character height 34–40 px, #202124, with T9 inline emphasis coloring “a” in #3478D4 (no underline).
- TX06 exact text “AN”: T2 Primary learning item, target character height 50–58 px, #3478D4.
- TX07 exact text “+ âm nguyên âm”: T5 Supporting rule text, target character height 27–32 px, #202124.
- TX08 exact text “an apple”: T4 Example phrase, target character height 34–40 px, #202124, with T9 inline emphasis coloring “an” in #3478D4 (no underline).
- TX09 exact text “THE”: T2 Primary learning item, target character height 50–58 px, #3478D4.
- TX10 exact text “đã xác định”: T5 Supporting rule text, target character height 27–32 px, #202124.
- TX11 exact text “the sun”: T4 Example phrase, target character height 34–40 px, #202124, with T9 inline emphasis coloring “the” in #3478D4 (no underline).
- TX12 exact text “A / AN = bất kỳ”: T3 Rule / takeaway formula, target character height 46–54 px, #202124, with a separate floating orange (#F5A623) underline positioned cleanly 20 px beneath “bất kỳ” (zero contact).
- TX13 exact text “THE = đã xác định”: T3 Rule / takeaway formula, target character height 46–54 px, #202124, with a separate floating orange (#F5A623) underline positioned cleanly 20 px beneath “đã xác định” (zero contact).
Do not add, omit, duplicate, or invent any other words, letters, numbers, or symbols.

[Stage Layout & Micro-Atomic Elements]
Clean structured whiteboard summary layout obeying the 2-Phase Container Rule and Isolated Ink Islands:
1. [HEADER — Top Center, Y: 55–195]: Place “SUMMARY” centered at Y: 60–130. Place “Tổng kết: A, AN, THE” centered directly beneath it at Y: 162–195, separated by at least 32 px.
2. [SUMMARY CONTAINER — Y: 240–685, X: 140–1780]:
   - Draw ONE large, clean, hand-drawn rounded-rectangle outline frame in deep black marker (#202124, uniform thin monoline stroke, NO fill, NO internal vertical divider lines touching the border).
   - Maintain a strict minimum 45 px pure white internal padding on all four inner sides (top, bottom, left, right) between the container outline and all internal elements so Computer Vision can cleanly separate the outer frame from the inside content.
   - Inside the container, arrange 3 evenly spaced vertical columns separated by generous 90 px+ horizontal white gutters:
     * [COLUMN 1 — Left, centered at X: 430]:
       - Top (Y: 295–350): “A” in blue (#3478D4)
       - Rule (Y: 388–420): “+ âm phụ âm” in black (#202124)
       - Icon (Y: 460–565): Simple cohesive 2D flat marker icon of a small closed book (#202124 outline, selective #3478D4 cover fill), at least 38 px clear white gap above and below.
       - Example (Y: 605–640): “a book” (“a” in #3478D4, “book” in #202124).
     * [COLUMN 2 — Center, centered at X: 960]:
       - Top (Y: 295–350): “AN” in blue (#3478D4)
       - Rule (Y: 388–420): “+ âm nguyên âm” in black (#202124)
       - Icon (Y: 460–565): Simple cohesive 2D flat marker icon of a round apple (#202124 outline, selective #F5A623 apple fill, #22A895 leaf fill — no red), at least 38 px clear white gap above and below.
       - Example (Y: 605–640): “an apple” (“an” in #3478D4, “apple” in #202124).
     * [COLUMN 3 — Right, centered at X: 1490]:
       - Top (Y: 295–350): “THE” in blue (#3478D4)
       - Rule (Y: 388–420): “đã xác định” in black (#202124)
       - Icon (Y: 460–565): Simple cohesive 2D flat marker icon of a bright sun (#202124 outline, selective #F5A623 fill), at least 38 px clear white gap above and below.
       - Example (Y: 605–640): “the sun” (“the” in #3478D4, “sun” in #202124).
3. [TAKEAWAY FORMULAS — Lower Stage, Y: 745–830, well above Y: 860]:
   - Separated by at least 55 px of white space below the bottom border of the container.
   - Two balanced phrases placed horizontally on the same baseline with at least 140 px of empty white space between them (no vertical bar or separator symbol between them):
     * Left-center (X: 250–860, Y: 750–800): “A / AN = bất kỳ” in #202124, with a clean horizontal orange underline (#F5A623) floating 20 px beneath “bất kỳ” (ending around Y: 825, zero contact).
     * Right-center (X: 1020–1670, Y: 750–800): “THE = đã xác định” in #202124, with a clean horizontal orange underline (#F5A623) floating 20 px beneath “đã xác định” (ending around Y: 825, zero contact).

[Strict Negative Rules]
No drawing hands, no marker pens, no human arms visible in frame. No red, yellow, or unapproved colors. No internal grid lines or divider lines touching the container border. No elements touching the container frame, no elements touching each other, no overlapping outlines, no text touching underlines, no elements placed below Y=860 (bottom 220 px completely pure white). No photorealism, no 3D shading, no gradients, no drop shadows, no paper texture, no misspellings or missing Vietnamese diacritics.
```

## 3. Optional Negative Prompt (English)

```text
hand, pen, marker in hand, drawing hand, arm, realistic skin, red color, yellow color, unapproved colors, internal divider lines, table grid lines touching border, touching elements, text touching box border, connected strokes between text and illustration, underline touching letters, crowded layout, overlapping bounding boxes, tangent lines, graphics in bottom 220px, content below Y=860, dark background, off-white, paper grain, texture, grid, vignette, 3D rendering, drop shadow, bevel, gradients, photorealism, cursive, script, serif, digital sans-serif, typos, misspelled words, missing Vietnamese diacritics, pseudo-text, gibberish, watermark, logo
```

## 4. CV & Layout Verification Guide (Scene 03)
- **2-Phase Container Rule:** Khung viền bo góc không có đường kẻ dọc chạm vào viền; lề trắng bên trong 4 phía đạt ≥45 px để OpenCV bóc tách nguyên viền khung (`container`) vẽ ở bước đầu, sau đó mới vẽ tuần tự 3 cột bên trong.
- **Subtitle Safe Zone:** `Y = 860–1080` hoàn toàn trắng tinh `#FFFFFF` (hai gạch chân cam dưới thanh chốt mẹo nhớ kết thúc ở `Y ≤ 830`).
- **Tách vùng độc lập:** Hai công thức `A / AN = bất kỳ` và `THE = đã xác định` cách nhau ≥140 px, không có vạch ngăn dính chữ; gạch chân cam nổi rời 20 px không chạm đuôi chữ `y` hay dấu nặng dưới chữ `ị`.
