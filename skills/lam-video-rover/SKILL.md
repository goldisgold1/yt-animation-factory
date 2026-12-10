---
name: lam-video-rover
description: Permanent Skill #2 (Master SOP v6.0 — Merged Flodit Ultra Guide + Unified Remotion/Three.js 3D-Lit Matte Worlds + Colab Tesla T4 GPU Pipeline). Rebuilds @roverexplainsthings (V1 Doom + V2 Magneto) at 95-99% parity using Three.js clean matte architectural sets + vector-crafted botanical/prop layers + Pure-FK 12fps-on-twos characters LIT BY THE SCENE (`faceLight.ts` spherical 3D shading & grounded shadows — ZERO static AI cutouts, ZERO Frankenstein Python PIL limbs, ZERO stacked-orange color poisoning, ZERO primitive cones/spheres). Enforces Empty-Place 3-4 view gate, Character Sheet 2-light gate, Color + B&W + 1:1 Zoom Hardest-Still gate, Hard User Match-Test Approval, >250Hz (-18dB/-14dB) voice clarity + 192kHz oversampled -14 LUFS limiter, GPU SwiftShader/NVENC 12M verification, and 9 Context-Stripped Blind Sub-Agent Checkers.
---

# Dựng Video Hoạt Hình Chuẩn Rover Explains (`/lam-video-rover` — Skill v6.0 Merged Master)

Trao đổi với người dùng bằng **tiếng Việt ngắn gọn, đời thường, dễ hiểu, không dùng thuật ngữ kỹ thuật rắc rối**.

> **BÀI HỌC XƯƠNG MÁU ĐÃ KHÓA CỨNG (Cấm Lặp Lại Các Nhánh Thất Bại!):**
> 1. ❌ **CẤM dùng ảnh nhân vật AI tĩnh (`Nano Banana`) nhún nhảy:** Nhìn như sticker dán cứng đơ khi bấm Play.
> 2. ❌ **CẤM cắt đầu/áo AI PNG rồi gắn tay vẽ code Python (`PIL` V5 Frankenstein):** Lệch nét vẽ giữa đầu và tay, lỗi kiếm xuyên bụng, lỗi mắt kẹt nửa mí.
> 3. ❌ **CẤM chồng nhiều đèn vàng/cam + `lookToon` kích màu + vân gỗ sọc `drawWood` + khối nón/cầu thô (`coneGeometry` / `sphereGeometry`):** Làm bảng phấn xanh xám biến thành xanh rêu úa (`#3D5426`), gỗ nâu dịu cháy thành cam chói (`Sat 0.84`), cỏ hóa xanh dạ quang và cảnh lịch sử nhìn như rác (*slop*).
> 4. ✅ **KIẾN TRÚC DUY NHẤT ĐƯỢC PHÉP DÙNG (`Flodit Trang 6 Dòng 4` + `ricks-clips-studio`):** **Không gian 3D Matte phẳng sạch trong `Remotion + Three.js` (hoặc mô hình `.glb` Blender vật liệu Matte) + Nhân vật 2.5D khớp Pure-FK chạy `12fps on-twos` ĂN ĐÚNG ÁNH SÁNG 3D CỦA CĂN PHÒNG (`faceLight.ts`) và đổ bóng mềm xuống sàn!**

---

## 1. Bộ Công Cụ & Hạt Nhân Kỹ Thuật (`ricks-clips-studio` + Colab Tesla T4)
1. **Studio gốc:** `../../studio/src/` (`Remotion 4.0 + @remotion/three + Three.js r187 + src/engine/chars_full/faceLight.ts + src/engine/look/ink.ts`).
2. **Hồ sơ 75 biến số đo từ cả 2 video Rover (`V1 Doom` + `V2 Magneto`):** `references/ROVER-MASTER-SPEC.json`.
3. **Cổng kiểm tự động:** `tools/verify_rover_gates.py` + **9 Giám khảo Sub-Agent bịt mắt** (Mục 5 bên dưới).
4. **Ép chạy Card Đồ Họa Thật (`Flodit Trang 10`):**
   - Cục bộ: Luôn render Remotion với `--gl=angle --hardware-acceleration=if-possible`, kiểm tra tên renderer là GPU thật (**không phải `"SwiftShader"`**).
   - Đám mây (cho clip dài & tập `20–30 phút`): Trạm **Google Colab `Tesla T4`** cố định (`tools/Rover_Colab_GPU_Renderer.ipynb`), mã hóa `h264_nvenc` bắt buộc đặt bitrate cao **`-b:v 12M`** (`1080p`). Có thể render rời từng cảnh 3D rồi ghép voice/nhạc/chữ trên GPU (FFmpeg / `Cutline`) để chỉnh thoại siêu tốc không cần render lại 3D.

---

## 2. Quy Trình 5 Cổng Dựng Hình Bắt Buộc (Chuẩn Flodit Ultra + Rover V1/V2)

### Cổng 1 — Dựng Phòng Trống Trước & Kiểm 3–4 Góc Máy (`Empty Place Gate`)
- Luôn hoàn thiện bối cảnh **không có nhân vật** trước tiên và chụp thử **3–4 góc camera**:
  - **Vật liệu & Bảng màu chuẩn Rover V1 + V2 (0% Color Poisoning):** Dùng vật liệu Matte êm (`MeshLambertMaterial`, `SRGBColorSpace`), chiếu bằng **1 nguồn sáng chính rõ lý do** (cửa sổ, đèn trần, lửa trại, mặt trời — màu trắng ngà trung tính `#FFFDF8`) + đèn môi trường nâng vùng tối dịu nhẹ để **độ bão hòa toàn khung giữ ở `HSV Sat = 0.32 – 0.40`** và **vùng tối sâu nhất giữ ở `Luma p05 = 45 – 52` (`Val >= 0.18`, 0 mảng đen đặc `#000`, 0 vùng cháy trắng `255`)**.
  - **Nét vẽ kiến trúc & thiên nhiên sạch kiểu Illustrator (Cả V1 & V2 Magneto):** Tường gỗ/ốp chân tường làm mảng phẳng mịn có gờ chỉ (cấm sọc gỗ hàng rào nhiễu); tường gạch màu đất nung trầm `#A45242` điểm thưa vài viên gạch chìm (cấm lưới vữa trắng chói); cây cối, bụi hoa, thông bách, lều trại, vòm đá phải tạo dáng lớp cắt uốn lượn mềm mại hoặc mô hình `.glb` vát cạnh sạch (**cấm tuyệt đối hình nón, hình cầu, hình trụ trơn trụi hay sương mù xám đục**). Có thể điểm tia nắng mềm xuyên cửa sổ + hạt bụi lơ lửng nhẹ như cảnh nhà giam Video #2 Magneto.
  - **Quy tắc 10–12 Đồ vật có điểm tựa:** Bố trí 10–12 đồ vật hữu ích ở Tiền / Trung / Hậu cảnh; **mọi vật bắt buộc đặt trên mặt sàn/bàn, treo trên tường hoặc cầm trên tay** (0 vật lơ lửng) và giữ cố định vị trí giữa các cú cắt.

### Cổng 2 — Tờ Thiết Kế Nhân Vật Ở 2 Chế Độ Đèn (`Character Sheet Gate`)
- Thiết kế và khóa 1 bản chuẩn cho mỗi nhân vật (góc Chính diện, Nghiêng, `3/4`, Cận mặt + đủ biểu cảm, nhắm mắt `4f`, khẩu hình chữ D) rồi kiểm dưới **đèn trắng phẳng VÀ đèn thật của bối cảnh**:
  - **Ăn ánh sáng 3D của phòng (`faceLight.ts`):** Mặt và thân nhân vật phải nhận hướng sáng của cảnh (má phía đèn sáng ấm `#E9B590`, má khuất đèn dịu xuống `#D7A07C`, bóng đổ mềm dưới cằm hắt lên cổ áo, bóng tay hắt lên ngực, ở phòng tối nhân vật dịu sáng theo phòng chứ không phát sáng rực như hình dán!).
  - **Tỉ lệ & Tóc thật:** Đầu bo bầu má phình nhẹ (`W:H ~ 0.94`), **tóc có khối dày tự nhiên ở cả đỉnh đầu, hai bên thái dương và sau gáy (cấm vẽ chỏm đen bẹt chụp lên đầu)**; mắt kem ấm `#F7F3EA` chạm nhau (0 vạch đen giữa 2 mắt) có **vệt bóng mí trên mờ hắt lên cầu mắt** + mống mắt 2 tầng; lông mày bo tròn tách rời rõ ràng (**mũ/vương miện không bao giờ che lông mày**); mỗi nhân vật khác nhau cả dáng mặt, tóc, dáng áo (không chỉ đổi màu).

### Cổng 3 — Chốt Tấm Ảnh Tĩnh Khó Nhất (`Color + Black & White + 100% Zoom Gate`)
- Chưa được phép làm chuyển động khi ảnh tĩnh khó nhất chưa đạt! Sửa đúng thứ tự: **Hình khối & Chiều sâu → Ánh sáng → Màu chính → Bề mặt & Cạnh → Chi tiết nhỏ → Hậu kỳ nhẹ**.
- Đặt ảnh mình cạnh ảnh gốc cùng kích thước: soi ở **bản Màu**, chuyển sang **bản Đen Trắng** (kiểm sắc độ sáng tối), và **phóng to `100%`** vào mặt, tay, tường, cây, chữ.
- **Luật Quá Tam 2 Bận:** Chỉnh cùng 1 chỗ 2 lần vẫn chưa giống → đổi phương pháp ngay, không cố vặn tiếp thông số cũ.

### Cổng 4 — Bài Thi `5–12s Match Test` & Dừng Chờ Người Dùng Duyệt
- Khi học hoặc nâng cấp style, dựng `5–12 giây` cảnh mẫu đặt song song `1:1` với bản gốc ở `24fps` và **DỪNG LẠI chờ người dùng xác nhận đã khớp `95–99%`** rồi mới dựng tập phim gốc của người dùng (bản Match Test tuyệt đối không đăng).

### Cổng 5 — Diễn Hoạt Tất Định Theo Đồng Hồ Giọng Đọc (`Deterministic 24fps Motion`)
- Mọi vị trí nhân vật, khớp tay Pure-FK (`shAng, elBend` — 0 lỗi lật khuỷu), ánh mắt đi trước đầu `+2..3f`, lấy đà ngược `5–10%` trước động tác lớn, chớp mắt mở dần `4f` mỗi `2,5–5s` (không chớp đè lên biểu cảm đinh), chân trụ đứng vững không trượt sàn và camera 3D đẩy êm đều tính trực tiếp từ biến `frame` và file `words.json` (**cấm `Date.now()` hay `Math.random()` không khóa seed**).
- Liệt kê nhiều món → hiện từng món đúng lúc đọc; nguyên nhân xảy ra **trước** phản ứng; đồ vật vỡ/di chuyển giữ nguyên trạng thái ở các cảnh sau; chữ gọi tên **100% viết thường**, sạch gọn (`700`, `~5,2% H`), cách mép `>= 96px`, không đè mặt/tay, **không bao giờ hiện trùng 1 từ ở 2 chỗ cùng lúc**.

---

## 3. Chuẩn Âm Thanh `> 250 Hz` & Kết Thúc Tự Nhiên (`Flodit Section 13`)
1. **Độ rõ giọng đọc đo trên `250 Hz` (`highpass=f=250,highpass=f=250,volumedetect`):**
   - Trung bình suốt mỗi câu thoại: `nhạc + SFX + tiếng nền` phải thấp hơn giọng đọc **`>= 18 dB`**.
   - Trong mọi đoạn ngắn **`0,05 giây`** có tiếng nói: `nhạc + SFX + tiếng nền` phải thấp hơn giọng đọc **`>= 14 dB`** (nếu SFX đè chữ → dời hoặc hạ SFX, không vặn gắt voice).
2. **Đóng SFX đúng đỉnh hành động (`<= ±1..2 frame`)** + giữ đủ **5 cú *Silence Drop* (`0,6–1,2s`)** tắt nhạc nền trước câu lật sự thật.
3. **Chuẩn hóa `-14.0 LUFS` / `<= -1.0 dBTP` không méo tiếng:** Đo `ebur128=peak=true` trên `draft.mp4`, áp dụng 1 lần duy nhất qua `aresample=192000,alimiter=limit=0.82:level=false,aresample=48000`, đo kiểm lại trên `final.mp4`. Giữ khung hình cuối **`1,2 – 1,5 giây`** sau chữ cuối cùng kèm vuốt tắt nhạc êm.

---

## 4. Cổng Cuối: 9 Giám Khảo Độc Lập Bịt Mắt (`Context-Stripped Blind Checkers`)
Trước khi giao bất kỳ video nào, bắt buộc trích ảnh kích thước thật `100%` (`>= 2 frame/giây` đoạn hành động + sát trước/sau mọi vết cắt — **cấm chỉ nhìn bảng thu nhỏ!**) và chạy đủ **9 lượt kiểm độc lập không kèm ghi chú người dựng** (+ `verify_rover_gates.py` đạt `0 HARD_FAIL / 0 WARN`):
1. `Style Match` (Màu + Đen Trắng cạnh ảnh gốc) · 2. `Characters & Bodies` (Mặt, tóc gáy, tay cầm, chân chạm sàn, 0 xuyên vật thể) · 3. `Movement & Timing` (Mượt, không giật vòng lặp, khớp đúng từ khóa) · 4. `Camera & Cuts` (Đúng trục `180°`, không cắt lẹm mặt/tay, 0 frame đen) · 5. `Text & Captions` (Đúng chính tả/toán học, đọc rõ trên cỡ điện thoại, 0 trùng chữ 2 nơi) · 6. `Sound` (`>250Hz` `-18dB/-14dB`, `-14 LUFS`, `<= -1 dBTP`) · 7. `Story & Facts` (Nguyên nhân trước phản ứng, giữ trạng thái đồ vật) · 8. `Originality == 5/5` (100% thiết kế & tài sản gốc hợp lệ bản quyền) · 9. `Final File ffprobe` (Kiểm trực tiếp file `final.mp4` từ giây đầu đến giây cuối).
