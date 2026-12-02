# IMAGE GENERATION PROMPTS — FAMILY VOCABULARY (A1, 3 MINUTES)

## Global production note

Generate **one complete image per scene**. Each image must contain all exact visible text, illustrations, symbols and layout elements for that scene together in one composition. Do not generate text-free art for later compulsory text composition. Do not include drawing hands, pens or markers.

**Canvas for every prompt:** 16:9 landscape, 1920 × 1080 px, exact pure white `#FFFFFF` background. Keep the full bottom 220 px (`Y=860–1080`) completely empty. Place every educational element within `Y=50–860`.

**Palette for every prompt:** `#FFFFFF`, `#202124`, `#3478D4`, `#22A895`, `#F5A623` only. Keep characters and fills simple, 2D and flat; no extra colors for skin, hair or clothing. Use black outlines and selective approved blue, teal and orange fills.

**Rendering reminder:** Image models may imperfectly reproduce text. Inspect every output word-by-word and regenerate or correct the prompt when any text is missing, duplicated, misspelled, replaced by pseudo-text or rendered in an inconsistent style. Do not accept an image until it passes Gates A–H in the supplied master style guide.

---

# SCENE 01 — FAMILY / GIA ĐÌNH

**Learning objective:** Establish the topic and let the learner associate the English word “family” with a family group.

**Atomic visual elements:** (1) Main title; (2) Vietnamese meaning; (3) one cohesive family-of-four illustration; (4) a few isolated orange accent strokes.

**Exact text inventory**

| ID   | Exact visible text | Style                      | Role               |
| ---- | ------------------ | -------------------------- | ------------------ |
| TX01 | `FAMILY`         | T0, 64–72 px, `#202124` | Main scene title   |
| TX02 | `Gia đình`     | T5, 27–32 px, `#22A895` | Vietnamese meaning |

**Complete image-generation prompt (English)**

```text
Create one complete, production-ready 2D whiteboard-animation scene image for an A1 English vocabulary lesson about family. The image must be a 16:9 widescreen landscape canvas, 1920 × 1080 pixels, with an exact solid pure white background (#FFFFFF). Use only this five-color palette: pure white #FFFFFF, deep marker black #202124, educational blue #3478D4, teal green #22A895, and accent orange #F5A623. Use clean, organic, hand-drawn monoline marker outlines with consistent stroke weight and simple flat selective fills. No gradients, shadows, textures, 3D effects, photorealism, paper grain, vignette, or border.

COMPOSITION AND LAYOUT:
1. Place the exact main title “FAMILY” near the upper center of the educational stage, around Y=90–175. It is the largest text element and must be easy to read.
2. Place the exact Vietnamese meaning “Gia đình” directly beneath the title, with generous separation. Use teal lettering.
3. Below the text, draw one friendly, close-knit family group of four: two adult parents, one boy and one girl. Each person must be a single cohesive organic character, with head, hair, body and clothing connected naturally as one complete figure. Use only black outlines and simple blue, teal and orange clothing accents; do not use any unapproved colors. The family should look warm and welcoming, with simple expressive faces and no unnecessary detail.
4. Add only a few short orange accent strokes around the title or family group. Keep each accent isolated and separated from all lettering and outlines.
5. Center the composition with generous white space. Do not add a house, furniture, extra people, flags, speech bubbles, labels, names, numbers, or any other text.

TYPOGRAPHY LOCK — use this same lettering system for every scene and every text element. Render all text as neat, hand-printed whiteboard-marker lettering made from separate upright characters. The lettering must visibly feel drawn by the same person with the same marker: clean monoline strokes, slightly rounded hand-drawn terminals, simple open letterforms, controlled natural character variation, and a consistent baseline and spacing rhythm. It must look hand-printed rather than computer-typeset. Do not switch to an Arial-like or Helvetica-like digital sans-serif, serif typeface, cursive handwriting, italic lettering, calligraphy, decorative display lettering, or typewriter style. Use one lettering style for titles, keywords, labels, sentences, numerals, and formulas; hierarchy may change size and capitalization only, never the underlying lettering style, slant, stroke character, or typographic personality. Keep the lettering stroke weight near-uniform and visually compatible with the black marker outlines. Use `#202124` for text unless a scene explicitly assigns an approved emphasis color. Render every required word, number, label, question, answer option, formula, and punctuation exactly as quoted in the scene-specific instructions, preserving spelling, capitalization, quantities, and punctuation. Do not omit, duplicate, misspell, paraphrase, translate, or invent any written content. Keep the three typography levels visually distinct by size only: Main Idea, Keyword, and Label. The orange marker underline must float cleanly below the emphasized word with a 20-pixel gap, never touching letter descenders.

TEXT ROLE ASSIGNMENTS — these roles control hierarchy only. Preserve the natural handwritten marker personality described above; do not turn the lettering into a rigid geometric or computer-typeset font.
- TX01 exact text “FAMILY”: T0 Scene title, target character height 64–72 px, #202124, largest text in the scene, no bold.
- TX02 exact text “Gia đình”: T5 Supporting text / Vietnamese meaning, target character height 27–32 px, #22A895.
Do not add any other written content.

SPACING AND COMPUTER-VISION RULES:
Keep at least 35–50 px of clean white space between the title, Vietnamese meaning, character illustration and accent marks. Keep independent visual objects as isolated ink islands; no touching contours, no connected strokes, no overlaps and no tangent lines. Do not use a container or card. Keep every element above Y=860. The bottom strip from Y=860 to Y=1080 must remain completely untouched pure white.

STRICT NEGATIVE RULES:
No drawing hands, no marker pens, no pens, no arms holding tools, no visible production equipment. No extra text, pseudo-text, misspellings, decorative alphabet, captions, watermark, logo, frame, paper texture, grid, vignette, gradients, shadows, 3D rendering, photorealism, cursive, serif, digital sans-serif, crowded layout, overlapping objects, connected text and illustration strokes, or any content in the bottom 220 pixels.
```

**Optional negative prompt (English):**

```text
hand, pen, marker in hand, drawing hand, arm holding a tool, realistic skin, extra colors outside the approved five-color palette, touching elements, connected strokes between text and illustration, crowded layout, overlapping bounding boxes, tangent lines, pseudo-text, gibberish, misspelled words, extra labels, extra people, text in bottom 220px, content below Y=860, off-white background, paper grain, texture, grid, vignette, gradients, drop shadow, 3D rendering, photorealism, cursive, calligraphy, serif, digital sans-serif, watermark, logo, border
```

**CV / layout verification:** Title upper center; meaning directly below with at least 35 px separation; family group centered below text; all body content ends above Y=860; bottom 220 px blank; only approved five colors; family members are complete cohesive figures.

---

# SCENE 02 — FATHER / MOTHER / PARENTS

**Learning objective:** Learn the words for father and mother, then understand “parents” as the two parents together.

**Atomic visual elements:** (1) Title; (2) father portrait and label; (3) mother portrait and label; (4) a simple group connector; (5) collective word and Vietnamese meaning.

**Exact text inventory**

| ID   | Exact visible text | Style                      | Role                       |
| ---- | ------------------ | -------------------------- | -------------------------- |
| TX01 | `PARENTS`        | T0, 64–72 px, `#202124` | Main scene title           |
| TX02 | `father`         | T2, 50–58 px, `#3478D4` | Primary vocabulary item    |
| TX03 | `bố`            | T5, 27–32 px, `#22A895` | Vietnamese meaning         |
| TX04 | `mother`         | T2, 50–58 px, `#3478D4` | Primary vocabulary item    |
| TX05 | `mẹ`            | T5, 27–32 px, `#22A895` | Vietnamese meaning         |
| TX06 | `parents`        | T2, 50–58 px, `#3478D4` | Collective vocabulary item |
| TX07 | `bố mẹ`        | T5, 27–32 px, `#22A895` | Vietnamese meaning         |

**Complete image-generation prompt (English)**

```text
Create one complete educational whiteboard-animation scene image teaching the A1 family words father, mother and parents. Use a 16:9 landscape canvas, 1920 × 1080 pixels, with exact pure white background #FFFFFF. Restrict every graphic, outline and fill to #FFFFFF, #202124, #3478D4, #22A895 and #F5A623 only. Use clean, organic hand-drawn monoline marker strokes, consistent line weight, 2D flat shapes and selective fills. No gradient, shadows, texture, 3D or photorealism.

COMPOSITION:
1. At the top of the educational stage, show the exact title “PARENTS” in black marker lettering.
2. In the middle row, arrange two separate, balanced portrait illustrations with a generous white gutter between them. On the left, show a friendly adult father; on the right, show a friendly adult mother. Each portrait must be a single cohesive character, not disconnected facial features or clothing pieces. Use simple, friendly faces and only approved palette accents.
3. Under the father portrait, show the exact English word “father” in blue, then the exact Vietnamese gloss “bố” in teal below it.
4. Under the mother portrait, show the exact English word “mother” in blue, then the exact Vietnamese gloss “mẹ” in teal below it.
5. In the lower middle portion of the educational stage, show a simple, clean grouping connector or two short converging lines that visually associate the two parent portraits. Keep the connector at least 30 px away from all text.
6. Beneath the connector, show the exact English word “parents” in blue and the exact Vietnamese gloss “bố mẹ” in teal below it. This grouping must clearly refer to both parent portraits together.
7. Use orange only for a few small, isolated emphasis marks if needed. Do not let accents touch letters, portraits or connector lines.
8. Use a spacious, symmetrical layout. Do not add children, grandparents, a house, extra labels, numbers, speech bubbles, explanatory sentences or any text not listed below.

TYPOGRAPHY LOCK — use this same lettering system for every scene and every text element. Render all text as neat, hand-printed whiteboard-marker lettering made from separate upright characters. The lettering must visibly feel drawn by the same person with the same marker: clean monoline strokes, slightly rounded hand-drawn terminals, simple open letterforms, controlled natural character variation, and a consistent baseline and spacing rhythm. It must look hand-printed rather than computer-typeset. Do not switch to an Arial-like or Helvetica-like digital sans-serif, serif typeface, cursive handwriting, italic lettering, calligraphy, decorative display lettering, or typewriter style. Use one lettering style for titles, keywords, labels, sentences, numerals, and formulas; hierarchy may change size and capitalization only, never the underlying lettering style, slant, stroke character, or typographic personality. Keep the lettering stroke weight near-uniform and visually compatible with the black marker outlines. Use `#202124` for text unless a scene explicitly assigns an approved emphasis color. Render every required word, number, label, question, answer option, formula, and punctuation exactly as quoted in the scene-specific instructions, preserving spelling, capitalization, quantities, and punctuation. Do not omit, duplicate, misspell, paraphrase, translate, or invent any written content. Keep the three typography levels visually distinct by size only: Main Idea, Keyword, and Label. The orange marker underline must float cleanly below the emphasized word with a 20-pixel gap, never touching letter descenders.

TEXT ROLE ASSIGNMENTS — keep the exact same natural handwritten marker construction for every role.
- TX01 “PARENTS”: T0 Scene title, 64–72 px, #202124, no bold.
- TX02 “father”: T2 Primary learning item, 50–58 px, #3478D4.
- TX03 “bố”: T5 Vietnamese supporting meaning, 27–32 px, #22A895.
- TX04 “mother”: T2 Primary learning item, 50–58 px, #3478D4.
- TX05 “mẹ”: T5 Vietnamese supporting meaning, 27–32 px, #22A895.
- TX06 “parents”: T2 Primary learning item, 50–58 px, #3478D4.
- TX07 “bố mẹ”: T5 Vietnamese supporting meaning, 27–32 px, #22A895.
Do not add, omit, repeat or alter any text.

UNIVERSAL CLEARANCE AND CV RULES:
Keep every text line at least 35–50 px away from the nearest portrait or connector. Keep at least 35 px vertically between independent text blocks. If a frame is added, it must have at least 40 px internal padding; preferably use no frames. Every object must remain an isolated ink island with no touching or intersecting contours. Keep arrows/connectors at least 30 px from text. All content must end above Y=860. Leave the full bottom strip Y=860–1080 completely empty pure white for subtitles.

STRICT NEGATIVE RULES:
No hands, drawing hands, pens, markers, arms holding tools, extra family members, extra text, pseudo-text, misspellings, crowded layout, touching elements, connected text and illustration strokes, overlapping portraits, overlapping bounding boxes, tangent lines, text touching borders, bottom-zone content, paper texture, off-white background, grid, vignette, gradients, shadows, 3D effects, photorealism, cursive, calligraphy, serif or digital sans-serif lettering.
```

**Optional negative prompt (English):**

```text
hand, pen, marker in hand, drawing hand, arm holding a tool, extra family members, extra text, typo, gibberish, pseudo-text, touching elements, connected strokes, text touching illustration, text touching connector, crowded layout, overlapping portraits, overlapping bounding boxes, tangent lines, graphics in bottom 220px, content below Y=860, unapproved colors, off-white, paper grain, texture, grid, vignette, gradient, drop shadow, 3D, photorealism, cursive, calligraphy, serif, digital sans-serif, watermark, logo, frame
```

**CV / layout verification:** Title at top; father and mother portraits occupy separate columns; labels are directly beneath their corresponding portraits with safe white gaps; group connector does not touch text; `parents` is visually below and refers to both; bottom 220 px blank.

---

# SCENE 03 — BROTHER & SISTER

**Learning objective:** Distinguish and remember the words brother and sister.

**Atomic visual elements:** (1) Title; (2) one cohesive boy character; (3) one cohesive girl character; (4) English headwords and Vietnamese glosses.

**Exact text inventory**

| ID   | Exact visible text   | Style                      | Role                    |
| ---- | -------------------- | -------------------------- | ----------------------- |
| TX01 | `BROTHER & SISTER` | T0, 64–72 px, `#202124` | Main scene title        |
| TX02 | `brother`          | T2, 50–58 px, `#3478D4` | Primary vocabulary item |
| TX03 | `anh/em trai`      | T5, 27–32 px, `#22A895` | Vietnamese meaning      |
| TX04 | `sister`           | T2, 50–58 px, `#3478D4` | Primary vocabulary item |
| TX05 | `chị/em gái`     | T5, 27–32 px, `#22A895` | Vietnamese meaning      |

**Complete image-generation prompt (English)**

```text
Create one complete 2D whiteboard-animation vocabulary scene for beginner English learners. The lesson topic is siblings: brother and sister. Use a 16:9 widescreen canvas, 1920 × 1080 pixels, exact solid pure white background #FFFFFF. Limit all line art, text and fills to the approved palette only: #FFFFFF, #202124, #3478D4, #22A895 and #F5A623. Draw clean, friendly, organic monoline marker illustrations with consistent stroke weight, 2D flat shapes and selective approved-color fills. No gradient, shadow, texture, 3D or photorealism.

COMPOSITION:
1. At the top, place the exact title “BROTHER & SISTER” in deep marker black. It must be the largest text in the scene.
2. Under the title, arrange two clearly separated character zones side by side, with equal visual weight and generous white space.
3. In the left zone, draw one friendly boy child as a complete, cohesive character. Beneath him, place the exact English word “brother” in educational blue, followed by the exact Vietnamese gloss “anh/em trai” in teal.
4. In the right zone, draw one friendly girl child as a complete, cohesive character. Beneath her, place the exact English word “sister” in educational blue, followed by the exact Vietnamese gloss “chị/em gái” in teal.
5. Make the children visually distinct through simple hairstyle or clothing silhouettes, while using only the approved palette. Do not use pink, brown, skin-tone fills or any color outside the five approved colors.
6. Use no arrows or complex diagrams. A single short orange accent mark may sit near the central gap, but it must not touch either character or any text.
7. Keep the layout calm and balanced. Do not add parents, grandparents, a house, extra children, age labels, names, numbers, speech bubbles or any text beyond the five exact strings listed.

TYPOGRAPHY LOCK — use this same lettering system for every scene and every text element. Render all text as neat, hand-printed whiteboard-marker lettering made from separate upright characters. The lettering must visibly feel drawn by the same person with the same marker: clean monoline strokes, slightly rounded hand-drawn terminals, simple open letterforms, controlled natural character variation, and a consistent baseline and spacing rhythm. It must look hand-printed rather than computer-typeset. Do not switch to an Arial-like or Helvetica-like digital sans-serif, serif typeface, cursive handwriting, italic lettering, calligraphy, decorative display lettering, or typewriter style. Use one lettering style for titles, keywords, labels, sentences, numerals, and formulas; hierarchy may change size and capitalization only, never the underlying lettering style, slant, stroke character, or typographic personality. Keep the lettering stroke weight near-uniform and visually compatible with the black marker outlines. Use `#202124` for text unless a scene explicitly assigns an approved emphasis color. Render every required word, number, label, question, answer option, formula, and punctuation exactly as quoted in the scene-specific instructions, preserving spelling, capitalization, quantities, and punctuation. Do not omit, duplicate, misspell, paraphrase, translate, or invent any written content. Keep the three typography levels visually distinct by size only: Main Idea, Keyword, and Label. The orange marker underline must float cleanly below the emphasized word with a 20-pixel gap, never touching letter descenders.

TEXT ROLE ASSIGNMENTS — preserve the same natural handwritten marker personality for all roles.
- TX01 “BROTHER & SISTER”: T0 Scene title, 64–72 px, #202124, no bold.
- TX02 “brother”: T2 Primary learning item, 50–58 px, #3478D4.
- TX03 “anh/em trai”: T5 Vietnamese supporting meaning, 27–32 px, #22A895.
- TX04 “sister”: T2 Primary learning item, 50–58 px, #3478D4.
- TX05 “chị/em gái”: T5 Vietnamese supporting meaning, 27–32 px, #22A895.
Do not add or omit any visible text.

UNIVERSAL CLEARANCE AND CV RULES:
Maintain at least 35–50 px between each character and its text. Keep the left and right zones separated by a generous central white gutter. Text blocks must be at least 35 px apart. No overlapping outlines, no joined strokes, no tangent lines and no text touching illustrations. Do not use card borders. Keep all content above Y=860 and leave Y=860–1080 entirely blank pure white for subtitles.

STRICT NEGATIVE RULES:
No hands, no drawing hand, no pen, no marker, no arm holding a tool, no extra characters, no extra words, no misspellings, no pseudo-text, no unapproved colors, no connected strokes, no overlapping objects, no crowded layout, no text touching figures, no content in bottom 220px, no paper grain, texture, grid, vignette, off-white background, gradients, shadows, 3D, photorealism, cursive, calligraphy, serif or digital sans-serif lettering.
```

**Optional negative prompt (English):**

```text
hand, drawing hand, pen, marker, arm holding a tool, extra people, extra labels, extra text, typo, gibberish, pseudo-text, unapproved colors, pink, brown, skin tone, touching elements, connected strokes, overlapping characters, crowded layout, text touching figures, tangent lines, graphics in bottom 220px, content below Y=860, paper texture, off-white, grid, vignette, gradient, shadow, 3D, photorealism, cursive, calligraphy, serif, digital sans-serif, watermark, logo, frame
```

**CV / layout verification:** Two balanced columns; boy and girl are separate complete figures; English headwords are blue and larger than teal Vietnamese glosses; all text is legible and exact; central gutter is clear; bottom 220 px blank.

---

# SCENE 04 — GRANDFATHER / GRANDMOTHER / GRANDPARENTS

**Learning objective:** Learn the two individual grandparent words and the collective word grandparents.

**Atomic visual elements:** (1) Title; (2) grandfather portrait and labels; (3) grandmother portrait and labels; (4) group connector; (5) collective word and gloss.

**Exact text inventory**

| ID   | Exact visible text | Style                      | Role                       |
| ---- | ------------------ | -------------------------- | -------------------------- |
| TX01 | `GRANDPARENTS`   | T0, 64–72 px, `#202124` | Main scene title           |
| TX02 | `grandfather`    | T2, 50–58 px, `#3478D4` | Primary vocabulary item    |
| TX03 | `ông`           | T5, 27–32 px, `#22A895` | Vietnamese meaning         |
| TX04 | `grandmother`    | T2, 50–58 px, `#3478D4` | Primary vocabulary item    |
| TX05 | `bà`            | T5, 27–32 px, `#22A895` | Vietnamese meaning         |
| TX06 | `grandparents`   | T2, 50–58 px, `#3478D4` | Collective vocabulary item |
| TX07 | `ông bà`       | T5, 27–32 px, `#22A895` | Vietnamese meaning         |

**Complete image-generation prompt (English)**

```text
Create one complete educational 2D whiteboard-animation scene image for an A1 English vocabulary lesson teaching grandfather, grandmother and grandparents. Use a 16:9 widescreen landscape canvas, 1920 × 1080 pixels, with exact solid pure white background #FFFFFF. Use only the five approved colors: #FFFFFF, #202124, #3478D4, #22A895 and #F5A623. Draw clean, organic, friendly monoline marker illustrations with consistent stroke weight, simple flat 2D forms and selective fills. Do not use gradients, shadows, textures, 3D effects or photorealism.

COMPOSITION:
1. At the top of the content stage, place the exact title “GRANDPARENTS” in deep marker black. It must be the largest text element.
2. In the middle row, show two distinct elderly-adult portraits side by side with a wide white gutter. The left portrait is a friendly grandfather, with a simple age cue such as glasses or neatly simplified hair. The right portrait is a friendly grandmother, with a simple age cue such as a bun or glasses. Each person must be a single cohesive organic character. Avoid excessive facial detail.
3. Beneath the left portrait, show the exact English word “grandfather” in blue and the exact Vietnamese meaning “ông” in teal below it.
4. Beneath the right portrait, show the exact English word “grandmother” in blue and the exact Vietnamese meaning “bà” in teal below it.
5. Below the two individual labels, add a simple grouping connector that visually combines both grandparents. Keep the connector separate from text and portraits.
6. Under the connector, show the exact English word “grandparents” in blue and its exact Vietnamese meaning “ông bà” in teal below it.
7. If using orange emphasis strokes, use only a few small isolated accents. Do not underline or circle words unless there is enough clean clearance.
8. Do not add parents, children, a family tree, a house, extra words, relationship labels, numbers, speech bubbles, or any unlisted content.

TYPOGRAPHY LOCK — use this same lettering system for every scene and every text element. Render all text as neat, hand-printed whiteboard-marker lettering made from separate upright characters. The lettering must visibly feel drawn by the same person with the same marker: clean monoline strokes, slightly rounded hand-drawn terminals, simple open letterforms, controlled natural character variation, and a consistent baseline and spacing rhythm. It must look hand-printed rather than computer-typeset. Do not switch to an Arial-like or Helvetica-like digital sans-serif, serif typeface, cursive handwriting, italic lettering, calligraphy, decorative display lettering, or typewriter style. Use one lettering style for titles, keywords, labels, sentences, numerals, and formulas; hierarchy may change size and capitalization only, never the underlying lettering style, slant, stroke character, or typographic personality. Keep the lettering stroke weight near-uniform and visually compatible with the black marker outlines. Use `#202124` for text unless a scene explicitly assigns an approved emphasis color. Render every required word, number, label, question, answer option, formula, and punctuation exactly as quoted in the scene-specific instructions, preserving spelling, capitalization, quantities, and punctuation. Do not omit, duplicate, misspell, paraphrase, translate, or invent any written content. Keep the three typography levels visually distinct by size only: Main Idea, Keyword, and Label. The orange marker underline must float cleanly below the emphasized word with a 20-pixel gap, never touching letter descenders.

TEXT ROLE ASSIGNMENTS — preserve the same natural hand-printed marker style across all roles.
- TX01 “GRANDPARENTS”: T0 Scene title, target height 64–72 px, #202124, no bold.
- TX02 “grandfather”: T2 Primary learning item, 50–58 px, #3478D4.
- TX03 “ông”: T5 Vietnamese supporting meaning, 27–32 px, #22A895.
- TX04 “grandmother”: T2 Primary learning item, 50–58 px, #3478D4.
- TX05 “bà”: T5 Vietnamese supporting meaning, 27–32 px, #22A895.
- TX06 “grandparents”: T2 Primary learning item, 50–58 px, #3478D4.
- TX07 “ông bà”: T5 Vietnamese supporting meaning, 27–32 px, #22A895.
Do not add, omit, duplicate or alter any written content.

UNIVERSAL CLEARANCE AND CV RULES:
Keep all labels at least 35–50 px away from character outlines. Keep at least 35 px between independent text blocks. Keep the grouping connector at least 30 px from every text boundary. If any containers are used, they require at least 40 px of internal padding; preferably use no containers. Prevent ink bridges and touching contours. Keep the entire educational composition above Y=860. Leave the whole bottom strip Y=860–1080 completely empty pure white for subtitles.

STRICT NEGATIVE RULES:
No hands, no drawing hands, no pens, no markers, no arms holding tools, no extra people, no additional family words, no pseudo-text, no misspellings, no crowded layout, no touching objects, no overlapping portraits, no connected strokes, no tangent lines, no content in bottom 220px, no paper texture, off-white background, grid, vignette, gradients, shadows, 3D effects, photorealism, cursive, calligraphy, serif or digital sans-serif typography.
```

**Optional negative prompt (English):**

```text
hand, drawing hand, pen, marker, arm holding a tool, extra people, extra vocabulary, extra labels, typo, pseudo-text, gibberish, unapproved colors, touching elements, connected strokes, text touching illustrations, overlapping portraits, crowded layout, tangent lines, graphics in bottom 220px, content below Y=860, paper grain, texture, grid, vignette, gradient, shadow, 3D rendering, photorealism, cursive, calligraphy, serif, digital sans-serif, watermark, logo, frame
```

**CV / layout verification:** Grandfather and grandmother are shown as two separate cohesive figures; each English word is directly associated with the correct figure; the group connector leads to `grandparents` only; the collective label appears after both individual words; bottom 220 px blank.

---

# SCENE 05 — QUICK CHECK AND “THIS IS MY…”

**Learning objective:** Retrieve a family word from a visual clue and use the pattern “This is my + family word.”

**Atomic visual elements:** (1) title/question; (2) one mother portrait; (3) two answer options; (4) correct-answer check; (5) sentence pattern; (6) two example sentences with small corresponding figures.

**Exact text inventory**

| ID   | Exact visible text            | Style                       | Role                             |
| ---- | ----------------------------- | --------------------------- | -------------------------------- |
| TX01 | `WHO IS SHE?`               | T7a, 38–44 px, `#3478D4` | Exercise question                |
| TX02 | `mother`                    | T7b, 36–42 px, `#202124` | Answer option and correct answer |
| TX03 | `sister`                    | T7b, 36–42 px, `#202124` | Answer option                    |
| TX04 | `This is my + family word.` | T3, 46–54 px, `#202124`  | Sentence pattern                 |
| TX05 | `This is my father.`        | T4, 34–40 px, `#202124`  | Model sentence                   |
| TX06 | `This is my grandmother.`   | T4, 34–40 px, `#202124`  | Model sentence                   |

**Complete image-generation prompt (English)**

```text
Create one complete, clean 2D whiteboard-animation review scene for beginner A1 English learners. This scene contains a quick family-vocabulary recognition question and a simple sentence pattern. Use a 16:9 landscape canvas, 1920 × 1080 pixels, with exact pure white background #FFFFFF. Restrict all graphics, text and fills to #FFFFFF, #202124, #3478D4, #22A895 and #F5A623 only. Use organic, hand-drawn monoline marker outlines, a consistent stroke weight, flat 2D shapes and selective approved-color fills. No gradients, shadows, paper texture, 3D effects or photorealism.

COMPOSITION:
Organize the educational stage into two clear horizontal zones, leaving generous white gutters between every object.

UPPER ZONE — QUICK RECALL:
1. Place the exact question “WHO IS SHE?” in blue near the top-left or top-center of the upper zone.
2. Beside the question, draw one friendly adult woman as a single cohesive character. Reuse the same simple mother-character design established in the parents scene: adult woman, friendly expression, simple hair silhouette and approved teal/orange/blue clothing accents. Do not add any unapproved colors.
3. Beneath the portrait, place two separate answer options on one line or in two balanced positions: the exact word “mother” and the exact word “sister”. Both must have equal text size, color and visual weight. Do not show a checkmark or circle touching either option.
4. Add one small teal checkmark near the `mother` option to indicate the correct answer, but keep at least 25 px of white space between the checkmark and the letters. The mark must be visually separable and must not cross the text. The illustration must remain understandable without relying on the checkmark alone.

LOWER ZONE — SENTENCE PATTERN:
5. Place the exact sentence pattern “This is my + family word.” as a clear, single line in deep marker black. It is the main rule/formula of the lower zone.
6. Beneath it, show the exact model sentence “This is my father.” with a small, simple cohesive father portrait to one side.
7. Beneath that, show the exact model sentence “This is my grandmother.” with a small, simple cohesive grandmother portrait to one side.
8. Keep the two model sentences equal in style and size. Their portraits must be separate, small and visually subordinate to the sentence pattern.
9. Do not add a recap list, additional vocabulary, translations, numbering, instruction text, explanations, icons with letters, or any text not listed in the text inventory.

TYPOGRAPHY LOCK — use this same lettering system for every scene and every text element. Render all text as neat, hand-printed whiteboard-marker lettering made from separate upright characters. The lettering must visibly feel drawn by the same person with the same marker: clean monoline strokes, slightly rounded hand-drawn terminals, simple open letterforms, controlled natural character variation, and a consistent baseline and spacing rhythm. It must look hand-printed rather than computer-typeset. Do not switch to an Arial-like or Helvetica-like digital sans-serif, serif typeface, cursive handwriting, italic lettering, calligraphy, decorative display lettering, or typewriter style. Use one lettering style for titles, keywords, labels, sentences, numerals, and formulas; hierarchy may change size and capitalization only, never the underlying lettering style, slant, stroke character, or typographic personality. Keep the lettering stroke weight near-uniform and visually compatible with the black marker outlines. Use `#202124` for text unless a scene explicitly assigns an approved emphasis color. Render every required word, number, label, question, answer option, formula, and punctuation exactly as quoted in the scene-specific instructions, preserving spelling, capitalization, quantities, and punctuation. Do not omit, duplicate, misspell, paraphrase, translate, or invent any written content. Keep the three typography levels visually distinct by size only: Main Idea, Keyword, and Label. The orange marker underline must float cleanly below the emphasized word with a 20-pixel gap, never touching letter descenders.

TEXT ROLE ASSIGNMENTS — do not change the underlying handwriting construction for any role.
- TX01 “WHO IS SHE?”: T7a Exercise question, target height 38–44 px, #3478D4.
- TX02 “mother”: T7b Exercise answer option, target height 36–42 px, #202124.
- TX03 “sister”: T7b Exercise answer option, target height 36–42 px, #202124. It must match `mother` in size and visual weight.
- TX04 “This is my + family word.”: T3 Sentence pattern / formula, target height 46–54 px, #202124.
- TX05 “This is my father.”: T4 Model sentence, target height 34–40 px, #202124.
- TX06 “This is my grandmother.”: T4 Model sentence, target height 34–40 px, #202124.
Do not add, omit, duplicate or paraphrase any visible text. Preserve capitalization and punctuation exactly as quoted.

UNIVERSAL CLEARANCE AND CV RULES:
Keep text at least 35–50 px from portraits. Keep answer options separated from each other and from the checkmark. Keep the checkmark at least 25 px from the outer edge of the correct answer letters. Keep at least 35 px between independent text lines. Keep illustrations separate from sentence text. If containers are used, apply at least 40 px internal padding; preferably use no containers. No connected strokes, overlaps, tangent lines or ink bridges. The entire composition must end above Y=860. Leave Y=860–1080 completely empty pure white for subtitles.

STRICT NEGATIVE RULES:
No hands, drawing hands, pens, markers, arms holding tools, extra words, additional answer options, misspellings, pseudo-text, invented labels, extra characters, unapproved colors, touching checkmark and letters, overlapping text and figures, crowded layout, connected strokes, tangent lines, text touching borders, content in bottom 220px, off-white background, paper grain, grid, vignette, gradients, shadows, 3D effects, photorealism, cursive, calligraphy, serif or digital sans-serif typography.
```

**Optional negative prompt (English):**

```text
hand, drawing hand, pen, marker, arm holding tool, extra text, extra options, typo, misspelled words, pseudo-text, gibberish, extra people, unapproved colors, touching checkmark and text, touching elements, connected strokes, overlapping text and illustration, crowded layout, tangent lines, graphics in bottom 220px, content below Y=860, paper grain, texture, off-white background, grid, vignette, gradient, shadow, 3D, photorealism, cursive, calligraphy, serif, digital sans-serif, watermark, logo, frame
```

**CV / layout verification:** Question and portrait are clearly associated; `mother` and `sister` have identical size and visual weight; checkmark is separate from the correct word; formula is larger than example sentences; father and grandmother examples are easy to associate with their portraits; bottom 220 px blank.

---

## Final image acceptance checklist (apply to all five scenes)

- **Gate A — Style & Palette:** exact #FFFFFF background; only approved five colors; clean 2D flat monoline marker art.
- **Gate B — Text Accuracy:** every string matches the text inventory exactly; no missing, duplicated or invented text.
- **Gate C — Typography Uniformity:** the same natural hand-printed marker lettering personality is maintained throughout.
- **Gate D — Subtitle Safe Zone:** Y=860–1080 is entirely empty pure white.
- **Gate E — Isolated Ink Islands:** independent objects have clear white gutters; no ink bridges or touching contours.
- **Gate F — Zero-Contact Accents:** checkmarks, connectors and orange accents do not touch text or figures.
- **Gate G — Animation Readiness:** no baked-in hand or pen; clean contours suitable for CV segmentation.
- **Gate H — Text Role Consistency:** T0–T7 hierarchy is followed by size and approved color only; no bold, random scaling or computer-typeset font substitution.
