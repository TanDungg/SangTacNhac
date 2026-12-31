# Hướng Dẫn Sản Xuất 8 Clip Veo 3 (`15s`/clip · Cắt nhanh `1.5s–2.5s`/shot) — *Nắng Hạ Bảy Phần Đường*

- **Audio Master (Bản 2):** [Nang_Ha_Bay_Phan_Duong_Namm.mp3](file:///d:/YouTube-Studio/SangTacNhac/01_Dang_Lam/nang_ha_bay_phan_duong/Nang_Ha_Bay_Phan_Duong_Namm.mp3) (`176.16s` / `02:56`, nhịp nhanh **`~152 BPM`** — mỗi câu hát dài **`2.7s–3.5s`**)
- **Kho ảnh tham chiếu đã chốt:** [veo3_refs](file:///d:/YouTube-Studio/SangTacNhac/01_Dang_Lam/nang_ha_bay_phan_duong/veo3_refs)
  - `ref_female_campus_cn.png` (Nữ chính học đường Trung Quốc)
  - `ref_male_campus_cn.png` (Nam chính học đường Trung Quốc)
  - `ref_prop_peach_tea.png` (Đạo cụ ly trà đào 7 phần đường)
  - `sample_couple_campus_cn.png` (Khung cảnh mẫu sân trường & xe đạp)
- **Thư mục lưu clip sau khi tạo:** [veo3_clips](file:///d:/YouTube-Studio/SangTacNhac/01_Dang_Lam/nang_ha_bay_phan_duong/veo3_clips) (`clip01.mp4` → `clip08.mp4`)

---

## 1. Cài Đặt Chung & Bản Đồ Mốc Giây Thật *(Đo trực tiếp từ Bản 2)*

- **Tỷ lệ khung hình:** **`16:9`** *(khóa nhân vật giữa khung an toàn `9:16` → 1 lần tạo dựng cả YouTube `16:9` lẫn TikTok `9:16`)*.
- **Thời lượng mỗi lần tạo:** **`15s`** (`60 credits`/clip → tổng **8 clip = `480 credits`**).
- **Nhịp cắt mới:** **6–7 shot nhanh mỗi clip `15s` (`1.5s–2.5s`/shot)** khớp đúng tốc độ câu hát & beat, **chạy nguyên tốc độ gốc `1.0x`** (không kéo giãn dài gây khựng hình).
- **Chế độ:** **Ingredients / Reference to Video** — chỉ nạp đúng **2–3 ảnh** ghi ở từng clip.
- **Mẹo tiết kiệm Credit:** Chạy thử **`clip01.mp4`** và **`clip02.mp4`** trước để kiểm tra độ khớp mặt, đồng phục và tốc độ chuyển shot rồi mới chạy tiếp `clip03` → `clip08`.

| Mốc giây thật (Bản 2) | Đoạn nhạc | Nguồn hình (`1.0x` gốc) | Thời lượng |
| :--- | :--- | :--- | :--- |
| `0:00.0 – 0:07.0` | Vocal chop `"Da-da-da"` mở màn | **4 flash-cut teaser** (`~1.75s`/shot) từ `clip04/05/07` | `7.0s` |
| `0:07.0 – 0:22.0` | Intro drop + `"Give me that sweet summer glow"` | **`clip01.mp4`** (7 shot nhanh) | `15.0s` *(khít 100%)* |
| `0:22.0 – 0:34.6` | Verse 1 (*"Nắng sớm khẽ rơi..."*) | **`clip02.mp4`** (6 shot nhanh) | `12.6s` *(dư `2.4s`)* |
| `0:34.6 – 0:48.8` | Pre-Chorus + `"Hey! Hey!"` (`0:47.9`) | **`clip03.mp4`** (7 shot nhanh) | `14.2s` *(dư `0.8s`)* |
| `0:48.8 – 1:01.4` | Chorus 1 (*"Mở ra mùa hè..."*) | **`clip04.mp4`** (7 shot nhanh) | `12.6s` *(dư `2.4s`)* |
| `1:01.4 – 1:18.1` | Post-Chorus (*"Chạy về phía mặt trời..."*) | **`clip05.mp4`** (7 shot) + `1.7s` shot dư `clip04` | `16.7s` |
| `1:18.1 – 1:33.1` | Verse 2 + Break (*"Một, hai, ba!"*) | **`clip06.mp4`** (7 shot nhanh) | `15.0s` *(khít 100%)* |
| `1:33.1 – 1:45.6` | Chorus 2 (*"Mở ra mùa hè..."*) | **`clip07.mp4`** (7 shot nhanh) | `12.5s` *(dư `2.5s`)* |
| `1:45.6 – 2:01.8` | Final Chorus (*"Giữ mãi khoảnh khắc..."*) | **`clip08.mp4`** (6 shot) + `1.2s` shot dư `clip07` | `16.2s` |
| `2:01.8 – 2:15.3` | **Solo Guitar + Synth Drop** | Montage cắt nhanh `1.5s`/shot từ `clip01–07` | `13.5s` |
| `2:15.3 – 2:41.7` | **Chorus 3 & Chorus 4** | Xen kẽ nhanh góc máy `clip04` + `clip05` + `clip07` | `26.4s` |
| `2:41.7 – 2:56.2` | **Outro (`Da-da-da` → `"Sweet summer glow"`)** | Hoàng hôn từ `clip08` + các shot cười đẹp nhất | `14.5s` |

---

## 2. Trọn Bộ 8 Prompt Multi-Shot Nhịp Nhanh (`clip01` → `clip08`)

### Clip 01 — Intro (`0:07.0–0:22.0`, 7 shot nhanh) · Lưu thành `clip01.mp4`
- **Ảnh nạp vào Ingredients (3 ảnh):** `ref_female_campus_cn.png` + `ref_male_campus_cn.png` + `sample_couple_campus_cn.png`
- **Khớp nhạc:** Beat Intro bùng sáng → `"Give me that sweet summer glow"` (`0:16–0:22`).

```text
Fast-paced upbeat 152 BPM music video editing, snappy energetic cuts every 1.5 to 2.5 seconds, zero slow lingering static shots. Raw live-action 35mm Mainland Chinese high school youth drama cinematography, Kodak Portra 400 natural film grain, warm golden summer sunlight, zero AI plastic gloss, authentic unretouched human skin texture. Keep exact faces and matching unbranded uniforms from the reference images: the 18-year-old Chinese girl in a high ponytail with light-blue scrunchie, white short-sleeve cotton polo shirt with thin sky-blue and navy double-stripe collar trim, navy pleated skirt, white ankle socks, white canvas sneakers, cream canvas tote; the 18-year-old Chinese boy in the matching white polo shirt with thin sky-blue and navy double-stripe collar trim, loose navy sporty xiaofu track trousers with white side stripes, white canvas sneakers, vintage unbranded silver-and-black 35mm film camera on a thin black crossbody strap. Keep main subjects centered within the middle vertical 9:16 safe area.
[0-2s] Bright golden morning sun burst flashing through a classroom corridor window, dust motes sparkling in warm rays.
[2-4s] Crisp medium shot of the girl throwing the window open to catch the summer breeze, smiling brightly as stray hairs glow.
[4-6s] Energetic tracking shot of her briskly jogging down the cream-and-terracotta open-air school corridor, ponytail bouncing to the beat.
[6-8s] Low snappy shot of her white canvas sneakers bounding lightly down sunlit concrete stairs.
[8-10s] Quick medium shot of her leaning over the corridor railing, eyes lighting up as she spots someone in the courtyard below.
[10-12.5s] Sunlit angle down in the courtyard beside whitewashed camphor tree trunks: the boy leaning by his dark bicycle looks up and smiles warmly.
[12.5-15s] Bright joyful close-up of the girl waving excitedly down from the corridor with a radiant summer smile and sun flare behind her.
No dialogue, no talking, no lip movement, closed-mouth natural smiles only, no text, no subtitles, no logos, no school badges, no watermarks, no split screens, full-bleed edge-to-edge widescreen frame, no film border, no sprocket holes.
```

---

### Clip 02 — Verse 1 (`0:22.0–0:34.6`, 6 shot nhanh) · Lưu thành `clip02.mp4`
- **Ảnh nạp vào Ingredients (3 ảnh):** `ref_female_campus_cn.png` + `ref_male_campus_cn.png` + `ref_prop_peach_tea.png`
- **Khớp lyric từng dòng:**
  - `0:22.0–0:26.0`: *"Nắng sớm khẽ rơi qua tán lá màu xanh"*
  - `0:26.0–0:29.0`: *"Gió mát ghé ngang mang theo nụ cười anh"*
  - `0:29.0–0:31.6`: *"Ly trà đào thơm pha đúng bảy phần đường"*
  - `0:31.6–0:34.6`: *"Ngọt vừa đủ thôi mà tim đã vấn vương"*

```text
Fast-paced upbeat 152 BPM music video editing, snappy energetic cuts every 1.5 to 2.5 seconds, zero slow lingering static shots. Raw live-action 35mm Mainland Chinese high school youth drama cinematography, Kodak Portra 400 natural film grain, warm golden summer sunlight, zero AI plastic gloss, authentic unretouched human skin texture. Keep exact faces and matching unbranded uniforms from the reference images: the 18-year-old Chinese girl (high ponytail, light-blue scrunchie, white polo with thin sky-blue and navy double-stripe collar trim, navy pleated skirt, white canvas sneakers); the 18-year-old Chinese boy (matching white polo with thin sky-blue and navy double-stripe collar trim, navy xiaofu track trousers with white side stripes, vintage unbranded silver-and-black 35mm film camera on black strap); and the exact unbranded clear iced peach tea cup from the prop reference (clear flat lid, pastel-peach straw, translucent amber-peach tea, ice cubes, fresh peach slices, one mint leaf, cold condensation, zero text or logos). Keep main subjects centered within the middle vertical 9:16 safe area.
[0-2.5s] Crisp sunlight flashing playfully through lush green camphor leaves above traditional whitewashed tree trunks on campus.
[2.5-5s] Breezy medium close-up of the boy beside his dark bicycle as wind brushes his black hair and he smiles warmly toward her.
[5-7s] Snappy sunlit macro close-up of the boy's hand passing the sparkling cold unbranded iced peach tea cup to the girl's hands, condensation glistening.
[7-9.5s] Cheerful close-up of the girl taking a sweet happy sip through the pastel-peach straw with sparkling bright eyes.
[9.5-12s] Quick candid shot of her lowering the cup and glancing shyly sideways at him with rosy cheeks and a fluttering gentle smile.
[12-15s] Upbeat medium shot of both starting to walk side by side smiling under sunlit campus trees.
No dialogue, no talking, no lip movement, closed-mouth gentle smiles only, no text, no subtitles, no logos, no branding on cup, no watermarks, no split screens, full-bleed edge-to-edge widescreen frame, no film border, no sprocket holes.
```

---

### Clip 03 — Pre-Chorus (`0:34.6–0:48.8`, 7 shot nhanh) · Lưu thành `clip03.mp4`
- **Ảnh nạp vào Ingredients (3 ảnh):** `ref_female_campus_cn.png` + `ref_male_campus_cn.png` + `sample_couple_campus_cn.png`
- **Khớp lyric từng dòng:**
  - `0:34.6–0:37.6`: *"Từng nhịp chân đi ngang con phố rực vàng"*
  - `0:37.6–0:40.9`: *"Nhìn sang bên anh nghe tim khẽ rộn ràng"*
  - `0:40.9–0:44.3`: *"Đếm một hai ba ta bỏ hết âu lo"*
  - `0:44.3–0:47.9`: *"Để mùa hè này thật rực rỡ tự do"*
  - `0:47.9–0:48.8`: **`"Hey! Hey!"`** *(nhảy tung bùng nổ!)*

```text
Fast-paced upbeat 152 BPM music video editing, snappy energetic cuts every 1.5 to 2.5 seconds, zero slow lingering static shots. Raw live-action 35mm Mainland Chinese high school youth drama cinematography, Kodak Portra 400 natural film grain, vibrant golden late-afternoon summer sunlight, zero AI plastic gloss, authentic unretouched human skin texture. Keep exact faces and matching unbranded uniforms from the reference images: the 18-year-old Chinese girl (high ponytail, light-blue scrunchie, white polo with thin sky-blue and navy double-stripe collar trim, navy pleated skirt, white ankle socks, white canvas sneakers, cream canvas tote); the 18-year-old Chinese boy (matching white polo with thin sky-blue and navy double-stripe collar trim, navy xiaofu track trousers with white side stripes, white canvas sneakers, vintage unbranded silver-and-black 35mm film camera on black strap). Keep main subjects centered within the middle vertical 9:16 safe area.
[0-2.5s] Rhythmic low-angle tracking shot of two pairs of worn-in white canvas sneakers striding rapidly side by side along the sunlit path beside the red rubber running track.
[2.5-5s] Quick waist-up shot of the girl glancing up sideways at the boy with sparkling excited eyes and a bright grin.
[5-7.5s] Snappy reverse close-up of the boy catching her glance and laughing warmly as wind sweeps his hair.
[7.5-9.5s] Energy surge: both burst into a cheerful playful run straight down the red rubber athletic running track with white lanes.
[9.5-11.5s] Fast side-tracking sprint shot with ponytail, skirt, and cream tote bouncing energetically, cream-and-terracotta teaching building rushing behind.
[11.5-13.5s] Carefree joyful stride spinning slightly with arms wide open shedding worries in bright afternoon sun.
[13.5-15s] Explosive synchronized jump throwing both arms high toward the bright sky, laughing freely in sunlit hair rim-light.
No dialogue, no talking, no lip movement, natural joyful laughter and smiles only, no text, no subtitles, no logos, no school badges, no watermarks, no split screens, full-bleed edge-to-edge widescreen frame, no film border, no sprocket holes.
```

---

### Clip 04 — Chorus 1 (`0:48.8–1:01.4`, 7 shot nhanh) · Lưu thành `clip04.mp4`
- **Ảnh nạp vào Ingredients (2 ảnh):** `ref_female_campus_cn.png` + `ref_male_campus_cn.png`
- **Khớp lyric từng dòng:**
  - `0:48.8–0:51.8`: *"Mở ra mùa hè ngọt đúng bảy phần đường"*
  - `0:51.8–0:55.1`: *"Nắng lên lung linh soi ánh mắt thật thương"*
  - `0:55.1–0:58.8`: *"Nắm tay nhau chạy ra phía biển bao la"*
  - `0:58.8–1:01.4`: *"Hát vang khúc ca thanh xuân chẳng nhạt nhòa"*

```text
Fast-paced upbeat 152 BPM music video editing, snappy energetic cuts every 1.5 to 2.5 seconds, zero slow lingering static shots. Raw live-action 35mm Mainland Chinese youth summer romance drama cinematography, Kodak Portra 400 natural film grain, radiant glowing golden-blue summer sunlight, zero AI plastic gloss, authentic unretouched human skin texture. Keep exact faces and matching unbranded uniforms from the reference images (after-school seaside trip in the same Chinese summer high school uniforms): the 18-year-old Chinese girl (high ponytail, light-blue scrunchie, white polo with thin sky-blue and navy double-stripe collar trim, navy pleated skirt, white ankle socks, white canvas sneakers); the 18-year-old Chinese boy (matching white polo with thin sky-blue and navy double-stripe collar trim, navy xiaofu track trousers with white side stripes, white canvas sneakers, vintage unbranded silver-and-black 35mm film camera strapped across chest). Keep main subjects centered within the middle vertical 9:16 safe area.
[0-2.2s] Bursting hand-in-hand out from a sunlit coastal walkway directly toward a glittering turquoise ocean under towering white clouds.
[2.2-4.4s] Radiant backlit close-up of the girl beaming brightly as sea breeze lifts her wispy bangs and golden sun glints.
[4.4-6.6s] Fast sweeping shot skimming over sparkling turquoise ocean waves dazzling in bright afternoon sunlight.
[6.6-8.8s] Dynamic tracking shot of the couple holding hands tightly sprinting joyfully together along the sunlit shoreline.
[8.8-11s] Whip-smooth energetic circular gimbal shot spinning around them laughing as the girl twirls with skirt and ponytail flaring.
[11-13s] Wide joyful shot of both throwing their arms wide facing the boundless bright sea and sky.
[13-15s] Vibrant happy close-up of both faces glowing warmly together against shimmering ocean bokeh.
No dialogue, no talking, no lip movement, natural joyful laughter and smiles only, no text, no subtitles, no logos, no watermarks, no split screens, full-bleed edge-to-edge widescreen frame, no film border, no sprocket holes.
```

---

### Clip 05 — Post-Chorus (`1:01.4–1:18.1`, 7 shot nhanh + `1.7s` dư từ `clip04`) · Lưu thành `clip05.mp4`
- **Ảnh nạp vào Ingredients (3 ảnh):** `ref_female_campus_cn.png` + `ref_male_campus_cn.png` + `ref_prop_peach_tea.png`
- **Khớp lyric:** *"Mở ra mùa hè, chạy về phía mặt trời! / Give me that sweet summer glow!"*

```text
Fast-paced upbeat 152 BPM music video editing, snappy energetic cuts every 1.5 to 2.5 seconds, zero slow lingering static shots. Raw live-action 35mm Mainland Chinese youth summer romance drama cinematography, Kodak Portra 400 natural film grain, luminous bright afternoon sunlight with crisp optical flare, zero AI plastic gloss, authentic unretouched human skin texture. Keep exact faces and matching unbranded uniforms from the reference images: the 18-year-old Chinese girl (high ponytail, light-blue scrunchie, white polo with thin sky-blue and navy double-stripe collar trim, navy pleated skirt, white canvas sneakers); the 18-year-old Chinese boy (matching white polo with thin sky-blue and navy double-stripe collar trim, navy xiaofu track trousers with white side stripes, white canvas sneakers, vintage unbranded silver-and-black 35mm film camera on black strap); and the exact unbranded clear iced peach tea cup prop (pastel-peach straw, amber-peach tea, ice cubes, peach slices, mint leaf, cold condensation, zero text or logos). Keep main subjects centered within the middle vertical 9:16 safe area.
[0-2s] Energetic backlit tracking shot running straight toward the blazing afternoon summer sun along the seaside boardwalk.
[2-4s] Punchy upward close-up clinking two cold sparkling unbranded iced peach tea cups together in toast against vivid blue sky and white clouds.
[4-6.5s] Playful rhythmic side shot skipping happily in sync along the sunlit coastal stone railing.
[6.5-8.5s] Crisp close-up of the girl spinning joyfully, ponytail and light-blue scrunchie whipping through golden sunbeams.
[8.5-10.5s] Snappy shot of the boy quickly lifting his vintage film camera snapping a candid photo with a wide smile.
[10.5-12.5s] Kinetic foreground pass as both dash cheerfully past the lens laughing in bright sea wind.
[12.5-15s] Radiant over-the-shoulder close-up of her turning directly toward camera with a dazzling carefree summer smile while he laughs right beside her.
No dialogue, no talking, no lip movement, natural joyful laughter and smiles only, no text, no subtitles, no logos, no branding on cups, no watermarks, no split screens, full-bleed edge-to-edge widescreen frame, no film border, no sprocket holes.
```

---

### Clip 06 — Verse 2 + Break (`1:18.1–1:33.1`, 7 shot nhanh) · Lưu thành `clip06.mp4`
- **Ảnh nạp vào Ingredients (2 ảnh):** `ref_female_campus_cn.png` + `ref_male_campus_cn.png`
- **Khớp lyric từng dòng:**
  - `1:18.1–1:21.2`: *"Cầm chiếc máy ảnh ta lưu giữ từng giây"*
  - `1:21.2–1:24.4`: *"Góc phố ngập nắng hai ta chẳng rời tay"*
  - `1:24.4–1:27.4`: *"Vài câu trêu đùa mà má bỗng ửng hồng"*
  - `1:27.4–1:30.4`: *"Cả bầu trời xanh thu hết vào trong lòng"*
  - `1:30.4–1:33.1`: *"Một, hai, ba — nhảy lên cùng nắng hạ!"*

```text
Fast-paced upbeat 152 BPM music video editing, snappy energetic cuts every 1.5 to 2.5 seconds, zero slow lingering static shots. Raw live-action 35mm Mainland Chinese youth summer romance drama cinematography, Kodak Portra 400 natural film grain, warm dappled afternoon sunlight, zero AI plastic gloss, authentic unretouched human skin texture. Keep exact faces and matching unbranded uniforms from the reference images: the 18-year-old Chinese girl (high ponytail, light-blue scrunchie, white polo with thin sky-blue and navy double-stripe collar trim, navy pleated skirt, white ankle socks, white canvas sneakers, cream canvas tote); the 18-year-old Chinese boy (matching white polo with thin sky-blue and navy double-stripe collar trim, navy xiaofu track trousers with white side stripes, white canvas sneakers, vintage unbranded silver-and-black 35mm film camera on black strap). Keep main subjects centered within the middle vertical 9:16 safe area.
[0-2.5s] Candid medium shot on a sunlit tree-lined Chinese street: boy raises his vintage unbranded silver-and-black 35mm film camera to his eye snapping photos fast.
[2.5-4.5s] Playful bright shot of the girl striking a cute peace-sign smile beneath dappled green tree shadows.
[4.5-7s] Brisk rear-to-front tracking shot walking tightly hand-in-hand down the warm golden sunlit pavement.
[7-9s] Quick close-up of their interlocked hands swinging rhythmically together in sunlit bokeh.
[9-11s] Sweet teasing close-up: he playfully nudges her tote strap smiling warmly; she turns flustered with naturally blushing cheeks and shy happy laughter.
[11-12.8s] Uplifting rapid tilt-up shot gazing together into a vivid deep-blue summer sky packed with bright white clouds.
[12.8-15s] Dynamic low-angle wide shot: both leap high into the air together in a huge joyful synchronized summer jump against the blue sky.
No dialogue, no talking, no lip movement, natural joyful laughter and smiles only, no text, no subtitles, no logos, no signboards with readable words, no watermarks, no split screens, full-bleed edge-to-edge widescreen frame, no film border, no sprocket holes.
```

---

### Clip 07 — Chorus 2 (`1:33.1–1:45.6` + kho cảnh cắt Solo Guitar & Chorus 3–4, 7 shot nhanh) · Lưu thành `clip07.mp4`
- **Ảnh nạp vào Ingredients (3 ảnh):** `ref_female_campus_cn.png` + `ref_male_campus_cn.png` + `sample_couple_campus_cn.png`

```text
Fast-paced upbeat 152 BPM music video editing, snappy energetic cuts every 1.5 to 2.5 seconds, zero slow lingering static shots. Raw live-action 35mm Mainland Chinese youth summer romance drama cinematography, Kodak Portra 400 natural film grain, vibrant golden late-afternoon summer sunlight, zero AI plastic gloss, authentic unretouched human skin texture. Keep exact faces and matching unbranded uniforms from the reference images: the 18-year-old Chinese girl (high ponytail, light-blue scrunchie, white polo with thin sky-blue and navy double-stripe collar trim, navy pleated skirt, white ankle socks, white canvas sneakers); the 18-year-old Chinese boy (matching white polo with thin sky-blue and navy double-stripe collar trim, navy xiaofu track trousers with white side stripes, white canvas sneakers, vintage unbranded silver-and-black 35mm film camera strapped across chest). Keep main subjects centered within the middle vertical 9:16 safe area.
[0-2.2s] Sweeping high-energy tracking shot down a sunlit coastal lane: boy pedals the dark student bicycle fast while the girl sits sideways happily on the rear rack holding his waist.
[2.2-4.4s] Glowing backlit close-up of her beaming face, high ponytail and light-blue scrunchie streaming dynamically in the wind.
[4.4-6.6s] Low snappy wheel-level shot of spinning bicycle spokes flashing through bright golden leaf shadows on asphalt.
[6.6-8.8s] Dynamic playful beach shot kicking and splashing sparkling shallow turquoise seawater together laughing freely.
[8.8-11s] Crisp sunlit close-up of glittering water droplets bursting upward mid-air between them.
[11-13s] Energetic playful chase along the bright sunlit sandy shoreline with sea spray glittering behind.
[13-15s] Sweeping celebratory wide shot arms raised high under massive sunlit white summer cumulus clouds and bright ocean.
No dialogue, no talking, no lip movement, natural joyful laughter and smiles only, no text, no subtitles, no logos, no watermarks, no split screens, full-bleed edge-to-edge widescreen frame, no film border, no sprocket holes.
```

---

### Clip 08 — Final Chorus (`1:45.6–2:01.8` & Outro `2:41.7–2:56.2`, 6 shot nhanh) · Lưu thành `clip08.mp4`
- **Ảnh nạp vào Ingredients (2 ảnh):** `ref_female_campus_cn.png` + `ref_male_campus_cn.png`
- **Khớp lyric từng dòng:**
  - `1:45.6–1:48.8`: *"Giữ mãi khoảnh khắc rực rỡ giữa trời mây"*
  - `1:48.8–1:52.0`: *"Bảy phần ngọt ngào cùng ba phần ngất ngây"*
  - `1:52.0–1:55.5`: *"Dù mai năm tháng có trôi thật vội vàng"*
  - `1:55.5–2:01.8`: *"Mùa hè bên anh vẫn mãi thật dịu dàng"*

```text
Fast-paced upbeat 152 BPM music video editing, snappy energetic cuts every 2 to 2.5 seconds blending uplifting motion with warm golden sunset emotion, zero static frozen frames. Raw live-action 35mm Mainland Chinese youth summer romance drama cinematography, Kodak Portra 400 natural film grain, glowing golden-amber sunset with pastel peach clouds and delicate optical flare, zero AI plastic gloss, authentic unretouched human skin texture. Keep exact faces and matching unbranded uniforms from the reference images: the 18-year-old Chinese girl (high ponytail, light-blue scrunchie, white polo with thin sky-blue and navy double-stripe collar trim, navy pleated skirt, white ankle socks, white canvas sneakers); the 18-year-old Chinese boy (matching white polo with thin sky-blue and navy double-stripe collar trim, navy xiaofu track trousers with white side stripes, white canvas sneakers, vintage unbranded silver-and-black 35mm film camera on black strap). Keep main subjects centered within the middle vertical 9:16 safe area.
[0-2.2s] Vibrant golden-amber sunset breaking across a glittering ocean beneath sweeping pastel pink and peach clouds.
[2.2-4.5s] Energetic golden-hour light jog together along the coastal stone railing outlined in glowing sunset rim-light.
[4.5-7s] Quick joyful stop side by side shoulders touching, wind lifting hair as both gaze out across the glowing golden horizon.
[7-9.5s] Warm candid shot of the boy snapping one final golden sunset photo as she turns with a radiant spontaneous smile.
[9.5-12s] Tender sunlit close-up of the couple turning to each other exchanging a warm lasting closed-mouth smile through soft sunset flare.
[12-15s] Iconic final lingering candid shot: the girl glances back over her shoulder directly toward the camera with an unforgettable glowing summer smile to close the music video.
No dialogue, no talking, no lip movement, closed-mouth tender smiles only, no text, no subtitles, no logos, no watermarks, no split screens, full-bleed edge-to-edge widescreen frame, no film border, no sprocket holes.
```

---

## 3. Quy Trình Tiếp Theo

1. **Chạy thử `clip01.mp4` và `clip02.mp4`** trên Veo 3 (`16:9` · `15s` · chế độ **Ingredients**) → kiểm tra nhịp cắt nhanh & độ khớp mặt/đồng phục rồi chạy tiếp `clip03` → `clip08`.
2. **Lưu đúng tên** vào [veo3_clips](file:///d:/YouTube-Studio/SangTacNhac/01_Dang_Lam/nang_ha_bay_phan_duong/veo3_clips) (`clip01.mp4` → `clip08.mp4`).
3. **Báo lại *"Đã có 8 clip"*:** Mình sẽ tắt tiếng gốc Veo 3, cắt khớp chính xác từng beat trống & từng câu lyric của **Bản 2** ở tốc độ `1.0x`, đốt phụ đề karaoke phông **Anton** + sóng nhạc LED 40 cột + tiêu đề 2 dòng chuẩn **Nấmm Music**, chuẩn hóa **`-15.0 LUFS`**, và xuất cả **YouTube `16:9`** lẫn **TikTok `9:16`** + Thumbnail.
