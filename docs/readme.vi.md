# Agentic Project Workbench Unified (`APWU`) — Tiếng Việt

[![CI](https://github.com/minseane/agentic-project-workbench-unified/actions/workflows/ci.yml/badge.svg)](https://github.com/minseane/agentic-project-workbench-unified/actions/workflows/ci.yml)
![Python 3.11–3.13](https://img.shields.io/badge/Python-3.11%E2%80%933.13%20stdlib-blue)
![Dependencies: Zero](https://img.shields.io/badge/Dependencies-Zero-brightgreen)
![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0-orange)

**Từ ý tưởng của bạn đến thành phẩm thực tế — an toàn, nhất quán và vừa vặn trình độ từng người.**  
*English README: [README.md](../README.md) · Hướng dẫn chi tiết: [Tiếng Việt](user-guide.vi.md) | [English](user-guide.md)*

Nhiều cách dùng AI code hiện nay hay nhảy vào viết file bừa khi chưa chốt phạm vi, nói toàn thuật ngữ khó hiểu hoặc nhồi đủ thứ thư viện gây nặng máy. **APWU** biến chính các AI assistant bạn đang có (`Antigravity`, `Claude Code`, `Codex CLI`, `OpenCode`, `Cursor`, `VS Code`) thành một xưởng làm việc gọn nhẹ, kỷ luật, **0 thư viện Python ngoài cho lõi**.

```text
  Ý Tưởng Hoặc Thư Mục Dự Án Có Sẵn
        │
        ▼  /apwu-new  (Hỏi gọn dễ hiểu + Gợi ý công cụ · 0 ghi đĩa trước khi duyệt)
  [ Gate 1: Duyệt Mục Tiêu, Công Cụ & Quyền Đẩy Dữ Liệu Lên Cloud ]
        │
        ▼  Không Gian Dự Án Riêng (lưu trạng thái, bài học và văn phong giao tiếp riêng)
  [ Gate 2: Kiểm Tra Lại Không Gian Vừa Dựng Trước Khi Build ]
        │
        ▼  Lập Kế Hoạch -> Làm -> QA Độc Lập  ──▶  Thành Phẩm Độc Lập
                                                    └─ Chỉ rút bài học tốt về Core (CSE)
```

## Vì Sao Nên Dùng APWU?

| Nhu Cầu Thực Tế Của Bạn | Giá Trị APWU Mang Lại |
|---|---|
| **Cá nhân hóa sâu theo đúng trình độ của bạn** | Chọn cách nói chuyện bình dân 0% thuật ngữ (`vibe`), tiêu chuẩn (`balanced`), hoặc chuyên gia (`expert`) **riêng cho từng dự án**. Thói quen cá nhân được nhớ sẵn qua các dự án sau, đồng thời dự án cũ tự nâng nhịp khi bạn rành dần — hoặc tắt hẳn bất kỳ lúc nào bằng `/level off`. |
| **Tự tiến hóa thông minh, không phình máy (`CSE`)** | Bài học đã kiểm chứng được ghi gọn vào sổ tay từng dự án và các bộ quy trình mẫu theo phiên bản; hệ thống ngày càng khôn lên mà không biến thành prompt khổng lồ hay ghi đè tùy biến riêng của bạn. |
| **An toàn 2 điểm dừng & Tôn trọng quyền riêng tư** | `/apwu-new` dừng hỏi rõ ràng trước khi tạo bất kỳ file hay cài tool nào. Khi quét tìm công cụ hỗ trợ — bao gồm đề xuất Opt-in **`NotebookLM CLI` (`nlm`)** để đọc chùm tài liệu khổng lồ — mọi thao tác đẩy file ra mạng đều bị khóa sau **Cổng xin phép Cloud (`Data-Egress Gate`)**. |
| **Không khóa cứng hãng AI & Chạy đa nền tảng** | Thuần Python 3.11–3.13 chuẩn (`wb.py` / `workbench_core`), tích hợp `95` skill mã nguồn mở đã kiểm duyệt giấy phép, chạy đồng nhất trên Windows, macOS và Linux (`AGPL-3.0`). |

## Chạy Nhanh Trong 1 Phút

```bash
git clone https://github.com/minseane/agentic-project-workbench-unified.git
cd agentic-project-workbench-unified
python -B wb.py --json verify-core --portable
```

*(Trên macOS/Linux dùng `python3` nếu máy chưa gắn lệnh `python`.)* Sau đó mở thư mục này trong AI assistant của bạn và kích hoạt onboarding đúng theo ADE:

| Host ADE / CLI | Lệnh kích hoạt Onboarding |
|---|---|
| **Antigravity IDE / OpenCode / Claude Code** | `/apwu-new` (hoặc chat tự nhiên) |
| **Codex CLI** | `$apwu-new` (vì `/` dành cho lệnh built-in CLI) hoặc chat tự nhiên |
| **Cursor** | `@apwu-new` / `@docs/new-onboarding.md` (hoặc `/apwu-new` nếu cấu hình) hoặc chat tự nhiên |
| **Phổ quát (mọi ADE)** | Chat tự nhiên: *"Đọc `AGENTS.md` và `docs/new-onboarding.md`, bắt đầu APWU onboarding"* |

> *"Đọc `AGENTS.md` và `docs/new-onboarding.md`. Giúp tôi khởi tạo dự án mới bằng `/apwu-new` — hỏi tôi bằng ngôn ngữ dễ hiểu xem tôi định làm gì, gợi ý công cụ phù hợp kèm mặc định an toàn, và dừng xin duyệt trước khi tạo file."*

## Những Gì Bạn Có Thể Xây Dựng Với APWU

1. **Công cụ & CLI (`software-tool`):** Dựng tiện ích chạy local ổn định, kiểm thử tự động và đóng gói sạch sẽ.
2. **Nghiên cứu tài liệu lớn (`research`):** Đọc PDF dài, báo cáo khoa học hoặc sách dày theo từng lô có kiểm tra chéo nguồn — tùy chọn Opt-in `nlm` khi bạn muốn phân tích hàng chục tài liệu lớn trên NotebookLM và chủ động cho phép upload.
3. **Quy trình nhiều công đoạn (`domain-workflow`):** Quản lý dự án chuyên ngành có bộ luật riêng, cổng duyệt rõ ràng và tách biệt hoàn toàn khỏi lõi Core.
4. **Tiếp quản thư mục/repo có sẵn (`RECONFIGURE_EXISTING`):** Áp dụng kỷ luật kiểm thử, sổ bài học và nhịp `Session/Wave/Stop` vào dự án đang chạy dở mà không phải đập đi làm lại.

## Trạng Thái Thực Tế (`v1.3.1`) & Lộ Trình Mở

| Trạng thái | Chi tiết |
|---|---|
| **Đã Ship & Kiểm Chứng (`v1.3.1`)** | Bộ lõi thuần stdlib `workbench_core` + `wb.py`, `95` skill OSS kiểm tra SHA-256, `/apwu-new` 3 chặng / 2 điểm dừng (`--bootstrap --approve-gate1 --pdp --comm-mode`), tự nhận diện `--host`, `5` khung mẫu dự án nối sẵn `_project/pdp.json` + `Communication Mode`, `3` bộ `PDP` sâu + **Bảng Hệ Sinh Thái Công Cụ 5 nhóm preset** ([presets/INDEX.md](../presets/INDEX.md)), [execution-rhythm.md](execution-rhythm.md) (`Session/Wave/Stop`, `KV-Cache`, chống sót ý/kế hoạch nông), giao tiếp trình độ 2 lớp, và CI xanh trên Ubuntu, Windows, macOS. |
| **Lộ Trình Mở (`Planned`)** | Cùng cộng đồng làm dày thêm `PDP` cho `desktop-web-app` & `automation`, bổ sung thêm pack skill/adapter cho các IDE mới và tiếp tục tinh chỉnh từ phản hồi thực tế. |

## Cộng Đồng Đóng Góp

**APWU được thiết kế để tự lớn lên nhờ đóng góp thực chiến của cộng đồng và khả năng cá nhân hóa cao cho từng người dùng.** Mọi đóng góp dưới đây đều cực kỳ giá trị:
- **Góp quy trình mẫu (`PDP`) cho ngành mới:** Khoa học dữ liệu, thiết kế UI, vận hành hệ thống, tự động hóa văn phòng hay nghiên cứu học thuật.
- **Mở rộng hệ sinh thái công cụ:** Bổ sung `SKILL.md` đã kiểm chứng, bộ dò Utility CLI mới hoặc projection cho các AI IDE khác.
- **Thử nghiệm, dịch thuật & góp ý lỗi thực tế:** Mở issue khi thấy bước hướng dẫn nào còn rườm rà, thuật ngữ khó hiểu hoặc vướng lỗi trên Windows/macOS/Linux.

Xem [extension-guide.md](extension-guide.md) và kiểm tra trước khi gửi PR bằng `python -B wb.py --json verify-core --portable`.

## Lệnh Chính & Bản Đồ Tài Liệu

| Lệnh | Tác dụng |
|---|---|
| `python -B wb.py --json doctor` | Kiểm tra Python, AI IDE đang dùng, lint và chuỗi QA dự phòng (0 tốn token LLM) |
| `python -B wb.py --json verify-core --portable` | Chạy cổng kiểm chứng đầy đủ (`lint -> validate -> doctor -> unittest`) |
| `python -B wb.py --json sync-capabilities --dry-run --include-utilities` | Xem trước ADE CLI và các Utility CLI (`nlm`, `pandoc`, `rg`, `uv`, `ffmpeg`, `yt-dlp`) |
| `python -B wb.py --json route "<từ khóa tiếng Anh>"` | Tìm skill phù hợp trong danh mục |
| `python -B wb.py --json load <skill_id> --job <JOB.json>` | Nạp skill đã kiểm chứng SHA-256 trong phạm vi `JOB` |

- **Tài liệu & Đặc tả:** [user-guide.vi.md](user-guide.vi.md) | [user-guide.md](user-guide.md) · [new-onboarding.md](new-onboarding.md) · [presets/INDEX.md](../presets/INDEX.md) · [execution-rhythm.md](execution-rhythm.md) · [communication-protocol.md](communication-protocol.md) · [architecture.md](architecture.md) · [extension-guide.md](extension-guide.md) · [qa-funnel.md](qa-funnel.md) · [AGENTS.md](../AGENTS.md) · [CHANGELOG.md](../CHANGELOG.md)

## Ghi Nhận Nguồn Mở & Giấy Phép
- **92 skill từ 14 kho mã nguồn mở:** Xem bảng đầy đủ tại [README.md](../README.md) và chi tiết giấy phép tại [THIRD_PARTY_LICENSES.md](../THIRD_PARTY_LICENSES.md).
- **Giấy phép gốc:** GNU Affero General Public License v3.0 (`AGPL-3.0`) — xem [LICENSE](../LICENSE).
