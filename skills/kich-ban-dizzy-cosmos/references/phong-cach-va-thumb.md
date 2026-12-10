# Phong Cách Hình Ảnh Độc Quyền & Luật Thumbnail (`Dizzy Cosmos Studio v1`)

> **Kết quả mổ khung hình thật (`09/12/2026`) từ `carter_sb0.jpg` (`Carter Studios` 1.22M view) & `mrspace_sb0.jpg` (`Mr Space Explainer` 1.30M view):**
> - Cả 2 kênh triệu view **ĐỀU DỰNG 100% BẰNG CODE 2D / ĐỒ HỌA VECTOR**, **0% ảnh AI nhân vật phức tạp trong thân bài**, và **TẮT hoàn toàn phụ đề karaoke giật chữ kiểu TikTok**!
> - Thay vào đó: mỗi cảnh chỉ đặt **1 dòng tiêu đề ý chính ngắn gọn (`<= 10 từ`)** nằm cố định ở 1/3 phía trên, còn 2/3 giữa màn hình là **sơ đồ chuyển động mượt 30fps** minh họa chính xác câu người dẫn chuyện đang nói!

---

## 1. Bộ Nhận Diện Thị Giác Độc Quyền Của `Dizzy Cosmos` (0% Trùng Tài Sản Đối Thủ)
Để khác biệt rõ với nền đen trơn + người que nét mảnh của `Carter Studios` mà vẫn giữ trọn độ rõ tuyệt đối trên màn hình tối:
- **Nền chuẩn (`Cosmic Midnight`):** Gradient vũ trụ siêu sâu `#050814 → #020308` kèm lớp bụi sao mờ chuyển động parallax cực chậm (`opacity 0.18`) + vignette điện ảnh nhẹ ở 4 góc.
- **Bảng màu 4 sắc thái khóa cứng:**
  1. **Xanh Cyan Lượng Tử (`#38BDF8` / glow `#7DD3FC`):** Dùng cho photon, sóng, quỹ đạo, tia sáng, đường đo không gian.
  2. **Vàng Sao Hổ Phách (`#FBBF24` / glow `#FDE68A`):** Dùng cho đồng hồ thời gian, khối lượng/năng lượng, con số kết quả quan trọng, mũi tên lực.
  3. **Tím Tinh Vân (`#A855F7`):** Dùng cho trường lượng tử, lưới không-thời gian 3D uốn cong, trạng thái đối lập.
  4. **Đỏ Cảnh Báo (`#F43F5E`):** Chỉ bật khi phá hiểu lầm (`MYTH` / gạch chéo) hoặc điểm định luật bị gãy (`BREAKS HERE`).
- **Typography khóa cứng:**
  - Tiêu đề chương & con số lớn: **`Space Grotesk` Bold (700)** màu trắng `#F8FAFC`.
  - Câu dẫn ý trên màn hình (`Headline`): **`Inter` SemiBold (600)**, cỡ `42px` trên khung `1920×1080`, căn giữa ở `Y = 150px`.
  - Nhãn số liệu & đơn vị: **`JetBrains Mono` Medium**, hộp pill bo góc nền `#0F172A` viền mảnh `1.5px`.
- **Dấu ấn thương hiệu riêng (`Mascot Dizzy`):**
  - Linh vật hành tinh có vành đai vàng **`Dizzy`** xuất hiện tinh tế ở **Thẻ mở chương (`chapter_card`)**, **Thang đo tỷ lệ (`scale_bar`)**, và góc đóng dấu thương hiệu nhỏ, kết hợp **hành tinh 3D WebGL 4× SSAA** kế thừa từ engine `kurzgesagt-studio` (vượt trội hẳn nét 2D đơn sơ của đối thủ!).

---

## 2. Mười Hai Mẫu Cảnh Code Tái Sử Dụng (`tpl` trong `03-HINH` & `shots.json`)
Mọi video `13–20 phút` của `Dizzy Cosmos` được lắp ghép tự động từ **12 mẫu cảnh có tham số** này (đổi cảnh mỗi `4 – 8 giây`, camera hoặc đồ họa luôn có chuyển động mượt, không bao giờ đứng hình tĩnh):

1. `chapter_card`: Thẻ chuyển tầng (`LEVEL 0` → `LEVEL 7`) có vòng hành tinh `Dizzy` xoay nhẹ + tiêu đề tầng + thanh tiến độ độ sâu bên cạnh phải.
2. `everyday_drop`: Đồ vật vector sạch phát sáng (cốc cà phê rơi, chiếc cân, quả táo, thang máy, đèn bàn) kèm vector vận tốc & đồng hồ mili-giây chạy thật.
3. `split_myth`: Màn hình chia đôi `SCHOOL PICTURE` (bên trái, đóng dấu đỏ mờ khi bị bác bỏ) vs `REALITY` (bên phải, phát sáng Cyan/Vàng).
4. `experiment_tower`: Sơ đồ thí nghiệm lịch sử có nhãn `Năm · Địa điểm · Nhà vật lý` (ví dụ: Mặt Trăng Apollo 15 thả búa & lông vũ; Tháp Harvard cao `22.5 m`; hai đồng hồ nguyên tử NIST chênh nhau `33 cm`).
5. `geometry_proof`: Hình học động tự vẽ từng nét theo giọng đọc (tam giác ánh sáng, đường thẳng thành đường cong trên mặt cầu, hai con kiến bò song song trên quả táo tự cắt nhau ở đỉnh).
6. `spacetime_grid`: Lưới không-thời gian 3D/2.5D uốn lõm quanh hành tinh WebGL (có quả cầu lăn theo rãnh cong & đồng hồ chạy nhanh/chậm theo độ sâu).
7. `time_gradient`: Thang màu tốc độ thời gian từ Đầu đến Chân người / từ Vệ tinh GPS (`+38 μs/ngày`) xuống Mặt Đất, kèm bộ đếm số nhảy trực tiếp.
8. `wave_detector`: Giao thoa kế laser 2 cánh tay vuông góc `4 km` (LIGO) với sóng hấp dẫn đi qua làm dãn/nén gương và thước phóng đại `1/1000 proton`.
9. `zoom_atoms`: Thu phóng mượt qua các bậc kích thước (`1 m → 1 mm → 10⁻¹⁰ m nguyên tử → 10⁻¹⁵ m proton → 10⁻³⁵ m thang Planck`).
10. `quantum_field`: Mặt trống trường lượng tử 2.5D dập dờn sóng hạt (`photon`, `electron`, `graviton ?` nhấp nháy dấu hỏi).
11. `budget_dial`: Đồng hồ kim / thanh chia ngân sách (`Space Motion` vs `Time Motion`) tự nghiêng theo tham số `%`.
12. `summary_ladder`: Thang 7 tầng xếp dọc sáng dần từ đáy lượng tử leo ngược lên lại căn phòng của người xem ở cuối bài.

---

## 3. Luật Cổng Kiểm Lỗi Tự Động (`gates` Trước Khi Xuất MP4)
- **Cấm phụ đề chạy liên tục dưới đáy** ở khung ngang `16:9`.
- Không có 2 cảnh liên tiếp trùng cùng một `tpl` và cùng bố cục.
- Chữ `Headline` không bao giờ chạm/đè lên vùng vẽ sơ đồ (`safe-zone` kiểm tự động bằng bounding box).
- Âm lượng tổng chuẩn **`-14 LUFS`**, nhạc nền ambient vũ trụ ở **`-24 dB đến -26 dB`**, tối đa `1 SFX nhẹ` mỗi `6–10 giây` (tắt nhạc 2 giây ở câu nghịch lý đắt nhất bài).

---

## 4. Công Thức 3 Phương Án Thumbnail A/B (`Test & Compare` — Chuẩn `7.6x` CTR)
Học đúng quy luật thị giác thắng của `8z1WR4b0hJY` (`TIME STOPS?`) & `eGb6lovc1pk` (`What is Electricity?`), vẽ nền bằng **Google Flow — Nano Banana Pro (`0 credit`, không truyền `aspect_ratio`)** + đặt chữ cực sắc bằng code:
- **Bố cục khóa cứng:**
  - **25% trên cùng:** Nền đen tuyền `#000000` sạch 100%, đặt **đúng `2 – 3 từ` chữ trắng cực lớn** (font Serif đậm hoặc Grotesk đậm, có thể gạch chân đỏ 1 từ khóa hoặc mũi tên trắng cong chỉ xuống vật thể). **Tuyệt đối không nhồi quá 4 từ, không lặp lại nguyên câu tiêu đề.**
  - **75% bên dưới:** **1 hình ảnh vật lý duy nhất phát sáng cực nét trên nền đen tuyền `#000000`** (tương phản Vàng kim + Xanh điện trên nền đen, nhìn ở kích thước bé `320×180` trên điện thoại vẫn rõ 100%).
- **3 biến thể A/B cho mỗi video:**
  - `T01 (Câu hỏi sốc 2–3 từ + Lưới không-thời gian & Đồng hồ/Vật thể):` kiểu `"NOT A FORCE?"`.
  - `T02 (Câu hỏi trực diện + Gạch chân đỏ từ khóa):` kiểu `"What is Gravity?"` (gạch đỏ dưới chữ `Gravity`).
  - `T03 (Đối lập Trực quan Trái vs Phải):` kiểu quả táo rơi cạnh đồng hồ bị bẻ cong với chữ `"TIME BENDS?"`.
