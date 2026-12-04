<div align="center">

# Agentic Project Workbench Unified (`APWU`) — Tiếng Việt

**Biến mọi trợ lý AI lập trình bạn đang dùng thành một xưởng làm việc an toàn, kỷ luật và không khóa cứng công nghệ.**

*Từ ý tưởng thô hoặc thư mục code sẵn có đến thành phẩm chạy độc lập — vừa vặn trình độ từng người.*

[![CI](https://img.shields.io/github/actions/workflow/status/minseane/agentic-project-workbench-unified/ci.yml?style=flat-square&label=CI)](https://github.com/minseane/agentic-project-workbench-unified/actions/workflows/ci.yml)
![Python 3.11–3.13](https://img.shields.io/badge/Python-3.11%E2%80%933.13%20stdlib-3776AB?style=flat-square&logo=python&logoColor=white)
![0 Thư Viện Ngoài](https://img.shields.io/badge/Dependencies-Zero-2EA44F?style=flat-square)
![95 Skill OSS](https://img.shields.io/badge/Verified%20Skills-95%20OSS-6F42C1?style=flat-square)
![Giấy phép: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0-E05D44?style=flat-square)

[Vì Sao Dùng APWU](#-vì-sao-nên-dùng-apwu) · [Tính Năng](#-tính-năng-nổi-bật) · [Chạy Nhanh](#-chạy-nhanh-trong-60-giây) · [Tương Thích ADE](#-tương-thích-với-mọi-công-cụ-ai) · [Bộ Mẫu Dự Án](#-5-bộ-mẫu-dự-án-tích-hợp-sẵn) · [Lệnh CLI](#-các-lệnh-cli-thiết-yếu) · [FAQ](#-câu-hỏi-thường-gặp) · [English README](../README.md)

</div>

---

## 💡 Vì Sao Nên Dùng APWU?

Các trợ lý AI viết code rất nhanh, nhưng khi làm dự án thực tế nhiều bước thường vướng đúng những lỗi quen thuộc: tự ý sửa file trước khi chốt phạm vi, quên sạch quyết định sau vài chục lượt chat, tự viết rồi tự khen đạt mà không có kiểm thử độc lập, nói toàn thuật ngữ khó hiểu với người mới, hoặc trói chặt sản phẩm cuối vào một framework nặng nề.

**APWU** giải quyết trọn bộ các vấn đề đó mà **không bắt bạn đổi IDE, không cần cài thêm cơ sở dữ liệu hay trả phí nền tảng trung gian**. Dự án cung cấp một bộ khung điều phối viết hoàn toàn bằng **Python chuẩn (`wb.py` / `workbench_core`, 0 thư viện ngoài)** giúp AI làm việc có cổng duyệt rõ ràng, lưu trạng thái có kiểm chứng, gọi đúng kỹ năng cần thiết, và bàn giao thành phẩm **chạy độc lập 100%**.

| Vấn Đề Thường Gặp Khi Dùng AI Làm Dự Án | Cách APWU Giải Quyết |
| :--- | :--- |
| Nhảy vào tạo/sửa file bừa bãi trước khi thống nhất yêu cầu | **Khởi tạo 2 cổng duyệt (`/apwu-new`)** hỏi rõ mục tiêu, công cụ và quyền đẩy cloud trước khi ghi bất kỳ file nào |
| Toàn thuật ngữ khó hiểu — hoặc giải thích dài dòng với dân chuyên | **Mức giao tiếp thích ứng** (`vibe` / `balanced` / `expert`) cài riêng theo từng dự án, đổi bất kỳ lúc nào bằng `/level` |
| Quên quyết định cũ, trộn lẫn nhiều dự án hoặc sửa lệch âm thầm | **Không gian dự án cô lập + Checkpoint SHA-256** kèm nhật ký băm nối chuỗi, phạm vi đọc/ghi `JOB` và cảnh báo lệch file |
| Nhồi hàng chục prompt vào ngữ cảnh gây chậm và loãng chất lượng | **95 Skill mã nguồn mở + Bộ định tuyến cục bộ** dùng BM25 hiểu phủ định và kiểm tra toàn vẹn SHA-256 (`0` tốn API) |
| AI tự làm rồi tự chấm qua loa khiến lỗi lọt sang sản phẩm | **Phễu QA Độc Lập 2 Tầng** chạy cổng Python 0-token trước rồi mới nhờ bộ soát độc lập chỉ-đọc kiểm chéo |
| Sản phẩm làm xong bị trói chặt vào bộ công cụ AI ban đầu | **Không khóa cứng sản phẩm** — phần mềm, CLI hay báo cáo hoàn thiện chạy độc lập hoàn toàn, không phụ thuộc APWU |

---

## ✨ Tính Năng Nổi Bật

- **🛡️ Khởi Tạo An Toàn Qua 2 Cổng Duyệt (`/apwu-new`)**
  Mặc định **0 ghi đĩa, 0 cài đặt, 0 gọi mạng** trước khi bạn duyệt Cổng 1. Hỗ trợ cả **tạo dự án mới**, **tiếp quản thư mục/repo sẵn có (`RECONFIGURE_EXISTING`)** mà không phải làm lại từ đầu, và **kiểm toán chỉ-đọc (`AUDIT_ONLY`)**. Xác minh sẵn sàng qua `project validate --check-ready` trước khi bắt đầu code.
- **🎛️ Văn Phong Tự Điều Chỉnh Theo Đúng Trình Độ**
  Chọn cách trao đổi bình dân 0% thuật ngữ (`vibe`), cân bằng thực chiến (`balanced`) hoặc súc tích chuyên gia (`expert`). Thói quen cá nhân lưu cục bộ (`user_preferences.local.json`), còn mỗi dự án giữ mức riêng trong `_project/state.md` — có thể tắt ngay bằng `/level off`.
- **⚙️ Bộ Lõi Thuần Python Chuẩn (`wb.py`) — 0 Thư Viện Ngoài**
  Chạy mượt bằng đúng Python 3.11–3.13 chuẩn trên **Windows, macOS và Linux**, không `pip install`, không vỡ môi trường. Tích hợp 8 chốt kiểm tự động (`L01–L08`) kiểm tra ngân sách tài liệu, phát hiện mã dở dang/stub, rà rò rỉ secret/PII và khóa chặt ranh giới thư mục trong chưa đầy 1 giây.
- **🧭 95 Skill Mã Nguồn Mở Đã Kiểm Duyệt + Bộ Định Tuyến Cục Bộ**
  Gói sẵn 3 skill lõi và 92 skill cộng đồng từ 14 kho uy tín (`MIT`, `Apache-2.0`, `AGPL-3.0`). Lệnh `route` tìm đúng skill bằng từ khóa (hiểu cả câu phủ định như *"bỏ qua test, chỉ review code"*), còn `load` xác thực mã băm SHA-256 trên cả `SKILL.md` lẫn các tệp tài liệu tham chiếu đi kèm.
- **🔄 Nhịp Làm Việc Kỷ Luật (`PDL-5W`) & Phục Hồi Có Kiểm Toán**
  Tổ chức công việc theo nhịp `Session / Wave / Stop` (`Quick / Fast / Full`), ép ghi vào vùng tạm (`staging`) rồi mới tích hợp có kiểm chứng, hỗ trợ `task recover` có nhật ký đối soát và checkpoint phát hiện trôi dữ liệu.
- **🔍 Phễu QA Mù Độc Lập 2 Tầng**
  Đi từ kiểm tra tự động 0-token (`Tier 0`) lên soát lỗi độc lập chỉ-đọc (`Tier 1/2`) qua CLI khác (`Codex`, `Claude Code`), subagent sạch ngữ cảnh hoặc bảng hướng dẫn soát phiên mới — luôn phân tách rõ cái đã kiểm thực tế và cái chưa kiểm.
- **🔒 Tôn Trọng Quyền Riêng Tư & Trạng Thái Cục Bộ Sạch Git**
  Ưu tiên dò công cụ sẵn trên máy (`rg`, `uv`, `pandoc`, `ffmpeg`, `yt-dlp`) và khóa chặt mọi công cụ cloud tùy chọn — như **`NotebookLM CLI` (`nlm`)** cho chùm tài liệu dài — sau **Cổng xin phép đẩy dữ liệu Cloud (`Data-Egress Gate`)**. Dữ liệu riêng trên máy và dự án cá nhân nằm trong `*.local.json` và `workspaces/` (đã git-ignore) giúp Git luôn sạch.
- **🌱 Tự Tiến Hóa Không Phình Hệ Thống (`CSE`)**
  Rút gọn bài học đã kiểm chứng vào sổ tay từng dự án (`_project/registers/`) và các bộ quy trình mẫu theo phiên bản (`presets/`), giúp hệ thống ngày càng sắc bén mà không biến thành prompt khổng lồ.

---

## 🛠️ Tương Thích Với Mọi Công Cụ AI

APWU không trói vào một IDE duy nhất. Mở kho mã này bằng trợ lý AI bạn quen dùng và gọi đúng lệnh kích hoạt:

| Host ADE / CLI | Lệnh Kích Hoạt Onboarding | Dự Phòng |
| :--- | :--- | :--- |
| **Antigravity IDE / OpenCode / Claude Code** | `/apwu-new` | Chat tự nhiên |
| **Codex CLI** | `$apwu-new` (vì `/` dành cho lệnh built-in CLI) | Chat tự nhiên |
| **Cursor** | `@apwu-new` / `@docs/new-onboarding.md` (hoặc `/apwu-new` nếu đã cấu hình) | Chat tự nhiên |
| **Phổ quát (mọi ADE)** | Chat tự nhiên: *"Đọc `AGENTS.md` và `docs/new-onboarding.md`, bắt đầu APWU onboarding"* | — |

---

## 🚀 Chạy Nhanh Trong 60 Giây

### 1. Tải mã nguồn và chạy kiểm tra hệ thống (0 tốn token AI)

```bash
git clone https://github.com/minseane/agentic-project-workbench-unified.git
cd agentic-project-workbench-unified
python -B wb.py --json verify-core --portable
```

*(Trên macOS/Linux dùng `python3` nếu cần. Chỉ yêu cầu Python 3.11–3.13, không cài thêm gói ngoài.)*

### 2. Mở thư mục trong AI IDE và khởi tạo dự án đầu tiên

Gọi `/apwu-new` (hoặc `$apwu-new` trên Codex CLI / `@apwu-new` trên Cursor), hoặc dán thẳng câu sau vào khung chat:

> *"Đọc `AGENTS.md` và `docs/new-onboarding.md`. Giúp tôi khởi tạo dự án mới bằng `/apwu-new` — hỏi tôi bằng ngôn ngữ dễ hiểu xem tôi định làm gì, gợi ý công cụ phù hợp kèm mặc định an toàn, và dừng xin duyệt trước khi tạo file."*

### 3. Một phiên làm việc thực tế diễn ra như thế nào?

```text
  Ý Tưởng Hoặc Thư Mục Dự Án Có Sẵn
        │
        ▼  Chặng 1: Hỏi gọn dễ hiểu + Quét công cụ sẵn có (0 ghi đĩa, 0 cài đặt)
  [ Gate 1 ]  Bạn duyệt Mục tiêu, Công cụ và Quyền đẩy dữ liệu Cloud
        │
        ▼  Chặng 2: Dựng không gian dự án cô lập + Hợp đồng JOB rõ phạm vi
  [ Gate 2 ]  Bạn kiểm tra không gian vừa dựng và xác nhận READY trước khi code
        │
        ▼  Chặng 3 → Thực thi: Lập kế hoạch -> Xây dựng -> QA tự động + QA mù độc lập
  Thành Phẩm Hoàn Thiện Chạy Độc Lập (0 phụ thuộc lõi APWU)
        └─ Bài học tốt được lưu gọn qua sổ CSE & bộ mẫu PDP
```

---

## 📦 5 Bộ Mẫu Dự Án Tích Hợp Sẵn

APWU đi kèm 5 khung dự án (`templates/`) nối sẵn với hệ quy trình mẫu (`presets/INDEX.md`) để bạn bắt đầu ngay mà không phải tự dựng cấu trúc:

| Nhóm Bộ Mẫu (`Preset`) | Phù Hợp Với | Những Gì Có Sẵn |
| :--- | :--- | :--- |
| **`software-tool`** | Tiện ích CLI, công cụ Python/Node, thư viện lập trình | Bộ `PDP` sâu, cấu trúc `staging -> deliverables`, quy trình test hồi quy & đóng gói độc lập |
| **`research`** | Nghiên cứu PDF dài, báo cáo khoa học, tổng hợp sách | Bộ `PDP` sâu, theo dõi trạng thái đọc theo lô, trích dẫn nguồn và cổng Opt-in `nlm` |
| **`domain-workflow`** | Quy trình chuyên ngành nhiều công đoạn (vận hành, dịch thuật, dữ liệu) | Bộ `PDP` sâu, hợp đồng từng chặng, luật riêng cô lập theo dự án và cổng nghiệm thu |
| **`desktop-web-app`** | Ứng dụng web full-stack, ứng dụng desktop, nguyên mẫu UI | Khung dự án sẵn + ma trận công cụ dễ tùy biến theo stack của bạn |
| **`automation`** | Script tự động hóa, xử lý lô dữ liệu, công cụ văn phòng | Khung dự án sẵn + ranh giới an toàn và dò tiện ích cục bộ |

Đã có thư mục dự án chạy dở? Chọn chế độ **`RECONFIGURE_EXISTING`** lúc onboarding để gắn bộ kiểm thử, checkpoint và sổ bài học vào dự án cũ mà không phải làm lại từ con số 0.

---

## 📂 Cấu Trúc Kho Mã Nguồn

```text
agentic-project-workbench-unified/
├── wb.py                     # Cổng CLI duy nhất (thuần Python chuẩn)
├── AGENTS.md                 # Hợp đồng vận hành gọn nhẹ cho trợ lý AI (<= 120 dòng)
├── CLAUDE.md                 # Con trỏ khởi động mỏng cho Claude Code
├── src/workbench_core/       # Bộ lõi: router, loader, linter, projects, checkpoints, QA
├── skills/
│   ├── core/                 # 3 skill cốt lõi của APWU
│   ├── third-party/          # 92 skill mã nguồn mở đã kiểm duyệt giấy phép (14 pack)
│   └── registry/             # Chỉ mục skills_index.json (kèm SHA-256) & bản rút gọn
├── presets/                  # Quy trình mẫu (PDP) & bảng hệ sinh thái công cụ
├── templates/                # 5 khung mẫu khởi tạo nhánh dự án
├── config/                   # Cấu hình mặc định sạch (+ *.local.json bị git-ignore)
├── docs/                     # Tài liệu song ngữ Anh/Việt, đặc tả onboarding, kiến trúc
├── workspaces/               # Nơi chứa các dự án riêng của bạn (bị git-ignore)
└── tests/                    # Bộ kiểm thử tự động
```

---

## 💻 Các Lệnh CLI Thiết Yếu

Trợ lý AI sẽ tự chạy các lệnh này giúp bạn khi cần, nhưng bạn cũng có thể gọi trực tiếp trong terminal bất kỳ lúc nào:

| Lệnh | Tác Dụng |
| :--- | :--- |
| `python -B wb.py --json verify-core --portable` | Chạy trọn bộ kiểm chứng di động (`lint -> validate -> doctor -> unittest`) |
| `python -B wb.py --json doctor` | Kiểm tra Python, AI IDE đang dùng, trạng thái lint và chuỗi QA dự phòng (`0` token) |
| `python -B wb.py --json sync-capabilities --dry-run --include-utilities` | Xem trước các AI CLI và tiện ích có sẵn trên máy (`rg`, `uv`, `pandoc`, `ffmpeg`, `yt-dlp`, `nlm`) |
| `python -B wb.py --json route "<từ khóa tiếng Anh>"` | Tìm skill phù hợp cục bộ bằng BM25 hiểu phủ định |
| `python -B wb.py --json load <skill_id> --job <JOB.json>` | Nạp skill đã kiểm chứng SHA-256 cùng tài liệu tham chiếu trong phạm vi `JOB` |
| `python -B wb.py --json project validate <id> --check-ready --job <JOB.json>` | Xác minh đã duyệt Gate 2, khớp preset và đã cập nhật trạng thái trước khi build |

---

## 📚 Bản Đồ Tài Liệu

| Chủ Đề | Tài Liệu |
| :--- | :--- |
| **Hướng Dẫn Sử Dụng Chi Tiết** | [Tiếng Việt](user-guide.vi.md) · [English](user-guide.md) |
| **Đặc Tả Khởi Tạo (`/apwu-new`)** | [new-onboarding.md](new-onboarding.md) |
| **Nhịp Thực Thi (`Session/Wave/Stop`)** | [execution-rhythm.md](execution-rhythm.md) |
| **Giao Thức Giao Tiếp & Trình Độ** | [communication-protocol.md](communication-protocol.md) |
| **Bộ Mẫu Preset & Công Cụ** | [presets/INDEX.md](../presets/INDEX.md) |
| **Kiến Trúc & Phễu QA Độc Lập** | [architecture.md](architecture.md) · [qa-funnel.md](qa-funnel.md) |
| **Hướng Dẫn Mở Rộng & Lịch Sử Phiên Bản** | [extension-guide.md](extension-guide.md) · [CHANGELOG.md](../CHANGELOG.md) |

---

## ❓ Câu Hỏi Thường Gặp

<details>
<summary><strong>Sản phẩm tôi xây xong có bị lệ thuộc vào APWU không?</strong></summary>

Không. APWU đóng vai trò **xưởng làm việc** giúp lập kế hoạch, kiểm soát chất lượng và kiểm thử. Thành phẩm cuối cùng (ứng dụng, công cụ CLI hay tài liệu nghiên cứu) chạy độc lập hoàn toàn, không cần `wb.py` hay `workbench_core`.
</details>

<details>
<summary><strong>Tôi có cần API key riêng, Docker hay <code>pip install</code> không?</strong></summary>

Không. Toàn bộ lõi chỉ dùng thư viện chuẩn có sẵn của Python 3.11–3.13 và hoạt động song hành ngay với trợ lý AI lập trình bạn đang có.
</details>

<details>
<summary><strong>Tạo dự án thử nghiệm trên máy có làm bẩn lịch sử Git của kho này không?</strong></summary>

Không. Các dự án cá nhân nằm trong thư mục `workspaces/` (đã git-ignore), còn thông tin cấu hình cục bộ lưu vào `config/*.local.json` để các tệp chuẩn của kho luôn nguyên vẹn.
</details>

<details>
<summary><strong>Có áp dụng được cho dự án đã viết sẵn code từ trước không?</strong></summary>

Có. Khi gọi `/apwu-new`, chỉ cần nói rõ bạn muốn tiếp quản thư mục/repo có sẵn (`RECONFIGURE_EXISTING`). APWU sẽ gắn dự án cũ vào nhánh điều phối sạch và làm tiếp đúng chặng hiện tại thay vì bắt khởi động lại từ đầu.
</details>

---

## 🗺️ Lộ Trình Phát Triển

- **Đã Sẵn Sàng Sử Dụng:** Bộ lõi thuần stdlib (`wb.py` / `workbench_core`), quy trình khởi tạo 2 cổng duyệt kèm `--check-ready`, 95 skill mã nguồn mở đã kiểm duyệt + bộ định tuyến hiểu phủ định, 5 khung dự án, 3 bộ `PDP` chuyên sâu (`software-tool`, `research`, `domain-workflow`), mức giao tiếp thích ứng 2 lớp, phục hồi tác vụ có kiểm toán, checkpoint chống trôi file, và CI đa nền tảng (Linux, macOS, Windows).
- **Kế Hoạch Sắp Tới:** Bổ sung bộ `PDP` chuyên sâu cho `desktop-web-app` và `automation`, mở rộng thêm các pack skill và adapter cho nhiều AI IDE mới, và tiếp tục tinh chỉnh theo trải nghiệm thực tế của cộng đồng.

---

## 🤝 Cộng Đồng Đóng Góp

APWU phát triển nhờ những đóng góp thực tế và gọn gàng từ cộng đồng. Mọi đóng góp đều rất được trân trọng:

- **Chia sẻ bộ quy trình mẫu (`PDP`):** Đóng góp vòng đời làm việc cho web/mobile, khoa học dữ liệu, vận hành hệ thống hay tự động hóa.
- **Mở rộng skill & tích hợp IDE:** Bổ sung `SKILL.md` mã nguồn mở đã kiểm tra giấy phép, bộ dò tiện ích hoặc projection cho IDE mới.
- **Báo lỗi & góp ý trải nghiệm:** Mở issue khi thấy bước hướng dẫn nào khó hiểu, cổng kiểm chưa hợp lý hoặc gặp trục trặc trên Windows/macOS/Linux.

Xem hướng dẫn tại [extension-guide.md](extension-guide.md) và kiểm tra nhanh trước khi gửi PR:

```bash
python -B wb.py --json verify-core --portable
```

---

## 🙏 Ghi Nhận Nguồn Mở & Giấy Phép

- **92 skill từ 14 kho mã nguồn mở:** Xem bảng đầy đủ trong [README tiếng Anh](../README.md) và bản sao giấy phép gốc trong `skills/third-party/*/` cùng [THIRD_PARTY_LICENSES.md](../THIRD_PARTY_LICENSES.md).
- **Giấy phép gốc:** **GNU Affero General Public License v3.0 (`AGPL-3.0`)** — xem [LICENSE](../LICENSE).
