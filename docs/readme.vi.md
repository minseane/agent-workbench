# Agent Workbench (Tiếng Việt)

*Bản tiếng Anh chuẩn OSS: [README.md](../README.md)*

**Agent Workbench** là bộ starter harness thuần Python chuẩn thư viện gốc (`Python 3.11–3.13`, `0` thư viện ngoài, giấy phép `MIT`) giúp điều phối AI agent an toàn, tất định và dễ mở rộng trên Linux, macOS và Windows.

## Tính Năng Cốt Lõi

- **Không dependency ngoài:** Chỉ dùng thư viện chuẩn Python, chạy CI/local trong vài giây.
- **Định tuyến & Nạp Skill Kiểm Băm SHA-256:** Đóng gói 3 skill lõi `MIT` + 64 skill chọn lọc (`MIT` / `Apache-2.0`) kèm mục lục gọn nhẹ (`skills_catalog_compact.json`) và kiểm tra toàn vẹn SHA-256 trong `skills/registry/skills_index.json`.
- **An Toàn 4 Bề Mặt (`config/harness_surfaces.json`):** Tách rõ vùng `LOCKED`, `EDITABLE`, `APPEND_ONLY`, `HUMAN_CONTROLLED`, chống symlink/junction thoát workspace.
- **Cổng Kiểm Chứng Một Lệnh (`verify-core`):** Chạy tuần tự `lint (L01–L08) -> validate -> doctor -> unittest`.
- **Tách Cấu Hình Máy Cá Nhân (`*.local.json`):** Mọi snapshot `cli/mcp/plugin/runtime` cục bộ đều bị `.gitignore` bỏ qua, không làm bẩn repo.
- **Đồng Bộ Skill Ngoài (`skills-sync`):** Kéo thêm gói skill ngoài vào `skills/local_catalog/` (git-ignored) chỉ bằng `urllib` + `zipfile` thuần stdlib, không cần Git Submodule.

## Chạy Nhanh

### Linux / macOS
```bash
PYTHONPATH=src python3 -B -m workbench_core --json doctor
PYTHONPATH=src python3 -B -m workbench_core --json verify-core
```

### Windows (PowerShell)
```powershell
$env:PYTHONPATH = "src"
python -B -m workbench_core --json doctor
python -B -m workbench_core --json verify-core
```

## Tài Liệu Liên Quan

- [AGENTS.md](../AGENTS.md) — Quy tắc làm việc cho AI agent
- [docs/architecture.md](architecture.md) — Sơ đồ kiến trúc 1 trang
- [docs/extension-guide.md](extension-guide.md) — Hướng dẫn thêm adapter, template, linter và skill
- [docs/qa-funnel.md](qa-funnel.md) — Phễu kiểm thử 3 tầng (`Tier 0 -> Tier 1 -> Tier 2`)
- [THIRD_PARTY_LICENSES.md](../THIRD_PARTY_LICENSES.md) — Danh sách đầy đủ giấy phép `MIT` / `Apache-2.0` của 64 skill bên thứ ba
