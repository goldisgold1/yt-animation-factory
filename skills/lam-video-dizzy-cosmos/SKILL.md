---
name: lam-video-dizzy-cosmos
description: Production Video & Pure-Code Physics Animation Engine Skill v1.0 for Dizzy Cosmos (@DizzyCosmos, niche/dizzy-cosmos). Built via /recreate-animation-style 100%-zoom forensic calibration against Carter Studios (8z1WR4b0hJY 1.22M views) & Mr Space Explainer (1.30M views). Enforces 100% pure-code Remotion 4.0 + Canvas 2D / Three.js r187 rendering @ 1920x1080 30fps (zero TikTok karaoke captions, zero AI slop art inside video body), GPU ANGLE local rendering (or auto-unassign Colab T4 NVENC 12M for 15-22 min episodes), >250Hz speech clarity + 192kHz oversampled -14 LUFS mastering, and 3-9 context-stripped blind checkers.
---

# Dựng Video Vật Lý & Vũ Trụ Thuần Code (`Dizzy Cosmos` — `/lam-video-dizzy-cosmos` v1.0)

> **Chuẩn đầu ra khóa cứng:** `1920×1080 @ 30fps`, `100%` thuần code (`Remotion 4.0 + Canvas 2D + Three.js r187`), `0%` ảnh AI tĩnh làm nền thân bài, **TẮT hoàn toàn phụ đề karaoke dưới đáy**, giọng đọc rõ tuyệt đối trên `250 Hz` & chuẩn âm lượng `-14.0 LUFS / <= -1.0 dBTP`.

Bắt buộc đọc trước khi dựng bất kỳ cảnh nào:
1. `../../niches/dizzy-cosmos/STYLE_SHEET.md` *(thông số pixel đo tại `100% zoom` từ `Carter Studios 8z1WR4b0hJY`)*
2. `../kich-ban-dizzy-cosmos/references/phong-cach-va-thumb.md` *(12 khuôn cảnh `tpl` tái sử dụng + luật 3 Thumbnail `320×180`)*
3. `../recreate-animation-style/SKILL.md` *(cổng kiểm màu + đen trắng + 100% zoom + giám khảo chấm mù)*
4. `../skill-brand-armor/SKILL.md` *(bản gốc dự án, bản quyền font/nhạc/SFX, dấu ấn riêng `Dizzy Cosmos` đạt `Originality == 5/5`)*

---

## 1. Kiến Trúc Phim Tài Liệu Khoa Học Thuần `@TheSpaceRaceYT` (CẤM TUYỆT ĐỐI TÁI CHẾ CODE CARTER 2D NEON CŨ!)
- **LUẬT CẤM VĨNH VIỄN (ZERO RECYCLING):** CẤM TUYỆT ĐỐI import, vá, bọc hay "nâng cấp" bất kỳ khuôn cảnh 2D nét neon phát sáng cũ nào từ `v3ArchetypesA.ts` / `v3ArchetypesB.ts` (ly cà phê nét vẽ, thang máy khung dây, đồng hồ neon, biểu đồ nét mỏng kiểu Carter). Khi dựng theo phong cách `@TheSpaceRaceYT`, PHẢI dựng **100% TỪ ĐẦU (`from scratch`)** trong thư mục sạch mới, khớp đúng tỷ lệ hình ảnh thật của `@TheSpaceRaceYT`:
  1. **~60% Phim 3D Toàn Màn Hình & Tư Liệu Khoa Học 4K Thật (Public Domain NASA SVS / JPL / ESA / NIST / LIGO):** Cảnh bay 3D thật quanh Trái Đất, Mặt Trăng, vệ tinh GPS, hai hố đen va chạm & sóng hấp dẫn từ `svs.gsfc.nasa.gov`, tư liệu tàu Apollo 15, phòng thí nghiệm đồng hồ nguyên tử NIST, đài quan sát LIGO, ảnh lịch sử gốc (Newton, Principia, Einstein).
  2. **~20% Cảnh 3D / Video Tả Thực Dựng Riêng (Blender 3D / Veo 3.1 Lite):** Dành riêng cho các đạo cụ NASA không quay sẵn (ly sứ rơi chậm, thang máy, bề mặt không-thời gian 3D uốn cong thật có chuyển động camera 3D, cặp đồng hồ nguyên tử lệch 33 cm) — TUYỆT ĐỐI KHÔNG thay bằng hình vẽ nét 2D.
  3. **~20% Đồ Họa Báo Chí Phẳng Chuẩn `@TheSpaceRaceYT` (Nền Navy Sâu `#000816`, KHÔNG Glow Neon):** Hình khối phẳng sắc nét, ảnh cắt ghép NASA thật, tem năm trắng lớn sắc cạnh (`1687`, `1971`, `2010`, `2015`), sơ đồ quỹ đạo nét đứt mảnh, và thẻ bài báo khoa học phóng to highlight (`Science`, `Physical Review Letters`).
- **Đối Chiếu Mù Bắt Buộc & Luật Xem Full Video 5 Vòng + 4K/1080p Master:** Mọi vòng nghiên cứu đối thủ và vòng kiểm duyệt đầu ra đều PHẢI xem video thật `.mp4` qua 5 vòng (1: Cảm giác/Medium thật, 2: Chuyển động/Camera/Cắt cảnh, 3: Soi ảnh tĩnh gốc **4K `3840x2160` nếu đối thủ có, tối thiểu `1080p`** + crop zoom 100% + đen trắng + 360px + `blender-asset-qa`, 4: Âm thanh/Nhạc/SFX, 5: Soi video ghép cạnh nhau `hstack` 1080p). Tuyệt đối không học từ 1 đoạn 15-30s lẻ: phải chia **100% thời lượng từ `0:00` tới giây cuối** thành từng chương `3 phút` trên >= 3 tập đối thủ rồi xem hết từng chương. Nếu mắt người xem thấy giống video sơ đồ 2D thay vì phim tài liệu 3D/tư liệu thật -> **FAIL NGAY LẬP TỨC**.
- **Quy Trình 4 Tầng Tài Sản 3D & Cloud Blender Khóa Chọn Colab Cycles GPU (`>= 9.0/10` Muted 3D Gate):** Luôn nạp `blender` (`EL4CTEO/blender-skills`) + `finn-x-blender-mcp` trước khi dựng cảnh 3D. **CẤM dùng WebGL rasterizer làm bản cuối cho cảnh 3D hành tinh/crater/tàu vũ trụ nếu thua bóng đổ raytrace của đối thủ!** (1) Tải dữ liệu DEM 16-bit thật (`NASA SVS #4720 ldem_16_uint.tif`, `LOLA South Pole DEM`), `.glb` Public Domain từ `NASA 3D Resources` & HDRI/PBR CC0 từ `Poly Haven` -> (2) Render **100% Blender Cycles GPU (`OptiX`, Adaptive Subdivision Microdisplacement, AgX, Motion Blur)** trên **Google Colab GPU** (chạy `blender-asset-qa` + duyệt 1 frame 1080p trước -> render full clip -> tự chạy `runtime.unassign()` ngay khi lưu lên Drive) -> (3) Mọi cảnh 3D PHẢI đậu **cổng chấm mù 3D tắt tiếng `>= 9.0/10` và cách đối thủ `<= 0.3` điểm** (quá 2 vòng không đạt bắt buộc nâng tầng engine/data, cấm vá lặp!). Ghi full nguồn vào `06-LICENSE-MANIFEST.json`.
- **`palette.ts` / `v3Core.ts` (Bảng Màu Đa Sắc Tương Phản Cao - Cấm 1 Màu Đơn Điệu):**
  - **2 Thế Giới Nền Khóa Cứng:** `#000000` (Không gian sâu / vật lý lý thuyết) & `#041022` (Nền Navy Editorial cho mốc lịch sử, biểu đồ & quy mô).
  - **5 Màu Nhấn Khóa Cứng:**
    1. **Solar Gold (`#FFD466`)**: ánh sáng, đồng hồ, tiêu đề trọng tâm
    2. **Electric Mint-Emerald (`#36F5C4`)**: không-thời gian, trường vật lý, sóng đối chiếu
    3. **Vivid Coral-Crimson (`#FF6A7D`)**: nghịch lý, độ trễ, va chạm, điểm nhấn cảnh báo
    4. **Luminous Violet-Amethyst (`#C490FF`)**: chiều ẩn, quỹ đạo lượng tử, so sánh đối lập
    5. **Pure Optical White (`#FFFFFF`)**: chữ chính, tem mốc năm lịch sử, trục tọa độ, vì sao
- **Luật Tốc Độ Chuyển Động, Chống Slide PowerPoint & Vòng Lặp Soi Lại `3 Loop` (`10-Point Parity Checklist`):**
  - **Cấm tuyệt đối giao bản nháp Loop 1 chưa soi lại & Cấm so mù chỉ 14 giây của 1 video lẻ!** Mọi cảnh tĩnh, Match Test và tập phim đều phải đối chiếu với **TOÀN BỘ KÊNH ĐỐI THỦ (25-29 video, chỉ số trung bình nhóm Hit `100K-1.2M`, ghép đúng vùng: Hook đọ Hook, Thân bài đọ Thân bài, Cao trào đọ Cao trào trên >= 4 video khác nhau)** qua **tối thiểu `3` vòng kiểm tra** trên **Bảng 10 Tiêu Chí Chuẩn Studio** (độ mảnh nét vẽ `1.2-1.8px`, tiêu đề gọn 2-5 chữ + peak sáng `#FFFFFF`/vàng rõ nét, `>= 3-4` họ màu sáng tương phản, đa dạng đạo cụ riêng cho từng ý không lặp phòng, tốc độ chuyển động & easing dứt khoát `0.25-0.40s`, `0` đè chữ `>= 28px`, tỷ lệ nền đen thoáng `88-92%`, chiều sâu 3D/hạt/kính lúp phóng đại, âm thanh ấm `-10 dB Mid/Sub` + rõ giọng `>250Hz` + SFX dứt khoát, và đấu mù thắng toàn kênh thị trường). Bất kỳ mục nào `< 8/10` thì tự sửa và lặp lại vòng soi trước khi trình Vincent!
  - **Cổng Kiểm Nhanh Toàn Tập Chuẩn PDF Bước 9 (Cấm Render Mù 5 Phút Tốn 40 Phút Chờ!):** Trước khi render full tập `14-22 phút`, bắt buộc qua 2 cổng nhanh: **(9A) Lưới 12 Ảnh Tĩnh Toàn Tập (~45s render)** đại diện đủ 12 dạng cảnh trải dài từ `0:00` tới phút cuối đặt cạnh đúng từng dạng cảnh của toàn kênh đối thủ (đậu 3 vòng soi mù `>= 8/10` + Vincent duyệt); **(9B) 1 Clip Liền Mạch `60 Giây` Mở Màn (`0:00-1:00`, chuẩn 30-90s của PDF, 5-6 lần chuyển cảnh liên tiếp đủ voice + nhạc ấm + SFX)** đậu Gate D v3.0 & soi mù toàn kênh rồi mới render full tập bằng GPU chunking / Colab T4!
  - **CẤM TUYỆT ĐỐI** bảng gạch đầu dòng cột phải kiểu PowerPoint (`drawSideBulletNotes`), **CẤM thanh bar dashboard to thô kiểu Excel**, **CẤM > 2 thẻ chương nền đen trống**, và **CẤM lặp cùng 1 khuôn cảnh 2 cảnh liền nhau**.
- **`primitives.ts`:** Các hàm vẽ tất định 100% theo biến `frame` (`mulberry32`, `carterCounterCurve`, `drawWarpStarStreaks`, `drawLogarithmicSpiralGalaxies`, `drawHorizontalAxis`, `drawPhotonBeam`, `drawMinimalistGoldClock`, `drawKineticText` khóa mép trái chống trượt chữ `0px`, `drawAnimatedStrikethrough`).
- **Quy tắc nguyên bản cho tập chính thức (`DC-01+`, sau khi Vince duyệt Match Test):**
  - Không bao giờ đăng hoặc tái sử dụng cảnh `DizzyProof` Match Test.
  - Mọi tập gốc (`DC-01` Gravity, `DC-02` Time, v.v.) mở rộng thêm các khuôn cảnh `Three.js` 3D (lưới không-thời gian uốn cong, hành tinh 3D, trường lượng tử 2.5D, biểu đồ thí nghiệm thật) + dấu ấn riêng `Dizzy` để luôn đạt **`Originality == 5/5`**.

---

## 2. Quy Trình Render GPU, Chống Đốt Colab CU & Mix Âm Thanh Chuẩn Broadcast
1. **Trình Biên Dịch Cảnh Khai Báo `timeline.json` + Render Phân Đoạn `2 Phút` (Chống Sập WebGL & Chống Cháy Quota Ở Quy Mô `60 Tập × 22 Phút/Tháng`):**
   - **Cấm code tay file `.tsx` khổng lồ `2.500 dòng` cho từng tập dài `20–30 phút`:** Từ Tập #2 → Tập #100, `85–90%` cảnh chạy qua **Declarative Scene Compiler** (`episode-timeline.json` ánh xạ `startWord..endWord` → `12–18` khuôn LEGO có tham số + kiểm tra tràn/đè chữ tự động); chỉ code `.tsx` mới cho `2–4` đạo cụ thiếu thật sự (`Asset Gap Diff`).
   - **Bắt buộc Render Chia Khúc `2 Phút` (`3.600 frame/chunk`):** Tuyệt đối không render liền 1 mạch `40.000+ frame` Three.js WebGL (tránh rò rỉ VRAM Chromium ở phút thứ 10+). Luôn truyền `--frames=0-3599`, `3600-7199`... rồi nối lossless bằng `ffmpeg -f concat -safe 0 -i chunks.txt -c copy`.
   - Bundle 1 lần: `npx remotion bundle src/index.ts --out-dir=out/bundle`
   - Xuất từng khúc & ghép MP4 `1080p 30fps`: `ffmpeg -y -framerate 30 -i element-%04d.png -i master_audio.wav -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 -shortest final.mp4`
   - **Cổng Kiểm Tự Động Toàn Tập Gate D v2.0 (`verify_episode_gates.py --competitor <mp4> --sheet-out <jpg>`):** BẮT BUỘC chạy mã kiểm tự động trên toàn bộ file master trước khi giao người duyệt (lỗi nào rớt là `EXIT 1 = FAIL`, cấm bàn giao):
     1. `1920x1080`, `H.264` chuẩn `yuv420p` (cấm `yuvj420p`), `AAC 48kHz`, `-14.0 +/- 0.8 LUFS`, `True Peak <= -1.0 dBTP`.
     2. Quét `1fps` toàn tập: `max_black <= 2s`, `max_freeze <= 4.5s`, nhịp chuyển động thân bài `median_1fps_diff >= 0.65` và nhịp hình phụ `<= 3.5s/beat` (đọ trực tiếp với file đối thủ `--competitor`).
     3. Kiểm độ ấm nhạc nền nghe rõ trên loa điện thoại giữa các câu thoại: `bed_mid_to_sub_db >= -18.0 dB` (cấm nền chỉ có sub-bass <120Hz nghe bị khô trên điện thoại!), `bed_p15_dbfs` nằm trong `[-46, -22] dBFS`, đồng thời giữ rõ giọng `>250Hz >= +18 dB`.
     4. Xuất ảnh đối chiếu 6 mốc thân bài (`14%..84%`) đặt cạnh đối thủ (`--sheet-out`) để soi mắt thật trước khi duyệt.
2. **Luật cứng khi cần dùng Google Colab GPU (chỉ dùng cho tập dài `15–25 phút` có nhiều cảnh 3D nặng):**
   - **BẮT BUỘC** chèn lệnh `from google.colab import runtime; runtime.unassign()` ở cuối cell cuối cùng (sau khi đã chép xong file zip ra Google Drive) HOẶC bấm **`Runtime → Disconnect and delete runtime`** ngay lập tức khi tải xong — tuyệt đối không để runtime treo đốt Compute Units (`CU`) của Vincent!
3. **Chuẩn âm thanh `> 250 Hz` & `-14.0 LUFS` (`192 kHz` Oversampled Limiter):**
   - Nhạc nền ambient vũ trụ (nếu có) phải thấp hơn giọng đọc **`>= 18 dB`** mỗi câu và **`>= 14 dB`** trong từng lát `0.05s` trên `250 Hz`.
   - Chuẩn hóa 1 lần duy nhất: `volume=<gain>dB,aresample=192000,alimiter=limit=0.82:level=false,aresample=48000`, đo lại `ebur128=peak=true` đảm bảo **`~ -14.0 LUFS`** và **`True Peak <= -1.0 dBTP`**, giữ thêm `1.2–1.5s` sau chữ cuối cùng kèm fade nhạc êm.

---

## 3. Cổng Kiểm Duyệt Bắt Buộc & Chống "Vibe-Coded AI Slop" Trước Khi Giao Vincent / Elle
- [ ] **Luật Thẩm Mỹ Tối Giản Chuẩn Điện Ảnh (`visual_anti_slop_audit.py == PASS` — CẤM 100% Rác AI / Dashboard UI):**
  1. **`0` dấu gạch ngang dài LLM (`—`, `\u2014`) hoặc (`–`, `\u2013`)** ở bất kỳ dòng chữ nào trên màn hình, tiêu đề, thumbnail, kịch bản hay `channel-os.json`. Luôn dùng dấu chấm, dấu phẩy hoặc tách 2 dòng độc lập.
  2. **`0` pill/watermark tự gắn tên kênh vào thân video** (cấm tuyệt đối kiểu `"DIZZY COSMOS · LEVEL 00 TO LEVEL 07..."` dưới đáy khung hình — không kênh 1M view nào của người thật làm vậy).
  3. **`0` hộp thẻ SaaS/HUD có viền (`roundRect` telemetry boxes / `[ZERO PULL]` badges):** Giống hệt `Carter Studios`, giữ **`90%` khoảng đen tuyền `#000000`** + chữ `Inter` thả nổi không khung viền.
  4. **`0` hiệu ứng gõ chữ cắt cụt giữa từ (`text.slice(0, count)` kiểu terminal ChatGPT):** Chữ xuất hiện mượt theo **từng cụm từ / từng chữ nguyên vẹn** khớp `words.json`.
  5. **`0` nhân vật tay chân xúc xích / que kem và `0` mảng nhiễu FBM loang lổ giả bản đồ Trái Đất:** Nhân vật quan sát phải là nét kiến trúc tối giản chuẩn tỷ lệ người thật (hoặc chỉ quay cận cảnh vật thể vật lý); Trái Đất 3D phải vẽ đúng hình dáng lục địa thật + đường kinh/vĩ tuyến sắc nét.
- [ ] **Cổng Chống Đè Chữ & Chống Mũi Tên Đâm Đạo Cụ (`layoutGuards.ts` + Safe-Zone `>= 28px`):** Tuyệt đối không đặt mũi tên/nhãn/chữ 2 dòng chạm hoặc nằm gần mép ngoài của đạo cụ xoay dưới **`28px`** (đã đo kiểm trực tiếp từ khung hình thật `Carter Studios`: `30px` đến `90px` khoảng thở sạch). Luôn tách cứng **Upper Text Safe Band** và **Lower Prop Safe Band** cách nhau `>= 80px`, và kiểm tra zoom `100%` mọi beat có mũi tên hoặc chữ 2 dòng trước khi giao.
- [ ] **Ảnh tĩnh `100% zoom` + `Màu & Đen Trắng`:** 0 chữ bị cắt nửa chữ, 0 chữ đè hình, 0 trượt mép trái khi chạy chữ, lề an toàn `>= 96px`.
- [ ] **Cổng Đấu Mù Trực Tiếp Với Thị Trường Thật (Anonymized Live-Market Lineup Audit — BẮT BUỘC ở Gate 1):**
  - Không bao giờ tự chấm nội bộ rồi kết luận đạt! Phải trộn **ẩn danh không gắn nhãn** (`Channel X / Y / Z` và bảng `9` thẻ YouTube Home Feed `320×180` tối màu không hiện số view) giữa bản render của mình với khung hình `0:00–0:36` & thumbnail thật của các video `1M+` view ngoài thị trường (`Carter Studios`, `Mr Space Explainer`, `Veritasium`, `Kurzgesagt`).
  - Giao cho subagent `research` độc lập (không hề biết thẻ/kênh nào là của mình) xếp hạng thẳng thắn về: **(a) Độ giống Studio người thật làm vs mùi AI/code rẻ tiền (`1–10`)**, **(b) Tỷ lệ dừng ngón tay bấm xem trên Home Feed**, **(c) Độ cuốn & rõ vật lý trong `36s` đầu**. Nếu bị phát hiện mùi AI slop hoặc thua xa đối thủ → bắt buộc sửa lại trước khi trình Vincent.
- [ ] **`ffprobe` & `ebur128` kiểm file cuối:** Đúng `1920×1080`, `30 fps`, `aac 48000 Hz`, `-14.0 ± 0.5 LUFS`, `<= -1.0 dBTP`, khung đầu sáng đẹp, đuôi không cụt.

---

## 4. Luật Living Style & Asset Studio (4-Tier Top 1% Studio Architecture)
- **Tuyệt đối không hỏi hay mô tả visual bằng chữ xuông.** Mọi quyết định về phong cách, màu, nhân vật/mascot, đạo cụ lẻ hay khuôn cảnh đều quản lý trực quan qua **1 Living Studio Artifact duy nhất** đồng bộ với file nguồn sự thật `../../niches/dizzy-cosmos/studio-bible.json` (và bản lưu repo `../../niches/dizzy-cosmos/STYLE_STUDIO.html`).
- **Cấu trúc 4 tầng chuẩn Studio Top 1% (Kurzgesagt / 3Blue1Brown / Fern / Pixar):**
  1. **Tier 1 — Design Tokens (`channel-os.json` / `studio-bible.json`):** Màu, glow, nét vẽ, font, âm thanh ở 1 chỗ duy nhất — đổi 1 lần, toàn bộ asset tự cập nhật.
  2. **Tier 2 — Just-In-Time Compounding Asset Vault, On-The-Fly Forge & Cổng Audit Asset 5 Trục (100% Real `1080p` Engine Renders — CẤM Fake Clipart!):** Tuyệt đối không đưa hình vẽ nháp HTML `<canvas>` vào Asset Vault. Mọi thẻ asset phải hiển thị **ảnh render `1920×1080` thật** từ code `ThreeHeroAssets.tsx` / `OpticalHeroAssets.tsx` đặt cạnh khung hình thật của đối thủ; asset chưa code để trung thực là `QUEUED`. **Cơ chế tự nhận biết & sinh asset mới (`Asset Gap Diff`):** Ngay sau khi `03-HINH` viết xong, đối chiếu từng beat kịch bản với kho `BUILT` trong `channel-os.json` — beat nào có sẵn thì `REUSE ($0)`, beat nào thiếu hình giải thích đúng vật lý thì tự bật subagent `Asset-Builder` (trần `3–5` asset mới/tập sau Tập #1). **Cổng Audit Asset 5 Trục Bắt Buộc (chấm mù trước khi nhập Kho):** Mỗi asset `1080p` mới sinh ra phải qua giám khảo chấm mù đặt cạnh frame outlier thật trên **5 trục**: `(1) Hợp gu thị trường & điểm Virality/Scroll-stop >= 4.0`, `(2) Khớp nhận diện Brand & bảng màu khóa >= 4.0`, `(3) Độ nguyên bản Originality == 5.0 (cấm cảm giác clone rẻ)`, `(4) Giải thích đúng vật lý/dữ kiện >= 4.5`, `(5) Độ nét 100% zoom >= 4.0` — rớt bất kỳ trục nào phải đúc lại, chỉ asset ĐẬU mới được ghi điểm vào `channel-os.json` và đẩy lên Artifact live.
  3. **Tier 3 — Bài Stress Test Sống `35 Giây` Kịch Bản Gốc (Bắt Buộc Trong Cổng Duyệt #1):** Trước khi render bất kỳ tập đầy đủ `14–22 phút` nào, **bắt buộc** ghép `3–4` asset 3D/Optical chủ lực **chuyển động thật `30fps`** theo đúng **`0:00–0:35` kịch bản gốc Tập #1 + giọng đọc thật + SFX (`>250Hz / -14 LUFS`)** để kiểm chứng đồng thời: khớp vật lý từng chữ, chuyển cảnh 3D/2D mượt, tốc độ render cục bộ, và `3` Giám khảo mù (`Originality == 5/5`) — dừng xin duyệt Vincent ở **Cổng #1**.
  4. **Tier 4 — Living Channel OS Artifact (`$0 → $20K` Cockpit):** MỖI KHI chỉnh style, thêm/sửa asset, hoàn tất Cross-Niche Study hay Stress Test `35s`, **BẮT BUỘC** cập nhật `channel-os.json`, cập nhật **trực tiếp file Artifact đang mở** (`DizzyCosmos-LEGO-Visual-Builder.html` kèm `ArtifactMetadata`) và chép đồng bộ sang `niches/dizzy-cosmos/STYLE_STUDIO.html`.
