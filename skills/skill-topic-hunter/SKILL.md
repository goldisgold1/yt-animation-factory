---
name: skill-topic-hunter
description: Shared 4-Source YouTube Topic & Outlier Hunting Skill (Subsystem 2 in yt-animation-factory). Never invents topics from thin air. Pulls proven high-demand video ideas using NexLev MCP across 4 strict buckets: 40-50% fresh competitor outliers (youtube_channel_outliers), 20-30% adjacent-niche Sweat Steal (video_lab_idea_engine), 10-20% top viewer comment mining (youtube_video_comments), and immediate Double Down repeats once our own channel gets its first 1K+ breakout. Enforces anti-duplicate checks and 5-point star scoring before handing topics to skill-researcher + Claude Opus scriptwriter.
---

# `skill-topic-hunter` — Săn Chủ Đề Có Nhu Cầu Thật Từ 4 Nguồn (Subsystem 2)

> ### **LAW #0 — THỊ TRƯỜNG QUYẾT ĐỊNH TẤT CẢ (ZERO GUESSING)**
> **Chúng ta KHÔNG tự đoán khán giả thích gì.** Mọi ý tưởng video chỉ được chọn khi có **bằng chứng từ video viral/outlier thật** trong ngách mình hoặc ngách hàng xóm (hoặc bình luận thật nhiều like) — rồi làm hay hơn, rõ hơn và nguyên bản hơn để giữ chân người xem.

> **Luật sắt (Guru Module 5 + `yt_data.py` Khâu 2):** **TUYỆT ĐỐI KHÔNG tự ngồi bịa ý tưởng từ đầu mình.** Mọi tập phim phải xuất phát từ một tín hiệu nhu cầu thật đo được trên thị trường, sau đó bẻ góc 100% độc bản (0% sao chép 1:1 tiêu đề hay câu chữ đối thủ).

---

## 1. Bốn Nguồn Săn Chủ Đề Khóa Cứng (Theo Đúng Tỷ Trọng)

| Tỷ trọng | Nguồn dữ liệu | Công cụ NexLev MCP gọi trực tiếp | Luật lọc & Cách bẻ sang tập gốc của mình |
| :---: | :--- | :--- | :--- |
| **`40–50%`** | **Nguồn #1: Competitor Latest Outliers** *(Ăn chắc nhất)* | `youtube_channel_outliers` trên 3–5 kênh đối thủ lõi trong ngách | Lọc video **mới đăng trong `2–30 ngày`** có **`Outlier >= 3x–15x`** (ưu tiên mới dưới 7 ngày nếu bắt trend). Rút đúng **nghịch lý / cảm xúc lõi**, sau đó **đổi sang 1 hiện tượng / nhân vật hàng xóm** chưa bị đối thủ khai thác (vd: đối thủ nổ *"Speed of Light Was NEVER About Light"* → bẻ sang *"Gravity Was NEVER a Force"*). |
| **`20–30%`** | **Nguồn #2: Neighboring "Sweat Steal"** *(Module 5.5)* | `video_lab_idea_engine` (`minOutlierScore: 5`, `faceless: true`, `language: "en"`, `audience: "western"`, `format: "long"`, `startDate` 60 ngày gần nhất) | Quét các ngách hàng xóm cùng tệp người xem (vd: khoa học tổng quát, kỹ thuật, lịch sử) tìm cấu trúc tiêu đề thắng → xóa từ khóa ngách cũ thay bằng `[X]`, `[Y]`, `[Z]` → lắp đối tượng của ngách mình vào. |
| **`10–20%`** | **Nguồn #3: Top Viewer Comment Mining** *(Module 5.4)* | `youtube_video_comments` trên 2–3 video triệu view của đối thủ | Đọc top 50–100 bình luận được nhiều tim nhất: gom thẳng các câu hỏi khán giả tự đòi xem (*"Thế còn X thì sao?"*, *"Giải thích Y đi!"*) và những chỗ họ chê video đối thủ thiếu để làm hay hơn. |
| **Ưu tiên tuyệt đối khi kích hoạt** | **Nguồn #4: Own-Channel Double Down** *(Module 5.7–5.8)* | `get_my_top_videos` + YouTube Studio | Ngay khi kênh mình có **tập đầu tiên bật lên `>= 1.000 – 10.000+` views** (vượt hẳn mức trung bình kênh) → **tạm dừng lịch cũ, lập tức đẻ ngay `3–5` tập mới** xoay quanh đúng góc cảm xúc & từ khóa của tập vừa thắng (kịch bản mới 100%, chất lượng bằng hoặc hơn!). |

---

## 2. Bộ Lọc 5 Sao Chống Đề Tài Rác (`★` → `★★★`)

Chỉ chốt sản xuất ngay các chủ đề đạt **`★★★` (đậu đủ 5/5 câu hỏi)**:
1. **Không trùng 1:1:** Đã đối chiếu với `references/DOI-THU-<NGACH>.txt` và thư mục `projects/` của kênh (0% trùng bài đối thủ vừa đăng y hệt, 0% trùng bài cũ của mình).
2. **Đủ đất sống & Không dính bản quyền IP:** 0% nhân vật Marvel/Disney/Game có bản quyền hãng phim; không chạm vùng cấm chính sách YouTube (*Medical/Harmful Misinformation*, *Made for Kids*).
3. **Nằm trọn trong khung hình mà Studio Code vẽ đẹp nhất:** 100% có thể minh họa trực quan bằng bộ khuôn cảnh code của ngách (`studio/src/<ngach>/`) mà không cần quay thực tế hay phụ thuộc ảnh AI tĩnh.
4. **Đủ chiều sâu cho video dài `12–25 phút`:** Có ít nhất `5–8` dữ kiện / thí nghiệm / mốc lịch sử kiểm chứng được bởi `skill-researcher`.
5. **Tóm gọn lên Thumbnail `320×180` được bằng `1–3` từ cực mạnh:** Nhìn lướt `0,5 giây` trên điện thoại hiểu ngay câu hỏi nghịch lý.

---

## 3. Lịch Chạy Cuốn Chiếu 2 Tuần & Định Dạng Đầu Ra

- **Không bao giờ lên lịch cứng quá 2 tuần** (`Living-Document Rule`): chừa `20%` ô trống (*Buffer*) để nhét ngay `Outlier` nóng mới xuất hiện trong `48 giờ`.
- **Đầu ra bắt buộc mỗi phiên săn:** Cập nhật `references/DOI-THU-<NGACH>.txt` + trình bảng **10 đề tài ứng viên** theo đúng 6 cột:
  `# | Nguồn (#1/#2/#3/#4) | Video gốc truyền cảm hứng (Link + Views + Outlier) | Tiêu đề 70/30 cho kênh mình | Chữ Thumbnail (1–3 từ) | Hạng (★–★★★)`
- Sau khi người duyệt chọn 1 đề tài → chuyển thẳng sang **`skill-researcher`** (lấy nguồn thật) → **`skill-script-humanizer`** (gọi Swarm worker **Claude Opus 5.5 High** viết kịch bản).
