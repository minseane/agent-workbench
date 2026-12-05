<div align="center">

# Agentic Project Workbench Unified (`APWU`) — Tiếng Việt

**Biến mọi trợ lý AI lập trình bạn đang dùng thành một xưởng làm việc kỷ luật 5 chặng, không khóa cứng công nghệ.**

*Từ ý tưởng thô hoặc kho mã sẵn có đến thành phẩm chạy độc lập — vận hành theo quy trình chuẩn `W1 -> W5` (`PDL-5W`), kèm 5 bộ preset chuyên sâu, 95 skill mã nguồn mở, QA mù độc lập và cơ chế trao đổi 2 chiều an toàn.*

[![CI](https://img.shields.io/github/actions/workflow/status/minseane/agentic-project-workbench-unified/ci.yml?style=flat-square&label=CI)](https://github.com/minseane/agentic-project-workbench-unified/actions/workflow/ci.yml)
![Python 3.11–3.13](https://img.shields.io/badge/Python-3.11%E2%80%933.13%20stdlib-3776AB?style=flat-square&logo=python&logoColor=white)
![0 Thư Viện Ngoài](https://img.shields.io/badge/Dependencies-Zero-2EA44F?style=flat-square)
![95 Skill OSS](https://img.shields.io/badge/Verified%20Skills-95%20OSS-6F42C1?style=flat-square)
![Giấy phép: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0-E05D44?style=flat-square)

[Vì Sao Dùng APWU](#-vì-sao-nên-dùng-apwu) · [Quy Trình 5 Chặng](#-5-chặng-quy-trình-chuẩn-pdl-5w) · [Tính Năng](#-tính-năng-nổi-bật) · [Chạy Nhanh](#-chạy-nhanh-trong-60-giây) · [5 Bộ Preset](#-5-bộ-quy-trình-mẫu-pdp-sâu) · [Lệnh CLI](#-các-lệnh-cli-thiết-yếu) · [Trao Đổi 2 Chiều](#-trao-đổi-2-chiều-kho-chính-và-người-dùng) · [FAQ](#-câu-hỏi-thường-gặp) · [English README](../README.md)

</div>

---

## 💡 Vì Sao Nên Dùng APWU?

Trợ lý AI viết code rất nhanh, nhưng khi làm dự án thực tế nhiều chặng thường lặp lại đúng những điểm yếu quen thuộc: nhảy vào sửa file khi chưa chốt yêu cầu, đọc lướt qua loa trên 100+ tài liệu, tự ý sửa kiến trúc giữa chừng không qua phản biện, tự code rồi tự khen đạt, dội thuật ngữ khó hiểu với người không chuyên, hoặc trói chặt sản phẩm vào một framework riêng.

**APWU** không phải ứng dụng Chat UI hay dịch vụ SaaS trả phí. Đây là **bộ khung kỹ thuật viết 100% bằng thư viện chuẩn Python 3.11–3.13 (`wb.py` / `workbench_core`, `0` gói cài ngoài)** gắn trực tiếp vào AI IDE hoặc CLI bạn đang dùng. Hệ thống tách từng dự án vào không gian cô lập, giữ kỷ luật bằng hợp đồng `JOB` và checkpoint băm SHA-256, định tuyến 95 skill mã nguồn mở cục bộ, dẫn dắt theo **5 chặng chuẩn (`PDL-5W`)** từ lúc khám phá đến khi phát hành, và giữ thành phẩm đầu ra **chạy độc lập 100%**.

| Vấn Đề Khi Dùng AI Làm Dự Án | Cách APWU Giải Quyết |
| :--- | :--- |
| Nhảy vào sửa file bừa bãi trước khi thống nhất phạm vi & công cụ | **Step 0 Triage + 2 Cổng Duyệt (`/apwu-new`)** dừng hỏi rõ ràng (0 ghi đĩa trước Gate 1) và chốt Gate 2 nguyên tử qua `project ready` |
| Xây code cạn, vừa làm vừa đoán thiếu thiết kế tổng thể | **Quy trình 5 chặng `PDL-5W` + Cổng Phản Biện Kế Hoạch (`project lock-plan`)** phản biện mù bản thiết kế và khóa mã băm trước chặng build `W3` |
| Code xong mới phát hiện vướng chuẩn phát hành (GitHub, Web, Play Store...) | **Hướng Dẫn Nghiên Cứu Nền Tảng Đích (`docs/publishing/INDEX.md`)** bắt AI kiểm tra yêu cầu phát hành ngay từ chặng khám phá `W1` |
| Kéo cập nhật mới bị đè mất dữ liệu cá nhân hoặc cấu hình riêng | **Cô lập `workspaces/` + `2-Way Update Preview`** tách sạch dữ liệu người dùng vào thư mục git-ignore và xem diff trước khi nâng cấp |
| AI tự làm rồi tự chấm qua loa khiến bug lọt sang bản cuối | **Phễu QA Mù 3 Tầng** chạy kiểm định Python 0-token (`Tier 0`) trước khi soát độc lập chỉ-đọc (`Tier 1/2`) |
| Thành phẩm bị trói vào bộ công cụ điều phối ban đầu | **Không khóa cứng sản phẩm** — ứng dụng, CLI, automation hay báo cáo khoa học chạy độc lập hoàn toàn sau khi xuất xưởng |

---

## 🔄 5 Chặng Quy Trình Chuẩn (`PDL-5W`)

Mỗi dự án trên APWU đi theo 5 chặng kỷ luật (`Session / Wave / Stop` với 3 làn `Quick`, `Fast`, `Full` — xem [execution-rhythm.md](execution-rhythm.md)):

| Chặng | Mục Tiêu Cốt Lõi | Điểm Chốt & Tạo Phẩm Bắt Buộc |
| :--- | :--- | :--- |
| **W1 — Khám Phá & Rà Nền Tảng Đích** | Thu thập dữ liệu nền, theo dõi trạng thái từng nguồn trên 100+ tài liệu, dò công cụ trên máy và nghiên cứu chuẩn nền tảng đích (GitHub, Web, Google Play/App Store, CLI, Khoa học, Doanh nghiệp) | `research/00_onboarding_recon.md`, `Feasibility Probe`, chốt `W1` |
| **W2 — Thiết Kế & Phản Biện Kế Hoạch** | Khóa kiến trúc/schema, chặn khóa sớm khi tri thức chung chưa đồng bộ, phản biện mù (`steelman-then-break`) bản kế hoạch | `_project/plan_lock.json` qua `project lock-plan` (`Plan Red-Team Gate`) |
| **W3 — Xây Dựng Cô Lập & Điều Phối** | Code từng phần việc trong vùng tạm `work/staging/` theo đúng hợp đồng `JOB`, rà soát các góp ý đề xuất phát sinh, rồi tích hợp nguyên tử | Lịch sử tích hợp đã kiểm băm, checkpoint ([Nhịp Vận Hành](execution-rhythm.md)) |
| **W4 — Kiểm Chứng Độc Lập & Đồng Bộ Tài Liệu** | Chạy cổng Python `Tier 0`, QA mù đa mô hình chỉ-đọc, và kiểm chứng 3 bề mặt tài liệu (`README`, User Guide, `AGENTS.md`, `CHANGELOG`) | Bản dựng xanh CI, `0` link hỏng, README sạch telemetry |
| **W5 — Phát Hành, Bảo Trì & Trao Đổi 2 Chiều** | Gắn tag SemVer + ZIP kèm SHA-256, nâng cấp an toàn xuống người dùng, tiếp nhận lỗi thực tế và đóng góp cải tiến ngược lên kho chính | Release tag, ZIP + `.sha256`, sổ `CSE -> PR` |

---

## ✨ Tính Năng Nổi Bật

- **🛡️ Khởi Tạo Step 0 (`/apwu-new`) & Chốt Sẵn Sàng Nguyên Tử (`project ready`)**
  Mặc định **0 ghi đĩa, 0 cài đặt, 0 gọi mạng** lúc bắt đầu trước Gate 1 (chỉ tra cứu công khai chỉ-đọc sau khi đủ thông tin đầu vào, luôn chặn đẩy dữ liệu lên cloud). Phân loại thẳng thành `NEW_PROJECT`, `RECONFIGURE_EXISTING` (tiếp quản kho code cũ đúng chặng hiện tại thay vì làm lại từ đầu), `AUDIT_ONLY`, hoặc `AMBIGUOUS_STOP` (gọi `/new` trống thì dừng hỏi trước khi dò máy).
- **🎛️ Văn Phong 3 Mức (`vibe | balanced | expert`) & Giao Tiếp 7 Intent**
  Tự điều chỉnh độ sâu kỹ thuật theo từng dự án (`_project/state.md`), nhớ thói quen cá nhân cục bộ (`user_preferences.local.json`), đổi nhanh qua `/level`, và tách bạch 7 loại đầu ra chuẩn ([communication-protocol.md](communication-protocol.md)).
- **⚙️ Bộ Lõi Thuần Python (`wb.py`) + Chính Sách Runtime Trung Tính**
  Chạy thẳng trên Python 3.11–3.13 chuẩn ở Windows, macOS và Linux (`0` thư viện ngoài), kèm 8 cổng kiểm tra `L01–L08` (bao gồm chốt bảo vệ vệ sinh README). Cấu hình Public `config/runtime_profiles.json` hoàn toàn trung tính (`[]` / `{}`); luật giới hạn model riêng của từng người lưu ở `config/*.local.json`.
- **🧭 95 Skill Mã Nguồn Mở Đã Kiểm Duyệt + Bộ Định Tuyến Cục Bộ**
  Gói sẵn 3 skill cốt lõi và 92 skill cộng đồng từ 14 kho (`MIT`, `Apache-2.0`, `BSD`, `GPL-3.0`, `AGPL-3.0`). Lệnh `route` dùng BM25 hiểu phủ định (`0` tốn API), còn `load` đối soát SHA-256 trên cả `SKILL.md` lẫn tài liệu tham chiếu.
- **🔒 Khóa Kép Cloud `Data-Egress Gate`, `nlm` & Cầu Nối Web-AI**
  Ưu tiên dò tiện ích trên máy (`rg`, `uv`, `pandoc`, `ffmpeg`, `yt-dlp`) và khóa chặt mọi thao tác đẩy dữ liệu lên cloud — như `NotebookLM CLI` (`nlm`) hoặc gói ngữ cảnh Web-AI (`pack-context` / `ingest-return`) — sau **Khóa kép Group `D`** kèm nhãn cách ly `UNTRUSTED_EXTERNAL_RETURN`.
- **🌍 Đa Nền Tảng AI IDE & Bộ Tài Liệu Phát Hành GitHub Song Ngữ**
  Dùng ngay trên Antigravity IDE (`/apwu-new`), OpenCode (`/apwu-new`), Claude Code (`/apwu-new`), Codex CLI (`$apwu-new`), Cursor (`@apwu-new`) hoặc chat tự nhiên; đi kèm bộ tài liệu hướng dẫn đăng GitHub, nghiên cứu nền tảng đích và đồng bộ 2 chiều tại [docs/publishing/INDEX.md](publishing/INDEX.md).

---

## 🚀 Chạy Nhanh Trong 60 Giây

### 1. Clone kho mã nguồn và chạy kiểm tra hệ thống (`0` tốn token AI)

```bash
git clone https://github.com/minseane/agentic-project-workbench-unified.git
cd agentic-project-workbench-unified
python -B wb.py --json verify-core --portable
```

### 2. Mở trong AI IDE và khởi tạo dự án đầu tiên

| Host ADE / CLI | Lệnh Kích Hoạt Onboarding | Dự Phòng |
| :--- | :--- | :--- |
| **Antigravity IDE / OpenCode / Claude Code** | `/apwu-new` | Chat tự nhiên |
| **Codex CLI** | `$apwu-new` (vì `/` dành cho lệnh built-in CLI) | Chat tự nhiên |
| **Cursor** | `@apwu-new` / `@docs/new-onboarding.md` (hoặc `/apwu-new` nếu đã cấu hình) | Chat tự nhiên |
| **Phổ quát (mọi ADE)** | Chat tự nhiên (*"Đọc `AGENTS.md` và `docs/new-onboarding.md`, bắt đầu APWU onboarding"*) | — |

Hoặc dán thẳng câu sau vào khung chat:

> *"Đọc `AGENTS.md` và `docs/new-onboarding.md`. Giúp tôi khởi tạo dự án bằng `/apwu-new` — hỏi rõ mục tiêu bằng ngôn ngữ dễ hiểu, gợi ý công cụ an toàn, và dừng xin duyệt Gate 1 trước khi ghi file."*

---

## 📦 5 Bộ Quy Trình Mẫu (`PDP`) Sâu

Cả 5 template cấu trúc (`templates/`) đều gắn sẵn với 5 bộ `PDP` chuyên sâu đã kiểm băm SHA-256 (`presets/INDEX.md`) cùng bí danh `build-project`:

| Nhóm Preset | Phù Hợp Cho | Bảo Chứng & Công Cụ Đi Kèm |
| :--- | :--- | :--- |
| **`domain-workflow`** | Quy trình chuyên ngành nhiều công đoạn, tiếp quản hệ thống có sẵn | Tách 3 lớp, hợp đồng nhánh chặt, khóa ranh giới thuật ngữ, cổng nghiệm thu |
| **`research`** | Đọc PDF dài, tổng hợp sách/bài báo khoa học (`50–300+` tài liệu) | Theo dõi khoảng trang/từng file, bảng đối soát nguồn, `nlm` & Web-AI Opt-in |
| **`software-tool`** | Tiện ích CLI, công cụ Python/Rust/Go/Node, thư viện lập trình | Luồng `staging -> deliverables`, bảo toàn lịch sử `v1 -> v2`, QA mù đa tầng |
| **`desktop-web-app`** | Ứng dụng web full-stack, SaaS, app desktop Tauri/Electron | Khóa hợp đồng API/UI, test Playwright/`axe-core`/`LCP` và rà bảo mật |
| **`automation`** | Script lịch trình, xử lý dữ liệu lô, công cụ văn phòng | Khóa idempotency SQLite, chạy thử `--dry-run`, kiểm tra lịch OS & cảnh báo |

---

## 🔁 Trao Đổi 2 Chiều: Kho Chính và Người Dùng

APWU thiết kế sẵn luồng đồng bộ 2 chiều an toàn để cải tiến từ tác giả xuống người dùng không làm hỏng dự án đang chạy, đồng thời kinh nghiệm thực tế từ người dùng dễ dàng quay lại kho chính ([Cẩm nang tiếng Việt](publishing/two-way-exchange-guide.vi.md)):

- **Chiều xuôi `main` -> Người dùng (Báo bản mới & Nâng cấp không mất dữ liệu):** APWU không gọi mạng ngầm; chạy `python -B wb.py --json doctor --check-update` (hoặc bảo AI kiểm tra bản mới) để tự nhận diện `git_clone` vs `zip_extract` kèm hướng dẫn an toàn. Nếu dùng Git chạy `git checkout main && git pull --ff-only origin main`; nếu tải Release `.zip` giải nén sang thư mục mới cùng cấp rồi chuyển lại các tệp người dùng liệt kê trong [UPGRADE.md](../UPGRADE.md) (`workspaces/`, `config/*.local.json`, quy tắc leak/registry theo dõi tùy chọn và `skills/local_catalog/`), sau đó chạy `verify-core --portable` + xem diff **`2-Way Update Preview`** cho `_project/pdp.json`.
- **Chiều ngược Người dùng -> `main` (`CSE` -> Issue / PR):** Ghi lại lỗi hoặc bài học vào `_project/registers/lessons.md`, gửi Issue qua `.github/ISSUE_TEMPLATE/`, hoặc mở PR tuân thủ [CONTRIBUTING.md](../CONTRIBUTING.md) (`dependencies = []`, pass `verify-core --portable`, skill OSS đúng giấy phép).

---

## 💻 Các Lệnh CLI Thiết Yếu

| Lệnh | Tác Dụng |
| :--- | :--- |
| `python -B wb.py --json verify-core --portable` | Chạy trọn bộ kiểm chứng di động (`lint -> validate -> doctor -> unittest`) |
| `python -B wb.py --json doctor [--check-update]` | Kiểm tra Python, AI IDE, lint, QA dự phòng và kiểm tra bản phát hành mới (`0` token) |
| `python -B wb.py --json sync-capabilities --dry-run --include-utilities` | Xem trước AI CLI và tiện ích cục bộ (`rg`, `uv`, `pandoc`, `ffmpeg`, `yt-dlp`, `nlm`) |
| `python -B wb.py --json route "<từ khóa tiếng Anh>"` | Tìm skill phù hợp cục bộ bằng BM25 hiểu phủ định |
| `python -B wb.py --json load <skill_id> --job <JOB.json>` | Nạp skill đã kiểm băm SHA-256 cùng tài liệu tham chiếu trong phạm vi `JOB` |
| `python -B wb.py --json project ready <id> --job <JOB.json> --approve-gate2` | Duyệt Gate 2 nguyên tử, kiểm state/recon, ghi checkpoint & receipt Chặng 3 |
| `python -B wb.py --json project lock-plan <id> ... --approve-plan` | Khóa mã băm SHA-256 bản kế hoạch (tự động kiểm trên `W3_BUILD`/`BUILD_W3` hoặc `--require-plan-lock`) |
| `python -B wb.py --json pack-context --project <id> ...` / `ingest-return --project <id> ...` | Đóng gói ngữ cảnh Web-AI (khóa kép Group `D`) và cách ly kết quả trả về |
| `python -B wb.py --json skills-sync --list` / `--source <id> --dry-run` | Liệt kê nguồn skill OSS bên ngoài hoặc xem trước/đồng bộ `<id>` vào `skills/local_catalog/` |

---

## 📚 Bản Đồ Tài Liệu & Lộ Trình

| Chủ Đề | Tài Liệu |
| :--- | :--- |
| **Hướng Dẫn Sử Dụng (VI / EN)** | [user-guide.vi.md](user-guide.vi.md) · [user-guide.md](user-guide.md) |
| **Đăng GitHub, Nền Tảng Đích & Trao Đổi 2 Chiều** | [Hướng Dẫn Tiếng Việt](publishing/two-way-exchange-guide.vi.md) · [Platform Index](publishing/INDEX.md) · [GitHub Playbook](publishing/github-publishing-and-community.md) |
| **Đặc Tả Quy Trình Lõi** | [new-onboarding.md](new-onboarding.md) · [execution-rhythm.md](execution-rhythm.md) · [communication-protocol.md](communication-protocol.md) |
| **Kiến Trúc, Preset & QA** | [presets/INDEX.md](../presets/INDEX.md) · [architecture.md](architecture.md) · [qa-funnel.md](qa-funnel.md) |
| **Nâng Cấp, Đóng Góp & Lịch Sử** | [UPGRADE.md](../UPGRADE.md) · [CONTRIBUTING.md](../CONTRIBUTING.md) · [extension-guide.md](extension-guide.md) · [CHANGELOG.md](../CHANGELOG.md) |

- **Đã Sẵn Sàng Sử Dụng:** Bộ lõi thuần stdlib (`wb.py` / `workbench_core`), quy trình 5 chặng `PDL-5W`, Step 0 `/apwu-new` + `project ready` nguyên tử, Plan Red-Team Gate (`project lock-plan`), `95` skill OSS + router hiểu phủ định, đủ `5` bộ `PDP` chuyên sâu (`domain-workflow`, `research`, `software-tool`, `desktop-web-app`, `automation`), cầu nối Web-AI khóa kép Group `D`, playbook `nlm`, cấu hình runtime trung tính, chuẩn 7 intent giao tiếp, cẩm nang đăng GitHub & trao đổi 2 chiều, và CI đa HĐH.
- **Kế Hoạch Sắp Tới:** Bổ sung thêm các bộ skill cộng đồng đã kiểm duyệt, projection cho các AI IDE mới, và tiếp tục tinh chỉnh theo góp ý thực chiến.

---

## 🤝 Cộng Đồng Đóng Góp

Mọi đóng góp gọn gàng, thực tế và không kéo thêm thư viện ngoài đều được trân trọng! Xem [CONTRIBUTING.md](../CONTRIBUTING.md), [extension-guide.md](extension-guide.md), [SECURITY.md](../SECURITY.md), và nhớ chạy xanh `python -B wb.py --json verify-core --portable` trước khi mở PR.

---

## ❓ Câu Hỏi Thường Gặp

<details>
<summary><strong>Thành phẩm sau khi làm xong có bị lệ thuộc vào kho APWU không?</strong></summary>

Không. APWU chỉ đóng vai trò xưởng thiết kế, xây dựng và kiểm chứng. Ứng dụng, CLI, file tự động hóa hay báo cáo khoa học bạn xuất xưởng chạy độc lập 100%.
</details>

<details>
<summary><strong>Kéo cập nhật mới từ <code>main</code> có làm mất dự án hoặc cấu hình cá nhân không?</strong></summary>

Không. Dự án riêng nằm trong `workspaces/` và cấu hình máy nằm trong `config/*.local.json` (đều đã git-ignore). Với dự án có ghim preset, `_project/pdp.json` dùng cơ chế xem trước diff 2 chiều (`2-Way Update Preview`) để bảo toàn tùy chỉnh cục bộ.
</details>

<details>
<summary><strong>Tôi có cần API key riêng, Docker hay <code>pip install</code> không?</strong></summary>

Không. Toàn bộ lõi chỉ dùng thư viện chuẩn Python 3.11–3.13 và dùng trực tiếp với trợ lý AI lập trình bạn đang có.
</details>

<details>
<summary><strong>Có áp dụng cho thư mục dự án đã có sẵn code từ trước không?</strong></summary>

Có. Chọn `RECONFIGURE_EXISTING` khi chạy `/apwu-new` để bọc thêm checkpoint, ranh giới `4-Surface` và chốt QA mà không phải viết lại từ đầu.
</details>

---

## 🙏 Ghi Nhận Nguồn Mở & Giấy Phép

- **92 skill từ 14 kho mã nguồn mở:** Xem danh sách chi tiết tại [README tiếng Anh](../README.md) và bản sao giấy phép đầy đủ trong `skills/third-party/*/` cùng [THIRD_PARTY_LICENSES.md](../THIRD_PARTY_LICENSES.md).
- **Giấy phép gốc:** **GNU Affero General Public License v3.0 (`AGPL-3.0`)** — xem [LICENSE](../LICENSE).
