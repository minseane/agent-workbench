# Agent Workbench (Tiếng Việt)

*Bản tiếng Anh chuẩn OSS: [README.md](../README.md)*

**Agent Workbench** là bộ starter harness thuần Python chuẩn thư viện gốc (`Python 3.11–3.13`, `0` thư viện ngoài cho core, giấy phép **`AGPL-3.0`**) giúp điều phối AI agent an toàn, tất định và dễ mở rộng trên Linux, macOS và Windows.

## Khởi Động Trong 1 Phút Với AI Agent

Dán prompt sau cho Claude Code, Antigravity, Cursor hoặc Codex khi mở repo:

> Đọc `AGENTS.md` và xem lướt `skills/registry/skills_catalog_compact.json`. Chạy `python wb.py --json verify-core --portable`, dịch nhu cầu thành từ khóa kỹ thuật tiếng Anh rồi gọi `python wb.py --json route "<query>"`, sau đó nạp skill đã kiểm băm SHA-256 qua `python wb.py --json load <skill_id> --job <JOB.json>`.

## Tính Năng Cốt Lõi

- **Lõi thuần stdlib (Zero-dependency):** Mọi module trong `src/workbench_core/` dùng `100%` thư viện chuẩn Python (`dependencies = []`). *(Lưu ý: các script phụ trợ tùy chọn nằm trong `skills/third-party/*/scripts/` thuộc hệ sinh thái gốc của từng upstream skill.)*
- **Định tuyến & Nạp Skill Kiểm Băm SHA-256 (`95` skills):** Đóng gói `3` skill lõi `AGPL-3.0` + `92` skill chọn lọc từ `14` repo chính chủ (`MIT`, `Apache-2.0`, `BSD`, `GPL-3.0`, `AGPL-3.0`), lập chỉ mục gọn nhẹ (`skills_catalog_compact.json` < 48 KB) và kiểm tra băm SHA-256 từ `skills/registry/skills_index.json`. Tuyệt đối chặn vendor `CC-BY-NC` và repo thiếu `LICENSE`.
- **An Toàn 4 Bề Mặt (`config/harness_surfaces.json`):** Tách vùng `LOCKED`, `EDITABLE`, `APPEND_ONLY`, `HUMAN_CONTROLLED` và chặn symlink/junction (`L07` `--check-diff` là cổng kiểm cục bộ tùy chọn; CI mặc định chạy `--portable` với `L07 SKIP` minh bạch, cần branch protection nếu muốn cưỡng chế trên PR).
- **Cổng Kiểm Chứng Một Lệnh (`verify-core`):** Chạy tuần tự `lint (L01–L08) -> validate -> doctor -> unittest`.
- **Cách Ly Workspace & Máy Cá Nhân:** Thư mục `workspaces/<project>/` được git-ignore nên bạn có thể chạy `git init` độc lập trong từng workspace dự án con mà không làm bẩn repo gốc; file snapshot cục bộ `*.local.json` cũng được git-ignore hoàn toàn.
- **Đồng Bộ Skill Ngoài (`skills-sync`):** Kéo thêm gói skill ngoài vào `skills/local_catalog/` (git-ignored) chỉ bằng `urllib` + `zipfile` thuần stdlib, không cần Git Submodule.

## Chạy Nhanh

Trình khởi chạy `wb.py` tự động nạp `src/` trên cả Windows, macOS và Linux mà không cần thiết lập `PYTHONPATH` (trên Linux/macOS dùng `python3` nếu không có alias `python`, hoặc cài `pip install -e .` để dùng lệnh `workbench-core`):

```bash
python -B wb.py --json doctor
python -B wb.py --json verify-core
```

*(Hoặc chạy module trực tiếp: `PYTHONPATH=src python3 -B -m workbench_core --json verify-core` trên Linux/macOS; `$env:PYTHONPATH="src"; python -B -m workbench_core --json verify-core` trên Windows PowerShell.)*

## Các Lệnh CLI Thường Dùng

| Lệnh | Mục đích |
|---|---|
| `python wb.py --json doctor` | Kiểm tra môi trường, cảnh báo độ dài đường dẫn Windows, lint, catalog và QA fallback |
| `python wb.py --json verify-core` | Chạy cổng kiểm chứng đầy đủ: `lint -> validate -> doctor -> unittest` |
| `python wb.py --json route "<query>"` | Định tuyến truy vấn kỹ thuật tiếng Anh tới các skill phù hợp |
| `python wb.py --json load <skill_id> --job <JOB.json>` | Nạp nội dung skill kiểm băm SHA-256 trong phạm vi JOB |
| `python wb.py --json validate` | Kiểm tra registry, SHA-256 và giấy phép của toàn bộ skill |
| `python wb.py --json build-registry` | Tạo lại `skills_index.json` & `skills_catalog_compact.json` sau khi chỉnh sửa skill |
| `python wb.py --json skills-sync --list` | Liệt kê danh sách nguồn skill mở rộng |
| `python wb.py --json sync-capabilities --dry-run` | Xem trước kết quả dò CLI/MCP trên máy |

## Tài Liệu Liên Quan

- [AGENTS.md](../AGENTS.md) — Quy tắc làm việc cho AI agent
- [docs/architecture.md](architecture.md) — Sơ đồ kiến trúc 1 trang
- [docs/extension-guide.md](extension-guide.md) — Hướng dẫn thêm adapter, template, linter và skill
- [docs/qa-funnel.md](qa-funnel.md) — Phễu kiểm thử 3 tầng (`Tier 0 -> Tier 1 -> Tier 2`)
- [docs/communication-protocol.md](communication-protocol.md) — Nguyên tắc phản biện và phối hợp
- [THIRD_PARTY_LICENSES.md](../THIRD_PARTY_LICENSES.md) — Danh sách đầy đủ giấy phép `MIT` / `Apache-2.0` / `BSD` / `GPL-3.0` / `AGPL-3.0` của `92` skill bên thứ ba
