> **ARCHIVED 2026-12-19. History only, do not follow.** The current operating manual is `YOUTUBE_OS.md` at the repo root (its decisions log lists what replaced the rules and numbers in this file).

# SOP 18 SUBSYSTEMS — QUY TRÌNH TỪ CHỌN NICHE ĐẾN HỆ THỐNG YOUTUBE $200K

> **Đã được thay một phần bởi v6 (2026-12-16).** Về tái tạo phong cách, kiểm tra và duyệt: `skills/recreate-animation-style/` và `STYLE_SHEET.md` của từng kênh thắng file này. Không điểm số của model hay script nào là cổng đậu/rớt; chủ kênh tự duyệt Match Test, pilot và từng tập bằng cách xem bản mình và bản đối thủ nối tiếp nhau, có bật tiếng.

> ### **LAW #0 — THỊ TRƯỜNG QUYẾT ĐỊNH TẤT CẢ (ZERO GUESSING)**
> **Chúng ta KHÔNG tự đoán thế nào là hay hay cuốn.** Cách duy nhất biết khán giả thật sự muốn xem gì, thích nhịp nào và bấm vào cái gì là **đọc thẳng các video outlier/viral đang thắng trong ngách mình + ngách hàng xóm**, rồi kiểm chứng bằng **số thật trên kênh mình (`CTR`, `30s Hold`, `AVD`, `Views`)**. Mọi đề tài, kịch bản, hình ảnh 3D và âm thanh đều làm ra để giữ chân người xem lâu nhất bằng cách giải trí + giải thích rõ sự thật — dựa 100% trên bằng chứng thị trường, 0% tự suy diễn.

Tài liệu chuẩn hóa toàn bộ **18 phân hệ (13 khâu chính + 5 khâu phụ trợ)** cùng **bản đồ 7 Core Skills** cho nhóm phát triển đa ngách song song trên kho `yt-animation-factory`.

---

## 1. Bản Đồ 4 Phòng Ban & 7 Core Skills (Khớp 1:1 Với Kho GitHub)

| Phòng Ban | Phân Hệ (`18 Subsystems`) | Skill Lõi Đảm Trách | Đầu Ra Bắt Buộc |
| :--- | :--- | :--- | :--- |
| **Phòng 1 — Săn Kèo** | `Phụ E` (Khám phá), `Khâu 1` (Thẩm định ngách), `Khâu 2` (Săn chủ đề) | `skill-niche-validator` + `skill-topic-hunter` | Ngách đậu `10f10` (`3–10` đối thủ `<90d` ở `minScore 0.73`) + 10 đề tài `★★★` từ 4 nguồn NexLev (Outlier / Sweat Steal / Comment / Double Down) |
| **Phòng 2 — Đúc Khuôn Style & Thư Viện LEGO** | `Khâu 3` (Reverse-engineer, Match Test & Thư viện 8–10 cảnh LEGO 5/5) | `recreate-animation-style` | `niches/<slug>/STYLE_SHEET.md` đo tại `100% zoom` + clip **`5–13s Match Test`** đậu `>= 4.0 / 5.0` qua 3 Giám khảo mù (**🛑 Cổng Duyệt #0** — *không remake cả 20 phút đối thủ!*) + **quét trọn 20 phút outlier rút `8–10` khuôn cảnh LEGO tái sử dụng** nâng cấp bản sắc riêng (`Originality 5/5`) cho Tập #1 → Tập #100 |
| **Phòng 3 — Sản Xuất Tập Gốc** | `Khâu 4` (Fact + Kịch bản), `Khâu 5` (Voice), `Khâu 6–7` (Dựng hình + Render + Mix), `Khâu 8` (Title/Thumb), `Khâu 9` (QA & Bản quyền) | `skill-researcher` + `skill-script-humanizer` (**Swarm `Claude Opus 5.5 High`**) + `kich-ban-<slug>` + `lam-video-<slug>` + `skill-brand-armor` | `00-RESEARCH-PACK` → `01-SCRIPT` đậu `script_human_audit.py` (**🛑 Cổng Duyệt #1**) → `voice.wav` + `words.json` → `1080p` GPU render (`-14 LUFS`, `>250Hz` rõ giọng) + 3 Thumbnail `320×180` + Giám khảo mù `>= 4/5` (`Originality 5/5`) (**🛑 Cổng Duyệt #2**) |
| **Phòng 4 — Đăng Bài, Bắt Bệnh & Scale** | `Phụ A` (Nuôi kênh), `Khâu 10` (Đăng tay), `Khâu 11–12` (Đọc số & Phán định 10–15 tập), `Khâu 13` + `Phụ B–D` (Nhân bản & Giọng thật) | `skill-channel-doctor` + `skill-brand-armor` | Đăng tay `YouTube-First` (A/B 3 Thumbnail) → đọc số `48h / 7d` (`CTR < 4–5%` đổi Thumb/Title tại chỗ; `AVD/30s` thấp sửa vào skill kịch bản, cấm xóa đăng lại) → đủ `10–15` tập phán định **Double Down / Pivot / Drop** → có lãi YPP thuê ngay giọng Mỹ thật (`$50–$150/tập`) |

---

## 2. Quy Trình Đầu → Đuôi Ra 1 Video Hoàn Chỉnh (8 Bước + 3 Cổng Người Duyệt)

1. **Bước 1 — Săn đề tài (`skill-topic-hunter`):** Không bao giờ tự bịa chủ đề. Kéo từ 4 nguồn NexLev (`40–50%` outlier đối thủ, `20–30%` mượn góc ngách kế bên, `10–20%` đào câu hỏi từ bình luận, và **Double Down** khi kênh mình có tập chạm `>= 1.000` views). Chốt **1 chủ đề + 3 Tiêu đề + 3 ý tưởng Thumbnail** *trước* khi viết chữ nào.
2. **Bước 2 — Quét Đa Kênh Nổ (`Cross-Niche Winners Study`) & Tra cứu dữ kiện thật (`skill-researcher`):**
   - Trước khi viết Tập #1, kéo transcript + bình luận top của **`8–10` video đang thắng lớn trên nhiều kênh khác nhau trong cùng ngách** (`NexLev`) lưu vào `niches/<slug>/NICHE_WINNERS_STUDY.md` (học *Virality Skeleton*: khung nghịch lý, nhịp hook `0–30s`, bậc thang nhận thức — không bao giờ học mù từ 1 kênh duy nhất).
   - Chạy `skill-researcher` (`search_web` nguồn sơ cấp NASA/NIST/APS/LIGO/Britannica) khóa `00-RESEARCH-PACK.md`. Biên kịch **cấm tự bịa số liệu**.
3. **Bước 3 — Viết kịch bản như người thật (`kich-ban-<slug>` + `skill-script-humanizer`):** Mở **Antigravity Swarm (`Claude Opus 5.5 High`)** viết kịch bản gốc `100%` nằm chặt trong hộp dữ kiện `00-RESEARCH-PACK` + nhịp kể của `NICHE_WINNERS_STUDY` → qua máy kiểm `script_human_audit.py` (`0` văn mẫu AI) + đối chiếu lại từng con số khoa học.
   - **Bước 3.2 — Đối Chiếu Thiếu Hụt, Đúc Asset Tức Thì & Audit Asset 5 Trục (`Asset Gap Diff → Forge → 5-Axis Audit`):** Ngay khi xong bản phân cảnh `03-HINH`, hệ thống tự đối chiếu từng beat kịch bản với kho `BUILT` trong `channel-os.json`: beat nào có asset giải thích chuẩn → **`REUSE ($0)`**; beat nào thiếu → tự mở subagent `Asset-Builder` (cấp Design Tokens khóa + Fact thật từ `00-RESEARCH-PACK`, trần `3–5` asset mới/tập sau Tập #1) code & render ảnh `1080p` thật → **chấm mù bắt buộc 5 trục** (*Hợp gu thị trường & điểm Virality `>= 4.0` · Khớp Brand/Bảng màu `>= 4.0` · Nguyên bản `Originality == 5/5` · Đúng khoa học `>= 4.5` · Độ sắc nét `100% zoom >= 4.0`*). Rớt trục nào đúc lại ngay; đậu mới ghi điểm scorecard vào Kho Asset live!
   - **Bước 3.5 — Bài Stress Test Sống `35 Giây` Trên Kịch Bản Gốc (Nằm Trong Cổng Duyệt #1):** Tuyệt đối **KHÔNG remake thêm video đối thủ** và **KHÔNG render thẳng 15 phút mù**. Thu giọng thật `0:00–0:35` của chính Tập #1 + dựng sống `3–4` asset chủ lực **chuyển động thật (`30fps` WebGL 3D + Optical CAD + chuyển cảnh + SFX `>250Hz / -14 LUFS`)** → đo tốc độ render thực tế → chạy 3 Giám khảo chấm mù (`Craft >= 4.0`, `Originality == 5/5`, kiểm khớp vật lý từng chữ). Clip `35s` đậu sẽ dùng làm luôn `35s` mở đầu của Tập #1 (0 công thừa!).
   - 👉 **🛑 CỔNG DUYỆT #1 (Người duyệt ~3 phút):** Xem **Video Stress Test sống `35s` gốc** + **Tiêu đề** + **3 Thumbnail `320×180`** → gật đầu rồi mới render trọn tập 15 phút.
4. **Bước 4 — Thu giọng & đồng hồ từ vựng:** Thu 1 chất giọng ổn định xuyên kênh (`voice.wav`) + chạy Whisper lấy mốc từng mili-giây (`words.json`).
5. **Bước 5 — Dựng hình thuần code bằng Thư Viện Cảnh LEGO `5/5`, Render GPU & Mix âm thanh (`lam-video-<slug>`):**
   - **Luật Thư Viện Cảnh LEGO (Chìa khóa scale 10× tốc độ):** Không bao giờ remake cả 20 phút video đối thủ và cũng không code cảnh dùng 1 lần vứt đi. Từ bản quét trọn 20 phút outlier, rút đúng **`8–10` khuôn cảnh LEGO có tham số** (Thẻ chương, So sánh Myth/Reality, Sơ đồ thí nghiệm, Hình học động, Lưới 3D WebGL, Bộ đếm số liệu, Thang tổng kết...) và **nâng cấp thành bản sắc riêng `Originality == 5/5`** (nền/bảng màu/font riêng, 3D WebGL, SFX vật lý sạch bản quyền, dấu ấn thương hiệu riêng để không ai nhầm với đối thủ!). Tập #1 đúc sẵn 8–10 mảnh LEGO này (duyệt trước 30s Brand Showcase ở Cổng #1); từ **Tập #2 → Tập #100** chỉ cần lắp ghép lại các mảnh LEGO với dữ liệu & `words.json` mới!
   - Dựng cảnh tất định 100% theo `frame` trên `Remotion + Canvas 2D / Three.js` (ưu tiên render GPU cục bộ `--gl=angle` trước).
   - **Luật bảo vệ Colab CU:** Nếu dùng Google Colab GPU cho tập dài `15–25 phút`, **BẮT BUỘC** gọi `from google.colab import runtime; runtime.unassign()` ngay khi chép xong output (hoặc bấm `Runtime → Disconnect and delete runtime` ngay lập tức) — tuyệt đối không bỏ treo đốt Compute Units!
   - Mix âm thanh chuẩn broadcast: mọi nhạc/SFX phải thấp hơn giọng nói **`>= 18 dB`** mỗi câu và **`>= 14 dB`** trong từng lát `0,05s` trên `250 Hz`; khóa **`-14.0 LUFS / <= -1.0 dBTP`** qua `192 kHz` oversampled limiter, giữ đuôi `1,2–1,5s` sau chữ cuối.
6. **Bước 6 — Đóng gói 3 Thumbnail `320×180` & Giáp bản quyền (`skill-brand-armor`):** Vẽ 3 phương án Thumbnail đọc rõ trong `0,5s` ở cỡ điện thoại `320×180` (`WCAG >= 8:1`) + lưu kho file dự án gốc chống kiện/clone DMCA.
7. **Bước 7 — Kiểm lỗi lạnh bởi Giám khảo mù:** Cắt ảnh `100% zoom` + `Màu & Đen Trắng` + dải chuyển động `40 frame` đưa cho các sub-agent chấm mù độc lập (không gửi ghi chú người code) → sửa cho tới khi mọi trục đạt **`>= 4.0 / 5.0`**, riêng tập gốc **`Originality == 5.0 / 5.0`**.
   - 👉 **🛑 CỔNG DUYỆT #2 (Người duyệt ~5 phút):** Xem video hoàn chỉnh + 3 Thumbnail → gật đầu chốt xuất xưởng.
8. **Bước 8 — Đăng tay `YouTube-First` & Bắt bệnh sau `48h / 7 ngày` (`skill-channel-doctor`):**
   - Người thật đăng tay trên YouTube trước (bật A/B *Test & Compare* 3 Thumbnail, tick `Altered/Synthetic Content` nếu dùng giọng AI).
   - Sau `48h` & `7 ngày` đọc số thật từ YouTube Studio / NexLev OAuth:
     - **CTR thấp (`< 4–5%`):** Lỗi vỏ ngoài → **chỉ đổi Thumbnail & Tiêu đề tại chỗ**, cấm xóa đăng lại!
     - **Giữ chân thấp (`30s đầu` hoặc `AVD < 35–40%`):** Lỗi ruột → **cập nhật luật sửa thẳng vào `kich-ban-<slug>`** cho các tập kế tiếp!
     - **Đủ `10–15` tập:** Có tập nổ `>= 1K` views → **Double Down** 3–5 tập cùng góc; chết hẳn `0` impressions → cắt lỗ quay lại `skill-niche-validator`.

---

## 3. Checklist Bắt Buộc Cho Mỗi Nhánh Ngách Mới (`niche/<slug>`)

- [ ] **Bước 1 (`Phụ E + Khâu 1`):** Chạy `skill-niche-validator` (NexLev `limit: 100, minScore: 0.73`), tách nhánh `niche/<slug>` bằng `scripts/new-niche.ps1` (hoặc `.sh`).
- [ ] **Bước 2 (`Khâu 2`):** Chạy `skill-topic-hunter`, lập file chống trùng & 10 đề tài `★★★`.
- [ ] **Bước 3 (`Khâu 3`):** Chạy `recreate-animation-style` soi `100% zoom`, đo mã màu Hex thật, hoàn thành `niches/<slug>/STYLE_SHEET.md`.
- [ ] **Bước 4 (`Khâu 3`):** Xuất **`5–13s Side-by-Side Match Test`** đậu `>= 4.0 / 5.0` ở cả 3 Giám khảo chấm mù (chỉ khóa độ sắc nét, không remake cả video 20p đối thủ!) → **🛑 Dừng chờ duyệt Cổng #0**.
- [ ] **Bước 5 (`Khâu 3–5`):** Quét đa kênh **`8–10` video nổ trong ngách (`NICHE_WINNERS_STUDY.md`)** + lập **Kho Asset Tích Lũy (`Channel OS` — 100% ảnh render `1080p` thật, CẤM vẽ nháp clipart, đúc dần theo kịch bản `Just-In-Time`)** → viết Tập Gốc #1 bằng **Swarm `Claude Opus 5.5 High`** chặt theo `00-RESEARCH-PACK` → **chạy Stress Test sống `35 giây` kịch bản gốc (`3–4` asset chuyển động + giọng thật + SFX + `Originality 5/5`)** → **🛑 Cổng Duyệt #1** (duyệt clip `35s` + Title + 3 Thumb `320×180`) → mới thu trọn giọng & render full.
- [ ] **Bước 6 (`Khâu 6–9`):** Xuất full `1080p` (`-14 LUFS`, tắt Colab runtime nếu dùng) + 3 Thumbnail `320×180` + đậu Giám khảo chấm mù (`Originality 5/5`) + lưu kho file gốc DMCA (**🛑 Cổng #2**).
- [ ] **Bước 7 (`Khâu 10–12`):** Đăng tay `YouTube-First`, đọc số `48h / 7d` bằng `skill-channel-doctor`, chạy đủ nhịp `10–15` tập đầu.

---

## 4. Kiến Trúc 8 Phân Hệ Pure-AdSense `$200K/Tháng` & Vòng Lặp Dual-Stream (`Market + Own Data`)

> **Bản thiết kế đầy đủ bằng tiếng Anh:** Xem [`docs/SYSTEM-ARCHITECTURE-200K.md`](./SYSTEM-ARCHITECTURE-200K.md).

Mỗi nhánh ngách (`niche/<slug>`) vận hành như **1 dây chuyền 5 Agent độc lập** (`Station 1: Dual-Stream Radar & Doctor` → `Station 2: Fact Researcher` → `Station 3: Swarm Claude Opus 5.5 Scriptwriter` → `Station 4: Vault Forger & GPU Renderer` → `Station 5: Blind QA & Brand Armor`), học song song liên tục từ **cả 2 luồng dữ liệu suốt đời kênh** (ghi vào `niches/<slug>/dna.json` & `niches/<slug>/experiments.json`):

1. **Stream A — Luồng Thị Trường Sống Hàng Tuần (`Exploration` qua NexLev):**
   - Mỗi Chủ Nhật quét `youtube_channel_outliers` (`>= 3x`), `get_video_ab_tests` (thu hoạch miễn phí mẫu Thumbnail thắng A/B của đối thủ), transcript + frame `fps=2` của các tập nổ mới, tốc độ mọc clone `<90d` (`minScore: 0.73`) và trạng thái kiếm tiền (`check_channel_monetization` + `editingVoice: ["ai"]`).
2. **Stream B — Luồng Dữ Liệu Studio Chính Chủ (`Exploitation` qua YouTube Studio OAuth):**
   - Kéo `Browse CTR`, đường cong giữ chân `0:00–0:30` & toàn bài, **`Video Polaris = Watch Minutes per Impression (CTR × AVD phút)`**, `Returning Viewers %`, **RPM thật theo từng trụ chủ đề & độ dài** (`get_my_revenue_report`), tỷ lệ khán giả Mỹ/Tier-1 (`get_my_geography_report`) và tỷ lệ xem trên Smart TV / Mobile (`get_my_device_report`).
3. **3 Đồng Hồ Tiến Hóa Darwin (`Ceteris Paribus` — Đổi Đúng 1 Biến / Lần):**
   - **Fast Clock (`48h–72h`, `>= 2K–5K` imps):** Chốt Thumbnail thắng A/B *Test & Compare*; chỉ đổi Title/Thumb tại chỗ nếu `CTR < 4.5%` (cấm xóa đăng lại).
   - **Weekly Clock (Chủ Nhật):** Đồng bộ `Stream A + Stream B`, ghi mốc rớt giữ chân `T+7d` vào `experiments.json`, kích hoạt ngay `3–5` tập **Double Down** nếu có tập vượt `>= 2x–3x` median kênh (cấm đập bỏ SOP kịch bản chỉ vì `n = 1` tập lạnh).
   - **Slow Clock (Mỗi `4–5` tập / Hàng tháng):** Tính phễu chuyển đổi 5 bước → bắt đúng **1 điểm nghẽn hẹp nhất** → đột biến **đúng 1 biến duy nhất (`Ceteris Paribus`)** trong `dna.json` / Skill, giữ tỷ lệ **70% Nhân bản DNA đã thắng / 30% Đĩa thạch thử nghiệm (`Petri Dish`)**, và **tự động lùi về `V(x-1)` (`Auto-Backtrack`)** nếu Polaris tụt.
4. **Scale Đa Kênh Lên `$200.000/Tháng` Pure AdSense (`6–8` Kênh × `$25K–$35K/Tháng`):**
   - **Chia Sẻ Gen Thắng Chéo Ngách (`genome/winning_genes.json` trên `main`):** Mọi gen thắng đã kiểm chứng đủ cỡ mẫu (`n >= 4` tập hoặc `>= 5.000` imps) từ nhánh của bạn hoặc nhóm bạn đều được PR về `main/genome/` để cấy sang các kênh khác (**Bacterial Conjugation**).
   - **Ngăn Khoang AdSense (`Max 2 Kênh / 1 Thực Thể AdSense Sạch + IP/Profile Tách Biệt`):** Chống cháy lan tuyệt đối ở quy mô `$200K/tháng`.
   - **Cổng Lên Đời Đội Quân Bot 24/7 (`YT-Bots` — VPS Riêng Biệt 100%):** Giai đoạn 0–1 chạy bằng Antigravity Subagents + `/swarm` + `/schedule`; ngay khi Kênh #1–#2 chứng minh được Polaris qua `10–15` tập + bật YPP có lãi ổn định, đóng gói đúng 5 Station Skills lên VPS YouTube riêng để chạy tự động 24/7 xuyên `6–8` kênh.
