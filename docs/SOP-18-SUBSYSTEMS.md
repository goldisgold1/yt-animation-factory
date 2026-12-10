# SOP 18 SUBSYSTEMS — QUY TRÌNH TỪ CHỌN NICHE ĐẾN HỆ THỐNG YOUTUBE $200K

Tài liệu chuẩn hóa toàn bộ **18 phân hệ (13 khâu chính + 5 khâu phụ trợ)** cho nhóm phát triển đa ngách trên kho `yt-animation-factory`.

---

## 1. Bốn Phòng Ban Cốt Lõi (Tóm Gọn 18 Subsystems)

1. **Phòng 1 — Săn Kèo (`Phụ E, Khâu 1, Khâu 2`):**
   - Dùng **NexLev** tìm các ngách kênh nhỏ/mới (`< 50K sub`, có ít nhất 2–3 kênh `< 3 tháng` đạt `>= 100K view/tháng`, `< 10` đối thủ trực tiếp) đang có nhu cầu thật.
   - Quét 3–5 kênh đối thủ (`Latest` & `Popular`), bắt video **Outlier** (`10x–50x` mức trung bình kênh), đọc bình luận khán giả và lập file chống trùng + **10 đề tài Đại Dương Xanh `★★★`**.
   - **Luật cứng:** `1 Kênh YouTube = Đúng 1 Niche` (1 tệp người xem + 1 góc kể + 1 định dạng hình cố định).
2. **Phòng 2 — Đúc Khuôn Style (`Khâu 3`):**
   - Tách nhánh `niche/<ten-ngach>` bằng `scripts/new-niche.ps1` (hoặc `.sh`).
   - Chạy skill `/recreate-animation-style`: Soi phóng to `100%` chốt `STYLE_SHEET.md` → Cổng Phòng Trống 4 góc → Cổng Nhân Vật 2 đèn → Cổng Ảnh Khó Nhất (Màu + Đen Trắng + Zoom 100%) → **Bài thi 5–12s Match Test đậu `>= 4/5` qua 3 Giám khảo chấm mù** → Người dùng duyệt mới khóa thành cặp skill `kich-ban-<ngach>` & `lam-video-<ngach>`.
3. **Phòng 3 — Sản Xuất Tập Gốc & Kiểm Duyệt (`Khâu 4 → Khâu 9`):**
   - **`Khâu 4` (Kịch bản gốc 100%):** Trường phái *Nhân bản Khung (Script-Bending)* — giữ khung nhịp thắng của đối thủ nhưng viết **chủ đề mới 100%, nhân vật mới 100%, câu chữ mới 100%**. Kiểm sử liệu thật (`skill-researcher`) + đậu `script_human_audit.py` (`0` từ mùi AI) + lập bảng 6 cột hình-tiếng.
   - **`Khâu 5` (Giọng đọc):** Khóa 1 giọng cố định xuyên kênh, xuất mốc từng chữ `words.json`, nghe kiểm lỗi đọc sai.
   - **`Khâu 6 & 7` (Hình 2.5D/3D & Render GPU):** Dựng 60s mở đầu duyệt trước → Render full `1080p @ 24fps` trên GPU thật (`--gl=angle` hoặc Colab Tesla T4 `h264_nvenc -b:v 12M`), chuẩn hóa âm thanh `-14 LUFS` và độ rõ giọng đọc `> 250 Hz` (`>= 18 dB` trên nhạc/SFX).
   - **`Khâu 8` (Đóng gói Click):** 10 Tiêu đề theo công thức thắng + 3 Thumbnail kiểm đọc rõ trong `0,5s` ở cỡ thu nhỏ `320×180` (`WCAG >= 8:1`) để bật A/B *Test & Compare*.
   - **`Khâu 9` (Cổng duyệt & Giáp bản quyền):** Chạy `verify_rover_gates.py` (`0 lỗi`) + **9 Giám khảo chấm mù** + Kiểm chính sách YouTube sống trong ngày đăng + Lưu trọn kho file dự án gốc (`skill-brand-armor`).
4. **Phòng 4 — Nuôi Kênh, Đăng Bài, Đọc Số & Scale Lên $200K (`Phụ A, Khâu 10 → 13, Phụ B, C, D`):**
   - **`Phụ A` & `Khâu 10`:** Tài khoản sạch (đủ 3 dòng xanh, ngâm ấm xem/like đối thủ cùng ngách trước khi đăng), người thật tự tay đăng **YouTube đầu tiên (`YouTube-First`)**, không đổi format trong 10 tập đầu.
   - **`Khâu 11` & `Khâu 12`:** Đọc số sau `48h` & `7 ngày` (`CTR` thấp = sửa Thumb/Title ngay trên bài; `Giữ chân 30s` thấp = sửa Hook cho tập tiếp theo, cấm xóa đăng lại). Đủ `10–15` tập mới phán định Giữ / Sửa 1 biến / Đổi ngách.
   - **`Khâu 13`:** Kênh vừa có lãi dương → **thuê ngay giọng đọc người thật (`$50–$150/tập`)** + quét `Copyright Match Tool` (`Prevent Copies`) hàng tuần + nhân rộng sang kênh/thị trường mới.

---

## 2. Checklist Bắt Buộc Cho Mỗi Nhánh Ngách Mới (`niche/<slug>`)

- [ ] **Bước 1 (`Khâu 1–2`):** Quét 3–5 kênh đối thủ, điền danh sách đề tài cấm trùng & 10 đề tài `★★★`.
- [ ] **Bước 2 (`Khâu 3`):** Soi `100%` zoom, đo mã màu Hex thật, hoàn thành `niches/<slug>/STYLE_SHEET.md`.
- [ ] **Bước 3 (`Khâu 3`):** Vượt Cổng 1 (Phòng trống 4 góc) + Cổng 2 (Bảng nhân vật 2 đèn) + Cổng 3 (Màu + Đen Trắng).
- [ ] **Bước 4 (`Khâu 3`):** Xuất `5–12s Match Test` đậu `>= 4/5` ở cả 3 Giám khảo chấm mù & được người duyệt gật đầu.
- [ ] **Bước 5 (`Khâu 4–5`):** Viết Tập Gốc #1 đậu `script_human_audit.py` + thu giọng đọc & xuất `words.json`.
- [ ] **Bước 6 (`Khâu 6–9`):** Duyệt 60s Hồi 1 → Xuất full `1080p` (`-b:v 12M`, `-14 LUFS`) + 3 Thumbnail `320×180` + đậu 9 Giám khảo chấm mù + lưu kho file gốc DMCA.
- [ ] **Bước 7 (`Khâu 10–12`):** Đăng tay `YouTube-First` (bật A/B 3 Thumbnail), đọc chỉ số `48h` & `7 ngày`, chạy đều nhịp `10–15` tập đầu.
