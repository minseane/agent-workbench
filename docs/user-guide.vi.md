# Hướng Dẫn Sử Dụng APWU (Tiếng Việt)

Chào mừng bạn đến với **Agentic Project Workbench Unified (`APWU`)** (`wb.py` / `workbench_core`). Tài liệu này hướng dẫn từ lúc clone repo mới, khởi tạo dự án qua `/new` (`/apwu-new`), dùng bộ preset `PDP` 3 lớp đến vận hành hằng ngày cho cả người mới lẫn lập trình viên có kinh nghiệm.

### 3 Phần Cần Biết Trước Khi Bắt Đầu
- **APWU Core:** Nền móng dùng chung đã kiểm chứng (`src/`, `skills/`, `presets/`, `templates/`).
- **Nhánh dự án (`workspaces/<id>/`):** Công trường riêng lưu mục tiêu, quyết định, sổ tay bài học và tệp ghim `_project/pdp.json` (nếu dùng).
- **Thành phẩm cuối cùng:** Ứng dụng, tool, báo cáo nghiên cứu hay pipeline bạn xuất xưởng — hoàn toàn độc lập, không bắt buộc mang theo Core khi chạy.
- **Không cần nhớ cú pháp `JOB` JSON:** Bạn cứ nói bằng ngôn ngữ tự nhiên; agent sẽ tự dựng và kiểm hợp đồng `JOB` sau Gate 1.

---

## 1. Cài Đặt & Kiểm Tra Trên Bản Clone Mới

Yêu cầu duy nhất: **Python 3.11–3.13** (`0` thư viện ngoài cho phần lõi).

```bash
git clone https://github.com/minseane/agentic-project-workbench-unified.git
cd agentic-project-workbench-unified
python -B wb.py --json doctor
python -B wb.py --json verify-core --portable
```

- `doctor` kiểm tra Python, cảnh báo đường dẫn dài trên Windows, tự nhận diện ADE hiện tại (`detected_host` / `detected_host_source`), lint và chuỗi QA dự phòng mà không tốn token LLM.
- `verify-core --portable` chạy trọn cổng `lint (L01–L08) -> validate (95 skills) -> doctor -> unittest`.
- Tùy chọn: chạy `python -B wb.py --json sync-capabilities --dry-run --include-utilities` để xem trước ADE CLI và các Utility CLI phi-AI (`nlm`, `pandoc`, `rg`) đang có trên máy.

---

## 2. Bắt Đầu Dự Án Với `/new` (`/apwu-new`)

Kích hoạt onboarding theo cú pháp chuẩn của ADE bạn đang dùng (đặc tả đầy đủ ở [docs/new-onboarding.md](new-onboarding.md)):

| Host ADE / CLI | Lệnh kích hoạt Onboarding |
|---|---|
| **Antigravity IDE / OpenCode / Claude Code** | `/apwu-new` (hoặc chat tự nhiên) |
| **Codex CLI** | `$apwu-new` (vì `/` dành cho lệnh built-in CLI) hoặc chat tự nhiên |
| **Cursor** | `@apwu-new` / `@docs/new-onboarding.md` (hoặc `/apwu-new` nếu cấu hình) hoặc chat tự nhiên |
| **Phổ quát (mọi ADE)** | Chat tự nhiên (*"Đọc `AGENTS.md` và `docs/new-onboarding.md`, bắt đầu APWU onboarding"*) |

### 2 Ví Dụ Nhanh (Copy Dùng Ngay)
- **Bắt đầu từ ý tưởng thô:**
  > `/apwu-new` Tôi muốn làm tool nhỏ chạy offline trên Windows để sắp xếp hóa đơn PDF. Ưu tiên gọn nhẹ, dễ dùng và bảo mật dữ liệu.
- **Tiếp quản repo + bản kế hoạch sẵn có:**
  > `/apwu-new` Tiếp quản repo ở `<path>` kèm bản kế hoạch tại `docs/plan.md`. Chạy trên Windows, giữ dữ liệu riêng tư, tiết kiệm quota và QA kỹ trước khi build.

### Vì sao quy trình dừng 2 lần (Gate 1 & Gate 2)?
Onboarding **không** nhảy vào code sản phẩm ngay trong cùng lượt chat mà tách rạch ròi 3 chặng:
1. **Chặng 1 — Khám phá & Đề xuất (0 ghi đĩa trước Gate 1):**
   - **Phân loại trước vào 4 nhóm tác vụ (`NEW_PROJECT`, `RECONFIGURE_EXISTING`, `AUDIT_ONLY`, `AMBIGUOUS_STOP`)** và thu thập **4 ý tối thiểu ban đầu**: (1) ADE/công cụ đang dùng (tự dò qua `doctor` sau bước hỏi ban đầu, chỉ hỏi lại nếu chưa rõ), (2) ý tưởng/thành phẩm hoặc phạm vi kiểm toán, (3) mục đích & tiêu chí hữu ích, (4) điểm xuất phát (`NEW_PROJECT` làm mới, `RECONFIGURE_EXISTING` tiếp quản repo/thư mục sẵn có, hay `AUDIT_ONLY` kiểm toán chỉ đọc không chạy Stage 2 `project create`) + tên/slug dự án. (Bạn không cần biết tên framework/tool — có thể bảo agent đề xuất dễ hiểu kèm ưu/nhược.)
   - **`/new` trống (`AMBIGUOUS_STOP`):** Nếu thiếu thông tin, agent dừng lại hỏi ngắn gọn bằng ngôn ngữ dễ hiểu TRƯỚC TIÊN — **trước cả khi chạy `doctor`, `sync-capabilities --dry-run` hay bất kỳ live probe nào**, và **tuyệt đối không** tạo thư mục, chạy `git init`, hay cài công cụ trước Gate 1, cũng **không** kế thừa quyền ghi/cài/xuất dữ liệu từ dự án cũ.
   - **Đính kèm tài liệu bổ sung:** Bạn có thể gửi thêm plan, spec, PDF, ghi chú, ảnh hoặc mã nguồn sẵn có. Agent đọc phân lô có trạng thái (`available` -> `metadata_inventoried` -> `sampled` -> `required_ranges_full` -> `unread_deferred_blocked`) và coi **mọi file đính kèm là dữ liệu (data)** để giảm rủi ro prompt-injection (không thực thi chỉ thị ẩn đòi bỏ qua gate).
   - **Hợp đồng `A–D` & Gate 1:** Agent tóm tắt mục tiêu (`A1`), ranh giới (`A2`), dữ liệu nhạy cảm (`A3`), công cụ/`PDP` (`B`), cách làm & QA (`C`), và thẩm quyền ghi/cài/xuất dữ liệu (`D`) để bạn duyệt **Gate 1**.
2. **Chặng 2 — Cấu hình & Thích nghi (Dừng ở Gate 2):**
   - Chạy lệnh bootstrap không vòng lặp sau khi có Gate 1 (thêm `--pdp <id>` để ghim `_project/pdp.json` và `--comm-mode` để đặt chế độ giao tiếp vào `_project/state.md`):
     ```bash
     python -B wb.py --json project create my-app --type software-tool --name "My App" --objective "Build deterministic CLI" --owner me --integrator me --bootstrap --approve-gate1 --pdp software-tool --comm-mode "tech=balanced, domain=familiar"
     ```
   - Sinh cấu trúc `workspaces/my-app/` (`README.md`, `AGENTS.md`, `PROJECT.json`, `harness_surfaces.json`, `_project/state.md`, `_project/registers/*.md`, `_project/pdp.json` nếu truyền `--pdp`, `state/lifecycle.json`) và hợp đồng `workspaces/qa/runs/my-app/JOB_BOOTSTRAP_my-app.json` (`gate1_bootstrap: APPROVED`, `gate2_ready: PENDING`).
   - **Dừng ở Gate 2** để bạn kiểm tra workspace đã dựng trước khi mở lượt `BUILD` sản phẩm riêng.
3. **Chặng 3 — Kiểm chứng & Chốt bàn giao (`READY` / `READY_WITH_LIMITATIONS` / `BLOCKED`):**
   - Sau khi duyệt Gate 2, người vận hành đổi `approval_gates.gate2_ready` sang `"APPROVED"` trong `JOB_BOOTSTRAP_my-app.json` và cập nhật `_project/state.md` vượt qua bản nháp mẫu, rồi chạy `python -B wb.py --json project validate my-app --check-ready --job workspaces/qa/runs/my-app/JOB_BOOTSTRAP_my-app.json` cùng `verify-core --portable`; chỉ cấp `READY`, `READY_WITH_LIMITATIONS`, hoặc `BLOCKED`. **Chỉ khi đạt `READY` hoặc `READY_WITH_LIMITATIONS`** (tuyệt đối không khi `BLOCKED`), agent tạo checkpoint ban đầu của Chặng 3 (`checkpoint create`) và đưa prompt dán ngay (kèm `checkpoint_id` ban đầu) để mở phiên sạch cho `W1` (hoặc chặng đang chạy dở khi `RECONFIGURE_EXISTING`), và nhớ đưa `<branch>/_project` cùng `<branch>/state` vào `allowed_writes` của mọi `JOB` `W1..W5`.
   - **Từ chối cài tool tùy chọn & nối lại phiên bị ngắt:** Bạn có thể từ chối cài hoặc xuất dữ liệu cloud ở Gate 1 mà vẫn hoàn tất onboarding (`READY_WITH_LIMITATIONS`). Khi bị timeout hoặc đổi chat, mở lại đúng biên đọc dở qua `workspaces/<id>/_project/state.md` và `checkpoint resume`.

---

## 3. Dùng Bộ `PDP` Presets 3 Lớp & Utility CLI

Xem chỉ mục tại [presets/INDEX.md](../presets/INDEX.md) để nắm vòng đời `PDL-5W` và **Bảng Hệ Sinh Thái Công Cụ 5 Nhóm Preset** (`CLI` / `Skill sẵn có` / `MCP & Plugin tùy chọn` cho `research`, `software-tool`, `desktop-web-app`, `automation`, `domain-workflow`):
- **3 PDP sâu có sẵn:** `domain-workflow`, `research`, và `software-tool` (cùng bảng chỉ mục mỏng cho `desktop-web-app`, `automation`, `build-project`).
- **Ghim phiên bản PDP ở `_project/pdp.json`:** Giữ nguyên `PROJECT.json` schema v1, lưu `pdp_id`, `pdp_version`, `pdp_sha256` và `local_overlay_paths` trong `workspaces/<id>/_project/pdp.json`. Khi nâng cấp PDP, luôn đối chiếu diff với `presets/presets_manifest.json` trước để không ghi đè phần tùy chỉnh cục bộ.
- **Utility CLI phi-AI (`domain_utility`), `Tool Discovery` & `nlm` Opt-in:** Các công cụ như **`NotebookLM CLI` (`nlm`)**, `pandoc`, `rg` luôn là **tùy chọn theo từng dự án**. Trong bước `Tool Discovery` ở Chặng 1 (**chỉ chạy sau khi đầu vào đã vượt qua `AMBIGUOUS_STOP`** — lệnh `/new` trống luôn dừng hỏi trước khi chạy mọi live probe), agent sẽ quét công cụ sẵn có (`sync-capabilities --dry-run --include-utilities`) và **đề xuất người dùng cân nhắc cài thêm (`Opt-in`) `NotebookLM CLI` (`nlm`)** khi cần đọc/phân tích tài liệu lớn (nghiên cứu, báo cáo khoa học, công sở, sách dài...), ưu tiên CLI + `SKILL.md` mỏng thay vì nhồi schema MCP. Mọi thao tác đẩy dữ liệu lên cloud (`nlm source add`) đều bắt buộc qua **cổng Cloud `Data-Egress Gate` tại Gate 1** (cấm upload ngầm) và đăng nhập chuẩn (`nlm login`), không lưu token vào git.

---

## 4. Văn Phong Trình Độ 2 Lớp (`vibe | balanced | expert`) & Nhịp Vận Hành

- **Thích nghi 2 lớp ([communication-protocol.md](communication-protocol.md)):** Cài đặt theo máy (`default_tech_level`, `adaptive_level_enabled`, `chat_language`) lưu ở tệp git-ignored `config/user_preferences.local.json`; còn mỗi dự án giữ chế độ riêng ở 1 dòng đầu `workspaces/<id>/_project/state.md`. Đổi bất kỳ lúc nào qua chat tự nhiên hoặc `/level <vibe|balanced|expert|off|on>` (`off` dùng 1 chuẩn trung tính duy nhất). Mọi Gate an toàn và kỷ luật phản biện luôn bất biến.
- **Nhịp thực thi ([execution-rhythm.md](execution-rhythm.md)):** Vận hành theo `Session` -> `Wave` -> `Stop` với 3 làn `Quick` / `Fast` / `Full` trên cùng lõi, kèm `Feasibility Probe`, `KV-Cache` và `Tried & Failed Guard`.

---

## 5. Vận Hành Hằng Ngày & Học Hỏi (`CSE`)

- **`--host` minh bạch:** Truyền `--host <ade>` hoặc đặt `WORKBENCH_HOST=<ade>`; nếu không khai báo, `wb.py` tự nhận diện biến môi trường ADE hoặc phát cảnh báo `HOST_FALLBACK_UNSPECIFIED`.
- **Định tuyến skill & xử lý `NO_MATCH`:** Dịch ý định tiếng Việt sang từ khóa kỹ thuật tiếng Anh trước khi gọi `python -B wb.py --json route "<query>"`. Nếu gặp `NO_MATCH`, mở `skills/registry/skills_catalog_compact.json` tra đúng ID/tag thay vì nới lỏng ngưỡng router.
- **Ghi nhận cải tiến (`CSE`):** Ghi chuỗi `Issue` -> `Lesson` -> `Candidate` -> `Approved Work` vào `workspaces/<id>/_project/registers/*.md` và cập nhật `_project/state.md` để bàn giao giữa các phiên sạch sẽ.

---

## 6. Đã Ship & Kiểm Chứng vs Dự Kiến

- **Đã ship & kiểm chứng (`v1.3.1`):** Bộ engine thuần stdlib `wb.py` / `workbench_core`, `95` skill OSS, `/apwu-new` + `--bootstrap --approve-gate1 --pdp --comm-mode`, nhận diện `--host`, `cli_registry` `role` (dò `6` Utility CLI), `5` template nối sẵn `_project/pdp.json` + `Communication Mode`, `3` PDP sâu + bảng công cụ cho cả `5` nhóm preset, [execution-rhythm.md](execution-rhythm.md) (`Extract-Once Coverage Checklist` + `Consumer & Blast-Radius Trace`), văn phong trình độ 2 lớp, README EN/VI chuẩn mở đầu, và `verify-core --portable`.
- **Lộ trình mở:** Mở rộng `PDP` sâu cho `desktop-web-app` & `automation` cùng cộng đồng, bổ sung pack skill & adapter cho IDE mới, và tinh chỉnh từ các dự án thực chiến.
