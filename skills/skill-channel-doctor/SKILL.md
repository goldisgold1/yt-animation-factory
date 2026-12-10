---
name: skill-channel-doctor
description: Shared Post-Publish YouTube Analytics Reader, Retention/CTR Doctor & 10-15 Video Keep/Fix/Drop Verdict Skill (Subsystems 11 & 12 in yt-animation-factory). Uses NexLev's OAuth YouTube Analytics tools (list_my_youtube_channels, get_my_channel_analytics, get_my_top_videos, get_my_video_analytics, get_my_audience_retention, get_my_traffic_sources, get_my_revenue_report) or manual Studio screenshots to run the exact Guru Module 5.8 + KNOWLEDGE.md diagnosis (CTR = Shell -> fix Thumbnail/Title in place; Retention = Inside -> fix Script Skill without re-uploading) and enforce the 10-15 video Push / Pivot / Double-Down rule.
---

# `skill-channel-doctor` — Đọc Số Studio, Bắt Bệnh & Phán Định Kênh (Subsystems 11 & 12)

> **Vòng phản hồi sống còn (Khâu khóa Guru bỏ sót — `KNOWLEDGE.md` + `MODULE 5.8`):** Làm video mà không đọc số sau `48h` và `7 ngày` là bắn mù. Skill này đọc dữ liệu thật từ YouTube Studio, chỉ đúng **1 chỗ đứt duy nhất** để sửa, và cập nhật luật sửa đó ngược lại vào `skills/kich-ban-<ngach>/` hoặc `skills/lam-video-<ngach>/`.

---

## 1. Kéo Số Liệu Thật (Ưu Tiên API Chính Chủ, Cấm Đoán Số `0`)

1. Gọi `list_my_youtube_channels` qua **NexLev MCP** (nếu đã nối OAuth tại `https://dashboard.nexlev.io/analytics`), sau đó kéo:
   - `get_my_channel_analytics` (`28 ngày`) + `get_my_top_videos` + `get_my_traffic_sources` + `get_my_revenue_report`
   - Với video mới đăng `48h` hoặc `7 ngày`: gọi `get_my_video_analytics` + `get_my_audience_retention`.
2. *(Nếu kênh chưa nối OAuth NexLev: yêu cầu người vận hành chụp màn hình 2 tab **Overview/Reach** và **Engagement/Retention Curve** trong YouTube Studio — **thiếu số là ghi "thiếu", tuyệt đối không điền 0!**)*

---

## 2. Quy Trình Bắt Bệnh 2 Số Cốt Lõi (Sửa Đúng Chỗ Hỏng — Đổi Đúng 1 Biến Mỗi Lần!)

### Bệnh 1 — **CTR Thấp = Lỗi Vỏ Ngoài (`Thumbnail & Tiêu Đề`)**
- **Dấu hiệu:** `Impressions` có đẩy (`>= 1.000–2.000/ngày`) nhưng **`CTR < 4–5%`** (hoặc dưới `2%` là báo động đỏ).
- **Cách xử lý chuẩn:** **KHÔNG xóa video, KHÔNG đăng lại!** Thay ngay **Thumbnail & Tiêu đề** trực tiếp trên video đang đăng (bật A/B *Test & Compare* 3 mẫu kiểm đọc rõ trong `0,5s` ở cỡ `320×180`), đợi `48 giờ` đo lại CTR rồi cập nhật công thức thắng vào `skills/kich-ban-<ngach>/references/phong-cach-va-thumb.md`.

### Bệnh 2 — **Giữ Chân Thấp = Lỗi Ruột (`Kịch Bản & Nhịp Hình`)**
- **Tuyệt đối CẤM xóa rồi đăng lại video cũ** (dễ dính cờ `Duplicate / Reused Content` chết cả kênh!). Chỉ được dùng Studio **Editor → Trim** nếu cần cắt gấp 1 đoạn chết quá tệ, còn lại **sửa vào Skill cho các tập tiếp theo**:
  - **Tụt dốc trong `30 giây đầu` (`< 65–75%` ở 30s):** Lỗi Hook mở đầu chậm / không khớp lời hứa tiêu đề → siết chặt luật mở thẳng đỉnh cao ở giây `0:00` trong `kich-ban-<ngach>`.
  - **Rớt mạnh giữa bài (`AVD < 35–40%`):** Đoạn giữa lan man kiểu Wikipedia hoặc cảnh đứng hình quá lâu → thêm luật *re-hook* mỗi `60–90s` và đổi cảnh mỗi `4–8s` trong `kich-ban-<ngach>` + `lam-video-<ngach>`.
  - **Rớt đoạn cuối:** Outro dài dòng → cắt sạch outro, giữ đúng `1,2–1,5s` sau chữ cuối cùng.

---

## 3. Bảng Phán Định Cứng Theo Giai Đoạn (`MODULE 2.13` & `MODULE 5.8`)

| Mốc kênh | Tín hiệu **TIẾP TỤC / ĐẨY MẠNH (`PUSH / DOUBLE DOWN`)** | Tín hiệu **SỬA 1 BIẾN / BỎ NGÁCH (`PIVOT / DROP`)** |
| :--- | :--- | :--- |
| **Tập `1 – 10`** *(2–3 tuần đầu)* | Giữ nguyên format, tuyệt đối không bỏ vội trước tập 10–15. Tín hiệu tốt: `>= 2.000` impressions/ngày, `CTR >= 5%`, có bình luận thật. | Đừng hoảng nếu 1–2 bài đầu `0` view. Nếu `CTR < 2%` → đổi ngay Thumb/Title trước khi nghi ngờ chủ đề. |
| **Đủ `10 – 15` tập** *(Mốc phán định)* | Có ít nhất **1 tập chạm `>= 1.000` views** → **KÍCH HOẠT NGAY `skill-topic-hunter` Nguồn #4 (*Double Down*):** tạm dừng lịch cũ, làm ngay `3–5` tập xoay quanh đúng góc của tập vừa thắng! | **`0` impressions sau 15 tập** HOẶC **mọi tập dưới `100` views sau 3 tuần** (dù đã test đổi Thumb/Title) → **Đề xuất người quyết định (`Vincent / Elle`) ĐÓNG NGÁCH**, quay về `skill-niche-validator`. |
| **Chạm YPP & Có lãi dương** | Kênh lên đà ổn định, `AVD >= 40%`, `CTR >= 5%` | **Kích hoạt `skill-brand-armor` Giai đoạn 1:** Thuê ngay **giọng đọc người Mỹ/Anh thật (`$50–$150/tập`)** + quét `Copyright Match Tool` (`Prevent Copies`) hàng tuần để khóa kênh bất tử! |
