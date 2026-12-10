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

## 1. Kiến Trúc Engine Thuần Code (`../../studio/src/dizzy_cosmos_3d/`)
- **`palette.ts`:** Kho màu khóa cứng duy nhất (`#000000` nền đen vũ trụ, `#3DE8FE` / `#8EEBF8` Cyan lượng tử, `#F4CE5E` / `#F5DA9A` Vàng đồng hồ + glow hổ phách `rgb(248,172,0)`, `#EEF3F7` Trắng khoa học, `#D86C86` / `#FFC6D3` Đỏ san hô gạch chéo hiểu lầm, dải sao băng bạc lạnh `ice-silver`, thiên hà xoắn ốc logarit xanh thép/chàm nền sâu).
- **`primitives.ts`:** Các hàm vẽ tất định 100% theo biến `frame` (`mulberry32`, `carterCounterCurve`, `drawWarpStarStreaks`, `drawLogarithmicSpiralGalaxies`, `drawHorizontalAxis`, `drawPhotonBeam`, `drawMinimalistGoldClock`, `drawKineticText` khóa mép trái chống trượt chữ `0px`, `drawAnimatedStrikethrough`).
- **Quy tắc nguyên bản cho tập chính thức (`DC-01+`, sau khi Vince duyệt Match Test):**
  - Không bao giờ đăng hoặc tái sử dụng cảnh `DizzyProof` Match Test.
  - Mọi tập gốc (`DC-01` Gravity, `DC-02` Fire, v.v.) mở rộng thêm các khuôn cảnh `Three.js` 3D (lưới không-thời gian uốn cong, hành tinh 3D, trường lượng tử 2.5D, biểu đồ thí nghiệm thật) + dấu ấn riêng `Dizzy` để luôn đạt **`Originality == 5/5`**.

---

## 2. Quy Trình Render GPU, Chống Đốt Colab CU & Mix Âm Thanh Chuẩn Broadcast
1. **Ưu tiên render cục bộ trước (0 đồng, ~15 fps thực tế trên Canvas 2D):**
   - Bundle 1 lần: `npx remotion bundle src/index.ts --out-dir=out/bundle`
   - Xuất chuỗi PNG: `npx remotion render out/bundle <CompId> <out_seq> --sequence --image-format=png --props=<props.json> --concurrency=4 --gl=angle --hardware-acceleration=if-possible`
   - Ghép MP4 `1080p 30fps`: `ffmpeg -y -framerate 30 -i element-%03d.png -i master_audio.wav -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 -shortest final.mp4`
2. **Luật cứng khi cần dùng Google Colab GPU (chỉ dùng cho tập dài `15–25 phút` có nhiều cảnh 3D nặng):**
   - **BẮT BUỘC** chèn lệnh `from google.colab import runtime; runtime.unassign()` ở cuối cell cuối cùng (sau khi đã chép xong file zip ra Google Drive) HOẶC bấm **`Runtime → Disconnect and delete runtime`** ngay lập tức khi tải xong — tuyệt đối không để runtime treo đốt Compute Units (`CU`) của Vincent!
3. **Chuẩn âm thanh `> 250 Hz` & `-14.0 LUFS` (`192 kHz` Oversampled Limiter):**
   - Nhạc nền ambient vũ trụ (nếu có) phải thấp hơn giọng đọc **`>= 18 dB`** mỗi câu và **`>= 14 dB`** trong từng lát `0.05s` trên `250 Hz`.
   - Chuẩn hóa 1 lần duy nhất: `volume=<gain>dB,aresample=192000,alimiter=limit=0.82:level=false,aresample=48000`, đo lại `ebur128=peak=true` đảm bảo **`~ -14.0 LUFS`** và **`True Peak <= -1.0 dBTP`**, giữ thêm `1.2–1.5s` sau chữ cuối cùng kèm fade nhạc êm.

---

## 3. Cổng Kiểm Duyệt Bắt Buộc Trước Khi Giao Vincent / Elle
- [ ] **Ảnh tĩnh `100% zoom` + `Màu & Đen Trắng`:** 0 chữ bị cắt nửa chữ, 0 chữ đè hình, 0 trượt mép trái khi chạy chữ, lề an toàn `>= 96px`.
- [ ] **Giám khảo chấm mù (Context-Stripped Blind Checkers):** Chấm độc lập trên ảnh full-res `1920×1080` + dải chuyển động `40 frame` (không đưa ghi chú người code) → mọi trục đạt **`>= 4.0 / 5.0`**, tập gốc bắt buộc **`Originality == 5 / 5`**.
- [ ] **`ffprobe` & `ebur128` kiểm file cuối:** Đúng `1920×1080`, `30 fps`, `aac 48000 Hz`, `-14.0 ± 0.5 LUFS`, `<= -1.0 dBTP`, khung đầu sáng đẹp, đuôi không cụt.
