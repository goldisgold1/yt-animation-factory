---
name: skill-topic-hunter
description: Shared 4-Source YouTube Topic & Outlier Hunting Skill (Subsystem 2 in yt-animation-factory). Never invents topics from thin air. Pulls proven high-demand video ideas using NexLev MCP across 4 strict buckets: 40-50% fresh competitor outliers (youtube_channel_outliers), 20-30% adjacent-niche Sweat Steal (video_lab_idea_engine), 10-20% top viewer comment mining (youtube_video_comments), and immediate Double Down repeats once our own channel gets its first 1K+ breakout. Enforces anti-duplicate checks and 5-point star scoring before handing topics to skill-researcher + Claude Opus scriptwriter.
---

# `skill-topic-hunter` - Săn Chủ Đề Có Nhu Cầu Thật Từ 4 Nguồn (Subsystem 2)

> **Read first (2026-12-18, owner): rank by reach, hunt the top 1% by measurement.** Every queue is built with `references/TOP-1-PERCENT-SCAN.md`: five tests (5x outlier, repeated on a second channel, small channels too, alive in the last 6 months, an open angle from comments), proven big topics for 70% of episodes and cheap bets for 30%, never gap-picking (worlds nobody covered usually mean few people care).

> ### **LAW #0 - CONTINUOUS DUAL-STREAM LEARNING (`Market + Own Data` Mãi Mãi Song Hành)**
> **Station 1 của dây chuyền 5 Agent:** Trước mỗi phiên săn đề tài, BẮT BUỘC đọc **`niches/<slug>/dna.json`** + **`niches/<slug>/experiments.json`** + **`genome/winning_genes.json`**. Kết hợp song song **Stream A (Thị trường sống trên NexLev)** và **Stream B (Số Studio thật của kênh mình)**:
> - **70% lịch đăng = Reproduction (Nhân bản DNA đã thắng):** Đánh tiếp các khung chủ đề & góc cảm xúc đang có `Watch Minutes / Impression` + `RPM` cao nhất.
> - **30% lịch đăng = Petri Dish (Đĩa thạch đột biến 1 biến):** Thử các góc outlier `3x+` mới toanh vừa nổ trên thị trường hoặc từ `genome/winning_genes.json` mà không phá kênh chính.

> **Luật sắt (Guru Module 5 + `yt_data.py` Khâu 2):** **TUYỆT ĐỐI KHÔNG tự ngồi bịa ý tưởng từ đầu mình.** Mọi tập phim phải xuất phát từ một tín hiệu nhu cầu thật đo được trên thị trường, sau đó bẻ góc 100% độc bản (0% sao chép 1:1 tiêu đề hay câu chữ đối thủ).

---

## 1. Bốn Nguồn Săn Chủ Đề Khóa Cứng (Theo Đúng Tỷ Trọng)

| Tỷ trọng | Nguồn dữ liệu | Công cụ NexLev MCP gọi trực tiếp | Luật lọc & Cách bẻ sang tập gốc của mình |
| :---: | :--- | :--- | :--- |
| **`40-50%`** | **Nguồn #1: Competitor Latest Outliers** *(Ăn chắc nhất)* | `youtube_channel_outliers` trên 3-5 kênh đối thủ lõi trong ngách | Lọc video **mới đăng trong `2-30 ngày`** có **`Outlier >= 3x-15x`** (ưu tiên mới dưới 7 ngày nếu bắt trend). Rút đúng **nghịch lý / cảm xúc lõi**, sau đó **đổi sang 1 hiện tượng / nhân vật hàng xóm** chưa bị đối thủ khai thác (vd: đối thủ nổ *"Speed of Light Was NEVER About Light"* → bẻ sang *"Gravity Was NEVER a Force"*). |
| **`20-30%`** | **Nguồn #2: Neighboring "Sweat Steal"** *(Module 5.5)* | `video_lab_idea_engine` (`minOutlierScore: 5`, `faceless: true`, `language: "en"`, `audience: "western"`, `format: "long"`, `startDate` 60 ngày gần nhất) | Quét các ngách hàng xóm cùng tệp người xem (vd: khoa học tổng quát, kỹ thuật, lịch sử) tìm cấu trúc tiêu đề thắng → xóa từ khóa ngách cũ thay bằng `[X]`, `[Y]`, `[Z]` → lắp đối tượng của ngách mình vào. |
| **`10-20%`** | **Nguồn #3: Top Viewer Comment Mining** *(Module 5.4)* | `youtube_video_comments` trên 2-3 video triệu view của đối thủ | Đọc top 50-100 bình luận được nhiều tim nhất: gom thẳng các câu hỏi khán giả tự đòi xem (*"Thế còn X thì sao?"*, *"Giải thích Y đi!"*), lý do họ khen/sub và những chỗ họ chê video đối thủ thiếu để làm hay hơn. |
| **Bắt buộc trước khi làm Thumb** | **Nguồn #3.5: Competitor A/B Test Spy** *(Active Learning)* | `get_video_ab_tests` trên các tập outlier đối thủ (`Carter`, `Mr Space`, v.v.) | Soi thẳng **Thumbnail & Tiêu đề nào THẮNG thật trong bài A/B Test YouTube của đối thủ** (dữ liệu click thật, không đoán mò) để khóa cấu trúc vỏ ngoài. |
| **Vòng Lặp Học Chủ Động Hàng Tuần** | **Weekly Niche Intel Sync** *(Chống đóng băng kiến thức)* | Quét lại top `5-8` kênh dẫn đầu ngách mỗi tuần (`youtube_channel_outliers` `<14d` + `get_video_ab_tests` + `check_channel_monetization`) | Ghi nối phát hiện mới vào `niches/<slug>/NICHE_WINNERS_STUDY.md` + `channel-os.json` để hệ thống liên tục cập nhật hook/thumbnail/định dạng mới nhất của thị trường. |
| **Ưu tiên tuyệt đối khi kích hoạt** | **Nguồn #4: Own-Channel Double Down** *(Module 5.7-5.8)* | `get_my_top_videos` + YouTube Studio | Ngay khi kênh mình có **tập đầu tiên bật lên `>= 1.000 - 10.000+` views** (vượt hẳn mức trung bình kênh) → **tạm dừng lịch cũ, lập tức đẻ ngay `3-5` tập mới** xoay quanh đúng góc cảm xúc & từ khóa của tập vừa thắng (kịch bản mới 100%, chất lượng bằng hoặc hơn!). |

---

## 2. Bộ Lọc 5 Sao Chống Đề Tài Rác (`★` → `★★★`)

Chỉ chốt sản xuất ngay các chủ đề đạt **`★★★` (đậu đủ 5/5 câu hỏi)**:
1. **Không trùng 1:1:** Đã đối chiếu với `references/DOI-THU-<NGACH>.txt` và thư mục `projects/` của kênh (0% trùng bài đối thủ vừa đăng y hệt, 0% trùng bài cũ của mình).
2. **Đủ đất sống & Không dính bản quyền IP:** 0% nhân vật Marvel/Disney/Game có bản quyền hãng phim; không chạm vùng cấm chính sách YouTube (*Medical/Harmful Misinformation*, *Made for Kids*).
3. **Nằm trọn trong khung hình mà Studio Code vẽ đẹp nhất:** 100% có thể minh họa trực quan bằng bộ khuôn cảnh code của ngách (`studio/src/<ngach>/`) mà không cần quay thực tế hay phụ thuộc ảnh AI tĩnh.
4. **Đậu Phép Thử `11-PM Couch-Click Broad-TAM` & Khớp Thời Lượng Không Độn Trong `niches/<slug>/dna.json`:**
   - **CẤM TUYỆT ĐỐI tiêu đề sách giáo khoa / đề thi hẹp** (vd: *"Schrodinger Equation"*, *"Planck Length"* - đã kiểm chứng trên Carter làm `6/10` tập tụt thẳng xuống `5K-14K` views!). Đề tài bắt buộc là **dị thường / bí ẩn / ngộ nhận đại chúng** mà người bình thường nằm sofa lúc 11 giờ đêm bấm ngay (*"Scientists Finally Solved the Baltic Sea Anomaly"*, *"Something Weird Is Happening On Europa"*, *"Searching For A Town That Doesn't Exist"*, *"Space Misconceptions Most People Still Believe"*).
   - **0% khung B2B / Self-help (`"How To / Tips / Steps"` - đã kiểm chứng `0/59` trên 59 siêu outlier `100K-106M` views!).** Chủ đề bắt buộc thuộc 1 trong 5 khung YouTube Browse thật: *Đập Vỡ Ngộ Nhận (Myth-Break)* · *Cực Hạn / Độc Nhất (Superlative Stakes)* · *Khoảng Trống Tò Mò Cụ Thể (Concrete Curiosity Gap)* · *Cơ Chế Ẩn / Hậu Trường (Hidden Mechanism)* · *Bản Đồ Toàn Cảnh (Complete-Map)*.
   - Có đủ dữ kiện thật kiểm chứng bởi `skill-researcher` cho đúng dải thời lượng **zero-filler** đo được trong `niches/<slug>/dna.json` của từng kênh (thời lượng do `STYLE_SHEET.md` của kênh và câu chuyện quyết định; tuyệt đối không kéo dài độn chữ).
5. **Chuẩn Vỏ Ngoài YouTube Thuần (`Title 32-55 ký tự` + `Visual-Anomaly Thumbnail 0-3 từ`):**
   - **Tiêu đề:** Dồn cú đấm tò mò vào `45 ký tự` đầu tiên (trung bình thị trường `43,3` ký tự; không ép nhồi số nếu không phải dạng danh sách).
   - **Thumbnail (`320×180`):** **1 vật thể / dị thường thị giác duy nhất**, tối đa **`0-3` từ** và **TUYỆT ĐỐI KHÔNG lặp lại chữ đã có trên Tiêu đề**. Luôn thiết kế **3 concept khác hẳn nhau** để chạy A/B *Test & Compare* gốc của YouTube.

---

## 3. Batch 5-8 Episode Queue Rule (`TOPIC_QUEUE.md`) & Định Dạng Đầu Ra

- **Batch 5-8 Episode Queue (Chống Lãng Phí 20 Phút/Tập):** Chỉ chạy full 4-nguồn NexLev **1 lần cho mỗi 5-8 tập** để khóa danh sách xếp hạng trong `niches/<slug>/TOPIC_QUEUE.md`. Với các tập tiếp theo (`EP-02`, `EP-03`...), lấy thẳng đề tài kế tiếp từ `TOPIC_QUEUE.md` và chỉ quét nhanh 2 phút các outlier nóng `<7 ngày` (chừa `20%` ô Buffer để chèn trend nóng).
- **Đầu ra bắt buộc mỗi đợt batch hunt:** Lưu `niches/<slug>/TOPIC_QUEUE.md` gồm **8-10 đề tài ứng viên** theo đúng 6 cột:
  `# | Nguồn (#1/#2/#3/#4) | Video gốc truyền cảm hứng (Link + Views + Outlier) | Tiêu đề 70/30 cho kênh mình | Chữ Thumbnail (1-3 từ) | Hạng (★-★★★)`
- Sau khi người duyệt chọn 1 đề tài + 3 Thumbnail ở Gate A (`30s`) -> chuyển thẳng sang **`skill-researcher`** (lấy nguồn thật) -> **`kich-ban-<slug>`** (viết & cắt gọn kịch bản trực tiếp + `script_human_audit.py`).


---

## Mandatory Packaging-First & Community-Poll Gate (Top 1% Rule)

1. **Packaging-First BEFORE Writing Any Script (`Veritasium / MrBeast / Carter` Law):**
   - **NEVER** hand a topic to `skill-researcher` or Claude Opus to write the script until we first produce **[1 Winning Title + 3 Edge-to-Edge Thumbnails]** and pass **Gate A (Unlabeled 9-Card Dark-Mode Home Feed Test vs. 6 real niche winners at 320x180, then the owner's pick of topic and thumbnail)**.
   - If a topic sounds smart in text but cannot produce an instant 0.5-second scroll-stopping thumbnail, **pivot the angle or kill the topic immediately at `$0` cost**.
2. **Weekly Community-Tab Poll Pre-Validation (Post-Launch):**
   - Once the channel is live, post **1 weekly Community Poll** pitching 3 candidate outlier concepts so real returning viewers vote on the highest-curiosity topic before we produce it.
