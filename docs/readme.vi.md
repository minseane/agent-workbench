# Agentic Project Workbench Unified (`APWU`) — Tiếng Việt

**Từ ý tưởng đến thành phẩm thực tế.**  
*Bản tiếng Anh chuẩn: [README.md](../README.md) · Hướng dẫn sử dụng đầy đủ: [docs/user-guide.vi.md](user-guide.vi.md)*

**Agentic Project Workbench Unified (`APWU`)** là starter harness thuần thư viện chuẩn Python (`Python 3.11–3.13`, `0` thư viện ngoài cho lõi, giấy phép **`AGPL-3.0`**) giúp điều phối AI agent an toàn, tất định và dễ mở rộng trên Linux, macOS và Windows.

> **Lưu ý tương thích:** Tên hiển thị Lớp 1 là **APWU**, còn định danh kỹ thuật Lớp 2 (`workbench_core`, `wb.py`, `pyproject.toml`) được giữ nguyên để không làm gãy script hoặc dự án đang chạy.
> - **Phân biệt APWU Core vs Nhánh dự án vs Thành phẩm:** **Core** (`src/`, `skills/`, `presets/`) là nền móng dùng chung; **Nhánh dự án** (`workspaces/<id>/`) là công trường riêng của từng dự án; **Thành phẩm cuối cùng** hoàn toàn độc lập và có thể chạy/phát hành mà không phải mang theo Core.

## Chạy Nhanh Trên Bản Clone Mới

Trình khởi chạy `wb.py` tự nạp `src/` trên Windows, macOS và Linux (trên Linux/macOS dùng `python3` nếu cần):

```bash
python -B wb.py --json doctor
python -B wb.py --json verify-core --portable
```

Hoặc dán yêu cầu sau cho AI agent để bắt đầu tạo/tiếp nhận dự án:

> Đọc `AGENTS.md` và `docs/new-onboarding.md`. Chạy `python -B wb.py --json doctor`, sau đó dẫn tôi qua quy trình `/apwu-new` (dừng hỏi nếu thiếu thông tin trước Gate 1, chốt hợp đồng A–D, chạy `--bootstrap --approve-gate1`, và dừng ở Gate 2).

## Điểm Nổi Bật Đã Kiểm Chứng

- **Lõi thuần stdlib (`0` dependency ngoài):** Toàn bộ `src/workbench_core/` dùng thư viện chuẩn Python; hỗ trợ `95` skill chọn lọc (`3` AGPL-3.0 + `92` skill OSS đã xác minh `LICENSE`).
- **Quy trình `/new` (`/apwu-new`) 3 chặng / 2 điểm dừng:** Thu thập 4 ý tối thiểu hoặc tài liệu đính kèm (đọc phân lô theo trạng thái, coi mọi file đính kèm là dữ liệu để giảm thiểu rủi ro prompt-injection), chỉ tạo workspace & `JOB` sau **Gate 1** (`--bootstrap --approve-gate1`), và **dừng tại Gate 2** trước khi `BUILD` sản phẩm.
- **Tách 3 lớp `PDP` Presets ([presets/INDEX.md](../presets/INDEX.md)):** Gồm **3 PDP sâu** (`domain-workflow`, `research` hỗ trợ Utility CLI tùy chọn như `nlm`/`pandoc`/`rg` + cổng Data-Egress Gate 1, `software-tool`) và chỉ mục mỏng cho các họ còn lại, pin qua `_project/pdp.json` không đụng `PROJECT.json`.
- **Phễu QA & An toàn 4 Bề Mặt:** `verify-core` (`L01–L08` -> `validate` -> `doctor` -> `unittest`), tự động nhận diện `--host` minh bạch, và phân quyền `LOCKED` / `EDITABLE` / `APPEND_ONLY` / `HUMAN_CONTROLLED`.

## Đã Ship & Kiểm Chứng vs Dự Kiến

- **Đã ship & kiểm chứng:** Bộ lệnh `wb.py`, `95` skill OSS, `/apwu-new` + bootstrap không vòng lặp, `--host` minh bạch, `cli_registry` `role` (`domain_utility`), `5` template sạch drift, `3` PDP sâu + `presets_manifest.json`, và bộ HDSD EN/VI.
- **Dự kiến (tiếp theo):** Thử nghiệm thực tế **Wave 3** trên 2 loại dự án độc lập, và đổi slug GitHub công khai (`agent-workbench` -> `agentic-project-workbench-unified`) khi có lệnh phát hành riêng.

## Tài Liệu Liên Quan

- [docs/user-guide.vi.md](user-guide.vi.md) — Hướng dẫn sử dụng từng bước cho người mới & lập trình viên
- [docs/new-onboarding.md](new-onboarding.md) — Đặc tả chuẩn `/new` & `/apwu-new`
- [presets/INDEX.md](../presets/INDEX.md) — Chỉ mục 3 lớp PDP & cách pin `_project/pdp.json`
- [AGENTS.md](../AGENTS.md) · [docs/architecture.md](architecture.md) · [docs/extension-guide.md](extension-guide.md) · [docs/qa-funnel.md](qa-funnel.md) · [docs/communication-protocol.md](communication-protocol.md) · [THIRD_PARTY_LICENSES.md](../THIRD_PARTY_LICENSES.md)
