---
name: skill-niche-validator
description: Shared YouTube Niche Discovery & Hard 10f10 Market Validation Skill (Subsystems E & 1 in yt-animation-factory). Prevents launching dead, saturated, or IP-dependent niches. Enforces paced NexLev MCP scans (<90-day newcomers, <50K subs, >=100K monthly views, >=8 min long-form, English/Western non-kids, strict minScore >= 0.73 similarity count), Guru Module 2 Lesson 2.3 & 10f10 sweet-spot checks (3 to 10 direct newcomers = open demand without 100-clone AI-slide saturation), IP-trap rejection, and code-animation buildability audit before creating any niche/<slug> branch.
---

# `skill-niche-validator` - Săn & Thẩm Định Niche Cứng Chuẩn `10f10` (Subsystems E & 1)

> **Nguyên tắc sống còn (`MODULE 2` + Kỷ luật `built, not proven`):** Tuyệt đối không mở kênh theo cảm tính hay chạy theo 1 kênh viral cũ ăn nhờ IP phim/game (như Marvel). Mọi ngách trước khi tách nhánh `niche/<slug>` phải đậu **bảng chấm điểm lạnh `10f10`** bằng dữ liệu sống trên **NexLev MCP**.
> - **Luật NexLev bắt buộc:** Mọi số RPM và doanh thu/tháng của NexLev chỉ là **ước tính (`CLAIM / GUESS`)** để so sánh tương đối; gọi lệnh theo từng lô nhỏ `3-4` lệnh/lượt để tránh nghẽn quota - nếu API lỗi/timeout thì dừng ngay và báo thật, **cấm đoán số**.

---

## 0. Full niche teardown (14 parts, SOP 2026-12-17)

This skill's steps below cover part 1 (market size and newcomers). The whole teardown of a niche, in 14 parts over 4 layers (market, leading channels as businesses, inside the videos of 3 to 5 winners, our edge), with sources, decisions, owners and order, is in `references/NICHE-TEARDOWN.md`. Read it before entering a niche. Each channel tracks its status in `niches/<slug>/NICHE_TEARDOWN_STATUS.md`.

## 1. Quy Trình 3 Bước Validate Ngách Từ Con Số 0

### Bước 1 - Quét Rộng Tìm Lính Mới `< 90 Ngày` Đang Nổ (`Phụ E`)
Gọi `search_niche_finder_channels` với bộ lọc cứng:
- `query: "*"` (hoặc mô tả nhóm chủ đề)
- `channelLanguage: ["en"]`, `isFaceless: true`, `hasKidsContent: false`, `isShortsOnly: false`
- `channelCreatedAfter`: ngày cách hiện tại **đúng `90 ngày`** (hoặc tối đa `120 ngày`)
- `maxSubscribers: 50000`, `minMonthlyViews: 100000`, `minAvgVideoLength: 480` (`>= 8 phút` để cán mốc `4.000h / 8.000h` YPP dễ hơn)
- Ưu tiên tách 1 lượt lọc `editingStyle: ["2d_animation", "3d_animation", "motion_graphics", "whiteboard", "illustrated_stills"]` để lọc ra các ngách **dựng bằng code / đồ họa có rào cản cao** mà lò slide AI 1-click khó chen vào.

### Bước 2 - Chạy Cổng Đếm Đối Thủ Chặt (`minScore: 0.73`, `limit: 100`) Cho Từng Ứng Viên (`Khâu 1`)
> **Bẫy kỹ thuật bắt buộc tránh:** Không bao giờ truyền `limit: 5` khi đếm đối thủ (vì sẽ che mất tổng số kênh thật!). Luôn truyền **`limit: 100`** và **`minScore: 0.73`** (tương đồng trực tiếp góc nội dung, không bị nhiễu rộng) với `channelCreatedAfter: <90 ngày trước>` và `minMonthlyViews: 100000`.

Chấm lạnh từng ngách ứng viên trên đúng **8 Tiêu Chí Cứng (`MODULE 2 Lesson 2.3 & 10f10`)**:
1. **Không bị ông lớn độc chiếm:** Kênh đầu đàn cùng góc dưới `50K sub` (hoặc kênh dưới `50K sub` vẫn kéo đều `100K-1M+` view/tháng).
2. **Đủ lính mới `< 90 ngày` đang ăn view (`>= 3` kênh):** Tối thiểu **`3` kênh mới `< 90 ngày`** đang đạt **`>= 100K view/tháng`** → chứng minh thuật toán đang mở cửa cho kênh mới.
3. **Chưa bão hòa lò farm (`<= 10-15` kênh ở mức `minScore: 0.73`):** Nếu có tới **`50-100+` kênh mới** trong 90 ngày (như mảng stock/slide CEO công nghệ hay drama rẻ tiền) → **ĐÁNH RỚT (`FAIL`)** hoặc buộc phải bẻ sang format hoạt hình code riêng.
4. **Không dính bẫy IP hãng phim/nhân vật nổi tiếng:** Kiểm tra các video top của kênh mẫu (qua `youtube_search` `type: "video"`): nếu kênh nổ view chủ yếu nhờ từ khóa Marvel/Disney/Anime/Celebrity có bản quyền → **CẢNH BÁO ĐỎ / LOẠI**.
5. **Đậu Trần Doanh Thu `$200K/Tháng` Pure-AdSense (`>= $15K-$30K+/tháng` trên mỗi kênh đối thủ đầu đàn):** Mục tiêu hệ thống là **`$200.000/tháng` 100% AdSense thuần** (`6-8` kênh chủ lực × `$25K-$35K/tháng`). Do đó **LOẠI NGAY** các ngách nhỏ lẻ trần `$2K-$5K/tháng`! Bắt buộc có ít nhất **2 kênh faceless đang bật kiếm tiền (`check_channel_monetization: true`) đạt `>= $15.000-$30.000+/tháng`** ước tính NexLev *(CLAIM/GUESS - hoặc `>= 1,5M-3M` long-form views/tháng ở mức RPM ước tính `>= $7+`)*. Đồng thời kiểm tra luôn `editingVoice: ["ai"], isMonetizationEnabled: true` để xác thực kênh AI-voice trong ngách có đang kiếm tiền xanh không và ghi thẳng vào `niches/<slug>/dna.json`.
6. **Không phải ngách trẻ con (`Made for Kids`):** Khán giả người lớn Mỹ/phương Tây (`18-54+`).
7. **Dựng đẹp & nhanh bằng nhà máy Code của mình:** Đánh giá trung thực xem `Remotion + Three.js / Canvas` dựng được `95%` đẹp như đối thủ mà **không bị kẹt chi phí/thời gian** không.
8. **Đủ đất sống dài hơi:** Có ít nhất `30-50` chủ đề gốc độc lập để sản xuất xuyên 1-2 năm.
9. **Hệ Thống Chấm Ngách Tỷ Phú v2.0 (`Whole-Market 5-Bucket Filter + 6 Hard Billionaire Gates` - Khóa Cứng Từ Dữ Liệu `243` Kênh `$25K-$541K/Tháng` Trên NexLev):**
   - **Bước A - Bộ Lọc 5 Nhóm Thị Trường (Chỉ Đánh Nhóm 4 & Nhóm 5, Loại Bỏ Rác Không Có Giá Trị Doanh Nghiệp):**
     - **LOẠI Nhóm 1 (Reused Footage / Police Bodycam / Game IP Lore):** không sở hữu IP, rủi ro vàng tiền / tắt kiếm tiền *Reused Content* cao, không bán được công ty.
     - **LOẠI Nhóm 2 (Lò Slide AI Tĩnh 40-200 Phút / Truyện Đạo Lý / Sleep Slop):** rào cản `= 0`, `1.000` kênh clone đè chết trong 60 ngày, tâm điểm bị YouTube quét *Inauthentic Content* (khán giả Mỹ đã chán tới mức các kênh mới đặt chữ `"(No AI)"` lên tiêu đề để hút sạch click).
     - **KHÔNG ĐỨNG LẺ Nhóm 3 (1 Lớp Nét Vẽ Phẳng / Whiteboard Đơn Điệu như Carter / Boring Apocalypse):** dễ làm nhanh nhưng moat quá mỏng -> `50-60%` trong 10 tập mới dễ rớt xuống `4K-14K` view khi hết độ lạ. Chỉ dùng làm lớp phụ bên trong Engine đa lớp!
     - **TẬP TRUNG 100% VÀO Nhóm 4 (Hoạt Hình Nhân Vật 2D Hài Khô / Giải Thích Độc Bản - `Relic Explains` 6.2M, `Apefully`, `OverSimplified`) & Nhóm 5 (Tài Liệu Đa Lớp 3D Map/Hành Tinh + Infographic + Tư Liệu Thật & Thế Giới 3D Stylized - `Baseplate` `$541K/mo`, `Ambrose Discovery` `$82K/mo <6m`, `Causality` `$58K/mo`, `States 2050` `$55K/mo <6m`, `The Space Race` `1.0M` median).**
   - **Bước B - 6 Cổng Dữ Liệu Bắt Buộc Trước Khi Mở Kênh (`6 Billionaire Niche Gates`):**
     1. **Thuộc Nhóm 4 hoặc Nhóm 5:** 100% nhìn như studio người thật làm (Zero AI-slop morphing, Zero slide ảnh tĩnh).
     2. **Bằng Chứng Lính Mới `<6-12 Tháng` Đột Phá Cao Cấp:** Phải có tối thiểu `2-3` kênh lập trong `6-12` tháng gần nhất đạt ước tính **`$20.000 - $80.000+/tháng`** trên NexLev (chứng minh kênh mới vẫn leo top ở phân khúc chất lượng cao).
     3. **Cổng Sàn Median 20 Tập & Chống Thoái Trào 10 Tập Mới (`Anti-Carter Decay Gate`):** Quét 25 video gần nhất của `3-5` kênh mục tiêu. **ĐÁNH RỚT** nếu `median < 75.000` view HOẶC `>= 50%` trong 10 video mới nhất tụt xuống `< 15.000` view.
     4. **Giếng Chủ Đề Đại Chúng Rộng (`100+` Đề Tài Tò Mò Lúc 11 Giờ Đêm) x Thời Lượng Nhân Tiền (`18-32 Phút`):** Đề tài phải khiến người bình thường nằm sofa bấm xem ngay (*"Scientists Finally Solved the Baltic Sea Anomaly"*, *"Something Weird Is Happening On Europa"*, *"Searching For A Town That Doesn't Exist"*), **CẤM tiêu đề sách giáo khoa hẹp** (*"Schrodinger Equation"*). Độ dài khóa ở **`18-32 phút`** để tối đa hóa quảng cáo giữa giờ (`mid-rolls`) và Smart TV RPM.
     5. **Đòn Bẩy Tái Sử Dụng Engine (`>= 75%` Dùng Chung Với `Shared Engine 1, 2, hoặc 3`):** Tuyệt đối không xây công nghệ lẻ chỉ dùng cho 1 kênh. Mỗi Engine xây `2-3` ngày trong lúc ngâm kênh phải mở khóa được **`4-5` kênh chị em** ở các ngách lân cận (mỗi kênh khóa `Brand Skin` riêng 100%).
     6. **Bài Test Tốc Độ 6 Tập Đầu (`Kill / Pivot / Double-Down`):** Đăng 6 tập đầu (cách 2 ngày/tập) với Moat đã bật sẵn -> đọc CTR, giữ chân `0:30` và AVD thật trong YouTube Studio để quyết định nhân bản sang kênh chị em tiếp theo.

### Bước 3 - Xuất Bảng Xếp Hạng Lạnh & Khóa Định Nghĩa Ngách
- Chỉ đề xuất **1 ngách số 1 duy nhất** cho Kênh tiếp theo (và tối đa 1 ngách phụ cho nhánh song song).
- Định nghĩa rõ thành 1 câu: **`1 Tệp khán giả + 1 Góc kể chuyện + 1 Định dạng hình ảnh cố định + Danh sách ranh giới CẤM làm`** rồi chạy `scripts/new-niche.ps1` (hoặc `.sh`) để tách nhánh Git riêng và chuyển sang `skill-topic-hunter` + `recreate-animation-style`.

---

## 2. Radar Bão Hòa & Cảnh Báo Sóng Tắt Kiếm Tiền (Chạy Định Kỳ Hàng Tháng)
Không bao giờ đoán ngách có đang bị bão hòa hay sắp bị YouTube quét *Inauthentic Content* hay không - đo thẳng bằng NexLev MCP:
1. **Đo độ bão hòa clone `< 90 ngày` (`search_niche_finder_channels`, `minScore: 0.73`, `limit: 100`):**
   - **XANH (`3-10` kênh `<90d` đạt `>=100K/tháng`):** Cầu mở rộng, vào thẳng.
   - **VÀNG (`15-35` kênh `<90d`):** Sóng đang lên, clone bắt đầu đông - **BẮT BUỘC nâng hạng đồ họa/3D/SFX lên 1 đời cao hơn đối thủ (`Originality == 5/5`)**, cấm vào bằng bản clone 2D rẻ.
   - **ĐỎ (`50-100+` kênh `<90d`, hoặc kênh mới đăng `20+` tập kẹt `<2K` views):** Cung đã đè chết cầu → **DỪNG / ĐỔI NGÁCH NGAY**.
2. **Đo sóng tắt kiếm tiền đối thủ (`check_channel_monetization` trên top `5-8` kênh dẫn đầu):**
   - `5/5` kênh dẫn đầu `isMonetized: true` → **XANH**.
   - Nếu `>= 2` kênh lớn cùng format bất ngờ đổi thành `isMonetized: false` hoặc ngưng đăng đột ngột giữa chuỗi view cao → **BÁO ĐỘNG ĐỎ** (YouTube đang quét format đó theo luật *Inauthentic Content* - lập tức nâng cấp định dạng hoặc kích hoạt sớm lộ trình đổi giọng người thật trong `skill-brand-armor`).
