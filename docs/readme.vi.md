# Agentic Project Workbench Unified (`APWU`) — Tiếng Việt

**Từ ý tưởng đến thành phẩm thực tế.**  
*Bản tiếng Anh chuẩn: [README.md](../README.md) · Hướng dẫn sử dụng đầy đủ: [docs/user-guide.vi.md](user-guide.vi.md)*

Biến ý tưởng thô hoặc thư mục dự án có sẵn thành sản phẩm chạy được bằng chính các AI assistant bạn đang dùng — **0 thư viện Python ngoài cho lõi**, giấy phép `AGPL-3.0`, chạy mượt trên Windows, macOS và Linux.

| Điểm Mạnh Cho Người Dùng | Giá Trị Thực Tế |
|---|---|
| **Cá nhân hóa sâu theo từng dự án (`2 Lớp`)** | Tự chỉnh cách AI nói chuyện (`vibe` bình dân / `balanced` tiêu chuẩn / `expert` chuyên gia) riêng cho từng dự án trong `_project/state.md`, còn thói quen máy giữ ở `config/user_preferences.local.json` — bật/tắt tùy ý. |
| **Tự tiến hóa có chọn lọc (`CSE`)** | Lưu bài học đã kiểm chứng vào `_project/registers/`, tách mẫu quy trình `PDP` 3 lớp khỏi phần tùy biến riêng của bạn (`_project/pdp.json`), không làm phình nền móng. |
| **Khởi tạo `/apwu-new` với 2 Điểm Ngắt An Toàn** | Tuyệt đối không tạo file, cài tool hay đẩy dữ liệu ra mạng khi chưa qua **Gate 1**; cấu hình xong dừng tại **Gate 2** để bạn duyệt trước khi build sản phẩm. |
| **Tách bạch Core – Nhánh – Thành phẩm** | **Core** (`src/`, `skills/`, `presets/`) dùng chung; **Nhánh dự án** (`workspaces/<id>/`) cách ly riêng; **Thành phẩm** hoàn toàn độc lập, không phải gánh Core khi phát hành. |

> **Lưu ý tương thích:** Tên hiển thị Lớp 1 là **APWU**, còn định danh kỹ thuật Lớp 2 (`workbench_core`, `wb.py`, `pyproject.toml`) được giữ nguyên để không làm gãy script hoặc dự án đang chạy.

## Chạy Nhanh Trong 1 Phút (Clone Mới)

```bash
python -B wb.py --json doctor
python -B wb.py --json verify-core --portable
```

Sau đó gửi câu này cho AI agent trong repo:

> Đọc `AGENTS.md` và `docs/new-onboarding.md`. Chạy `python -B wb.py --json doctor`, dẫn tôi qua `/apwu-new` (dừng hỏi + Tool Discovery + `[Mặc định khuyến nghị]` trước Gate 1, `--bootstrap --approve-gate1`, và dừng ở Gate 2).

## Điểm Nổi Bật Đã Ship & Kiểm Chứng
- **`/apwu-new` + Stage 1 `Tool Discovery` ([new-onboarding.md](new-onboarding.md)):** Tự nhận diện IDE qua `doctor`, rà công cụ trên máy (`sync-capabilities --include-utilities`), **đề xuất Opt-in `NotebookLM CLI` (`nlm`)** khi làm dự án tài liệu lớn đi kèm **cổng xin phép Cloud `Data-Egress Gate`** (cấm upload ngầm), coi file đính kèm là dữ liệu.
- **Nhịp thực thi `Session / Wave / Stop` & `KV-Cache` ([execution-rhythm.md](execution-rhythm.md)):** Có sẵn 3 làn `Quick / Fast / Full`, `Feasibility Probe`, `Tried & Failed Guard` và 5 hướng thích nghi động.
- **Mời Cộng Đồng Đóng Góp:** Rất hoan nghênh PR/Issue từ cộng đồng để mở rộng thêm `PDP` ngành mới, skill OSS đã kiểm chứng, adapter cho IDE mới, vá lỗi và dịch thuật! Xem [extension-guide.md](extension-guide.md).

## Tài Liệu Liên Quan
- [docs/user-guide.vi.md](user-guide.vi.md) · [docs/user-guide.md](user-guide.md) — Hướng dẫn sử dụng từng bước EN/VI
- [docs/new-onboarding.md](new-onboarding.md) · [presets/INDEX.md](../presets/INDEX.md) — Đặc tả `/apwu-new` & kho `PDP` 3 lớp (`domain-workflow`, `research`, `software-tool`)
- [docs/execution-rhythm.md](execution-rhythm.md) · [docs/communication-protocol.md](communication-protocol.md) — Nhịp `Session/Wave/Stop` & giao thức trình độ `vibe | balanced | expert`
- [AGENTS.md](../AGENTS.md) · [docs/architecture.md](architecture.md) · [docs/extension-guide.md](extension-guide.md) · [docs/qa-funnel.md](qa-funnel.md) · [THIRD_PARTY_LICENSES.md](../THIRD_PARTY_LICENSES.md)
