---
name: skill-researcher
description: Shared Science & Historical Fact-Finder Worker (Worker #1 in YouTube Factory v2.0) used across all 5 US faceless channels (Sapienify, BodyBunch, Dizzy Cosmos, Subminded, Field Courier). Pulls 6-8 verified facts with real numbers, 2-3 myth-busters, named real experiments/studies, niche safety disclaimer, and 4-6 live authoritative source URLs before any script is drafted. Zero fabricated numbers allowed.
---

# `skill-researcher` — Thợ Nghiên Cứu Nguồn Thật (Dùng Chung 5 Kênh)

> **Vị trí trong bộ máy:** Chạy **TRƯỚC** `skill-script-<kênh>`. Biên kịch tuyệt đối chỉ được dùng con số, thí nghiệm, năm và trích dẫn nằm trong `00-RESEARCH-PACK` này — **CẤM tự bịa bất kỳ số liệu nào**.

## 1. Kho Nguồn Uy Tín Khóa Cứng Theo Từng Kênh
Chỉ lấy dữ liệu từ các nguồn học thuật, cơ quan khoa học và bách khoa chính thống dưới đây:
- **Acc 1 (`Sapienify` — Tiến hóa cơ thể) & Acc 2 (`BodyBunch` — Sinh học cơ thể):** `NIH / PubMed`, `Nature`, `Science`, `Johns Hopkins Medicine`, `Cleveland Clinic`, `Mayo Clinic`, `NHS`, `Smithsonian Human Origins`.
- **Acc 3 (`Dizzy Cosmos` — Vật lý & Vũ trụ):** `NASA` (`nasa.gov`), `NIST` (`nist.gov`), `CERN` (`home.cern`), `LIGO Caltech/MIT` (`ligo.caltech.edu`), `ESA`, `Physical Review Letters (APS)`, `NobelPrize.org`, `Feynman Lectures (Caltech)`.
- **Acc 4 (`Subminded` — Tâm lý & Triết lý):** `APA (American Psychological Association)`, `Harvard Health`, `Stanford Encyclopedia of Philosophy`, `PubMed Psychology`, tác phẩm gốc của tác giả (ghi rõ tên sách & năm xuất bản).
- **Acc 5 (`Field Courier` — Lịch sử chiến trận):** `Encyclopaedia Britannica`, `World History Encyclopedia`, `Smithsonian Magazine`, sử liệu gốc / khảo cổ học đã công bố (ghi rõ biên độ ước lượng nếu sử gia còn tranh luận).

## 2. Quy Trình 4 Bước Bắt Buộc
1. **Nhận đề bài:** Tiêu đề 70/30 + Khung kịch bản dự kiến (ví dụ: *7-Level Deep Dive* hoặc *N-Laws Countdown*).
2. **Tra cứu trực tiếp (`search_web`):** Tìm và kiểm chứng ít nhất **4–6 thí nghiệm / nghiên cứu có thật** (tên nhà khoa học, năm, viện/trường đại học, thiết bị đo thực tế, con số đo được).
3. **Bóc tách Cú Phá Hiểu Lầm (`Myth-Busters`):** Tìm **2–3 hiểu lầm phổ biến ở trường học** mà người lớn vẫn tin là đúng, kèm lời giải thích vật lý/sinh học thật sự bằng ngôn ngữ đời thường.
4. **Kiểm tra Chính sách YouTube Trực Tiếp (`Live Policy Check #1`):** Search `support.google.com/youtube` ngay trong ngày để đảm bảo chủ đề không chạm vùng cấm (*Inauthentic Content*, *Medical/Harmful Misinformation*, *COPPA Made for Kids*).

## 3. Định Dạng Đầu Ra Chuẩn (`projects/<ID>/00-RESEARCH-PACK-<ID>.md`)
Mọi gói nghiên cứu nộp cho `YT-Producer` và `skill-script-<kênh>` phải có đủ 5 mục:
1. **Core Paradox (Câu nghịch lý xương sống 1–2 câu):** Sự thật ngược đời giữ chân người xem suốt video.
2. **Verified Numeric Facts & Real Experiments (6–8 mục):** Mỗi mục ghi rõ: `[Năm · Nhà khoa học / Tổ chức] → Thí nghiệm cụ thể → Con số chính xác → Ý nghĩa bằng chữ đời thường`. Mục nào chưa xác minh được phải cắt bỏ ngay.
3. **School Myths vs. Real Science (2–3 cặp):** `"Ai cũng từng học ở trường là [X]... Thực tế thí nghiệm cho thấy [Y]."`.
4. **Authoritative Source Links (4–6 URL thật):** Dùng để dán thẳng vào phần Mô tả YouTube (tăng độ tin cậy `Education` và chống cờ *Inauthentic*).
5. **Live YouTube Policy Audit #1 Log:** Ngày kiểm tra + chính sách đã đối chiếu + kết luận `PASS` + câu lưu ý an toàn (nếu thuộc ngách sức khỏe/tâm lý).
