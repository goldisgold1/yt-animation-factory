# YouTube Animation Style Factory (`yt-animation-factory`)

> **Start here: `YOUTUBE_OS.md`** (the one operating manual: channel board, subsystems, checklists, owner rules, decisions log). Older maps are in `docs/archive/`.


> **Đã được thay một phần bởi v6 (2026-12-16).** Về tái tạo phong cách, kiểm tra và duyệt: `skills/recreate-animation-style/` và `STYLE_SHEET.md` của từng kênh thắng file này. Không điểm số của model hay script nào là cổng đậu/rớt; chủ kênh tự duyệt Match Test, pilot và từng tập bằng cách xem bản mình và bản đối thủ nối tiếp nhau, có bật tiếng.

Kho bộ máy **Reverse-Engineer 95–99% bất kỳ kênh hoạt hình 2.5D / 3D YouTube nào** và sản xuất tập gốc 100% chống quét AI (`Inauthentic Content`) & chống bị clone.  
Tương thích sẵn với cả **Antigravity** (`~/.gemini/config/skills/`) và **Claude Code** (`~/.claude/skills/`) trên **Windows, macOS và Linux**.

---

## 1. Kiến Trúc Kho Dự Án (Thiết kế riêng để nhiều người chia Branch làm nhiều Niche)

```text
yt-animation-factory/
├── plugin.json                              # Manifest chuẩn Antigravity Plugin
├── scripts/
│   ├── install-skills.ps1 / .sh             # Cài 1 lệnh toàn bộ skills vào Antigravity & Claude Code
│   └── new-niche.ps1 / .sh                  # Tạo nhánh Git + khung skill & studio riêng cho Niche mới
├── skills/
│   ├── skill-niche-validator/               # [CORE — Khâu E & 1] Quét & thẩm định ngách cứng chuẩn 10f10 trên NexLev
│   ├── skill-topic-hunter/                  # [CORE — Khâu 2] Săn chủ đề từ 4 nguồn (Outlier / Sweat Steal / Comment / Double Down)
│   ├── recreate-animation-style/            # [CORE — Khâu 3] Skill mẹ 12 bước bóc tách bất kỳ kênh đối thủ mới nào
│   ├── skill-researcher/                    # [CORE — Khâu 4a] Thợ tra cứu nguồn thật & kiểm tra chính sách YouTube
│   ├── skill-script-humanizer/              # [CORE — Khâu 4b] Nhịp sóng văn người thật + Swarm Claude Opus 5.5 + script_human_audit.py
│   ├── skill-brand-armor/                   # [CORE — Khâu 9] Giáp chống quét AI, lưu file gốc DMCA, lộ trình thay người thật
│   ├── skill-channel-doctor/                # [CORE — Khâu 11 & 12] Đọc số Studio 48h/7d, bắt bệnh CTR/Retention & phán định 10-15 tập
│   ├── kich-ban-rover/                      # [NICHE MẪU #1] Kịch bản 8 hồi & bảng 6 cột hình-tiếng chuẩn Rover
│   └── lam-video-rover/                     # [NICHE MẪU #1] Engine 2.5D-in-3D Matte V6.5 + verify_rover_gates.py + Colab GPU
├── niches/
│   └── rover-explains/                      # Hồ sơ Style Sheet & các tập dự án của từng ngách tách biệt
└── studio/                                  # Khung dựng hình Remotion 4.0 + Three.js r187 chạy GPU thật
    ├── props/                               # File cấu hình cổng Empty Place / Character Sheet / Full Render
    └── src/
        ├── engine/look/ink.ts               # Shader DOF, Tone Mapping & Color Grade dùng chung
        └── rover3d/                         # Bộ cảnh 3D phẳng + Nhân vật khớp xương FK V6.5 (đã đậu 4/5 Blind Check)
```

---

## 2. Cài Đặt Lần Đầu Cho Bạn Cùng Nhóm (30 Giây)

### Bước 1: Clone kho về máy
```bash
git clone https://github.com/goldisgold1/yt-animation-factory.git
cd yt-animation-factory
```

### Bước 2: Cài toàn bộ Skills vào Antigravity / Claude Code
- **Trên Windows (PowerShell):**
  ```powershell
  .\scripts\install-skills.ps1
  ```
  *(Chỉ cài riêng Antigravity: `.\scripts\install-skills.ps1 -Target antigravity` | Chỉ Claude Code: `-Target claude`)*
- **Trên macOS / Linux:**
  ```bash
  chmod +x scripts/*.sh
  ./scripts/install-skills.sh
  ```

### Bước 3: Cài thư viện Studio 3D (chạy 1 lần)
```bash
cd studio
npm install
npm run typecheck
```
*(Yêu cầu máy có `Node.js >= 20`, `Python >= 3.10` kèm `pip install numpy pillow`, và `FFmpeg` trong PATH hoặc cài qua `winget install Gyan.FFmpeg`).*

---

## 3. Quy Trình Chia Nhánh (`Git Branch`) Phát Triển Nhiều Niche Song Song

Nguyên tắc vàng để 2–3 người làm **nhiều ngách khác nhau mà không bao giờ đè code nhau**:
- Nhánh **`main`**: Chỉ chứa **7 Core Skills dùng chung** (`skill-niche-validator`, `skill-topic-hunter`, `recreate-animation-style`, `skill-researcher`, `skill-script-humanizer`, `skill-brand-armor`, `skill-channel-doctor`), công cụ kiểm lỗi tự động (`verify_rover_gates.py`, `script_human_audit.py`), tài liệu quy trình `docs/archive/SOP-18-SUBSYSTEMS.md`, shader gốc `studio/src/engine/` và ngách mẫu chuẩn `rover-explains` (`V6.5`).
- Mỗi ngách/kênh mới chạy trên **1 nhánh riêng** tên là `niche/<ten-ngach>` (ví dụ: `niche/dizzy-cosmos`, `niche/history-rover`, `niche/body-drama`, `niche/crime-diorama`).

### Tạo nhanh 1 Niche mới bằng 1 lệnh duy nhất:
- **Windows (PowerShell):**
  ```powershell
  git checkout main
  git pull
  .\scripts\new-niche.ps1 -Slug "crime-diorama" -RefUrl "https://www.youtube.com/watch?v=XXXX"
  .\scripts\install-skills.ps1
  ```
- **macOS / Linux:**
  ```bash
  git checkout main && git pull
  ./scripts/new-niche.sh crime-diorama "https://www.youtube.com/watch?v=XXXX"
  ./scripts/install-skills.sh
  ```

Lệnh trên tự động:
1. Tách nhánh `niche/crime-diorama`.
2. Tạo sẵn `niches/crime-diorama/STYLE_SHEET.md`, `skills/kich-ban-crime-diorama/`, `skills/lam-video-crime-diorama/` và thư mục code riêng `studio/src/crime_diorama_3d/` (không chạm vào `rover3d/` hay ngách của người kia!).
3. Sau đó bạn chỉ cần mở Antigravity / Claude Code tại thư mục repo và nhắn đúng 1 câu:
   > *"Dùng skill `recreate-animation-style` (v6) học kênh đối thủ: xem trọn 3 video có bật tiếng, điền `niches/crime-diorama/STYLE_SHEET.md`, làm Match Test cho từng phần (dựng lại 1:1 một khoảnh khắc thật của đối thủ), gửi mình xem cạnh nhau có tiếng rồi dừng lại chờ mình duyệt!"*

### Đẩy nhánh ngách lên GitHub & Nhận nâng cấp từ `main`:
```bash
# Lưu và đẩy nhánh ngách của bạn lên GitHub:
git add .
git commit -m "feat(crime-diorama): pass 4/5 blind checkers on match test"
git push -u origin niche/crime-diorama

# Khi nhánh main có nâng cấp công cụ lõi, kéo về nhánh ngách của bạn cực êm:
git fetch origin
git merge origin/main
```

---

## 4. Quy Trình Đầu → Đuôi Ra 1 Video Hoàn Chỉnh (Xem Chi Tiết 18 Subsystems Tại `docs/archive/SOP-18-SUBSYSTEMS.md`)

### Phần A — Mở Kênh Mới *(Chỉ làm đúng 1 lần cho mỗi ngách)*
1. **`skill-niche-validator`** → Quét NexLev `10f10` (kênh `< 90 ngày`, `< 50K sub`, `>= 100K view/tháng`, `3–10` đối thủ trực tiếp ở `minScore 0.73`, né bẫy IP) → tạo nhánh `niche/<slug>`.
2. **`recreate-animation-style`** → Soi `100% zoom` video viral nhất của đối thủ → khóa `STYLE_SHEET.md` + dựng **clip thử `5–13s` đặt cạnh đối thủ (`Match Test`)** đậu `>= 4.0 / 5.0` qua 3 Giám khảo mù *(chỉ để khóa độ sắc nét, tuyệt đối không remake cả video 20 phút của đối thủ!)*.
3. **🛑 Cổng Duyệt #0:** Người vận hành xem Match Test → gật đầu đạt mới bắt đầu đúc **Thư viện `8–10` khuôn cảnh LEGO nguyên bản `5/5`** (quét trọn 20 phút outlier rút đủ các dạng cảnh lặp lại, nâng cấp bản sắc riêng: bảng màu, 3D WebGL, font/HUD, SFX vật lý sạch bản quyền) ngay khi làm Tập #1 — từ **Tập #2 → #100** chỉ cần lắp ghép lại các mảnh LEGO để sản xuất nhanh gấp 10×!

### Phần B — Dây Chuyền Ra 1 Video Hoàn Chỉnh *(Lặp lại cho mỗi tập — 8 bước)*
1. **`skill-topic-hunter`:** Săn đề tài từ 4 nguồn NexLev (`40–50%` outlier đối thủ, `20–30%` mượn góc ngách kế bên, `10–20%` bình luận người xem, và **Double Down** khi kênh mình có tập chạm `>= 1K` view) → chốt **1 chủ đề + 3 Tiêu đề + 3 ý tưởng Thumbnail**.
2. **`skill-researcher`:** Tra cứu dữ kiện/thí nghiệm/năm/số liệu thật vào `00-RESEARCH-PACK.md`.
3. **`kich-ban-<slug>` + `skill-script-humanizer`:** Mở **Antigravity Swarm (`Claude Opus 5.5 High`)** viết kịch bản gốc `100%` theo khung nhịp thắng → qua máy kiểm `script_human_audit.py` (`0` văn mẫu AI). → **🛑 Cổng Duyệt #1** (duyệt nhanh Title + Thumb + 30s Hook).
4. **Thu giọng & đồng hồ chữ:** Xuất giọng đọc sạch + Whisper `words.json` lấy mốc từng mili-giây.
5. **`lam-video-<slug>`:** Dựng hình `100%` thuần code (`Remotion + Canvas 2D / Three.js`) khớp sát `words.json` → render **GPU cục bộ trước** (nếu dùng Colab GPU cho tập dài, **bắt buộc tự ngắt runtime `runtime.unassign()` ngay khi xong để không đốt Compute Units!**) → trộn âm thanh **`> 250 Hz` (`>= 18 dB` trên nhạc/SFX)** & khóa chuẩn **`-14 LUFS / <= -1.0 dBTP`**.
6. **3 Thumbnail `320×180` + `skill-brand-armor`:** Kiểm đọc rõ trong `0,5s` trên điện thoại + bọc bản quyền / lưu kho file gốc DMCA.
7. **Kiểm lỗi mù tự động:** `verify_rover_gates.py` + các Giám khảo chấm mù trên ảnh `100%` (mọi trục `>= 4/5`, `Originality == 5/5`). → **🛑 Cổng Duyệt #2** (duyệt video cuối + 3 Thumbnail).
8. **Đăng tay & `skill-channel-doctor`:** Đăng tay `YouTube-First` (bật A/B 3 Thumbnail). Sau `48h` & `7 ngày` đọc số thật: **CTR thấp** → đổi Thumb/Title tại chỗ (cấm xóa đăng lại); **tụt giữ chân** → sửa thẳng vào skill kịch bản cho tập sau.

---

## 5. Kỷ Luật 5 Cổng Không Bao Giờ Được Nhảy Cóc (Chống Làm Ra Rác "Slop")

1. **Soi Phóng To `100%` & Đo Mã Màu Hex Thật:** Không bao giờ đoán nét vẽ qua ảnh thu nhỏ.
2. **Cổng 1 — Phòng Trống 4 Góc Máy (`0 nhân vật`):** Xong ánh sáng, 10–12 đồ vật có điểm tựa và vật liệu phẳng sạch trước khi đặt người vào.
3. **Cổng 2 — Tờ Nhân Vật Ở 2 Chế Độ Đèn:** Kiểm dưới đèn trắng phẳng VÀ đèn thật của căn phòng (nhân vật phải nhận sáng của phòng và đổ bóng xuống sàn, không phát sáng như sticker).
4. **Cổng 3 — Tấm Ảnh Khó Nhất (`Màu + Đen Trắng + Zoom 100%`):** Quá 2 lần chỉnh cùng 1 chỗ không giống → đổi phương pháp ngay.
5. **Cổng 4 & 5 — Bài Thi `5–12s Match Test` + Giám Khảo Chấm Mù (`>= 4/5`) + DỪNG CHỜ NGƯỜI DÙNG DUYỆT:** Chỉ khi người dùng gật đầu ở bản Match Test mới được bấm máy dựng tập gốc (và tuyệt đối không đăng cảnh Match Test lên kênh).
