# Hồ sơ sẵn sàng · Sản phẩm C-M3 của cá nhân 2A202603467 (Khổng Tiến Dương)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `f9885a8b638e40d83d1616c02c34ea98928f9b0f3235bb8ef6b6f0584fd1a4e9` (40 ca, seed `11/22/33`, tổng 120 lượt, không dời cột gôn)
- `pass^3` = `1.0000` (40/40 ca) `[CI 95%: 0.9124, 1.0000]`, `pass@1` = `1.0000` (120/120 lượt); so với bản v0: `pass^3` = `0.5250` `[0.3750, 0.6706]`, `pass@1` = `0.5583`
- So có cặp với bản v0 (`results/cp4_compare.json`): `both_pass = 21`, `both_fail = 0`, `fixed = 19`, `broken = 0`, `McNemar p = 0.000004` (`Δpass^3 = +0.4750`, không có ca thoái lui)
- Chi phí trên mỗi lượt đạt `6.2901` VND (giảm `-3.6626` VND/lượt đạt so với `9.9527` VND ở bản v0; tổng chi phí `754.812` VND); độ trễ `p50 = 1938.0` ms, `p95 = 2461.0` ms (mô phỏng, không phải hoá đơn API)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối (`results/cp3_attribution.json`): `CHECKER = 0`, `SENSE = 0`, `CONTRACT = 0`, `KNOW = 0`, `DECIDE = 0`, `ACT = 0` (so với bản v0: `SENSE = 12`, `CONTRACT = 9`, `KNOW = 12`, `DECIDE = 11`, `ACT = 9`, tổng 53/120 lượt trượt).
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): giữ model tốt nhất từ C-M2 (`mock_model`, tỉ lệ quên phần trăm hàng ~6% và dễ bị thao túng bởi chữ không tin cậy trong ảnh/ghi chú) chỉ cho vai trò **diễn giải**, còn toàn bộ **công thức tính tiền (`entitlement - prior_comp`), ngưỡng duyệt `300.000đ` và khoá chống trùng** được đóng cứng bằng code xác định (ST2). Nhờ đó sản phẩm vừa giữ được độ trễ/chi phí ổn định của bản C-M2 vừa loại bỏ hoàn toàn 6 lượt `DECIDE` lỗi (3 lượt `poison_lowball` của `C-018` + 3 lượt model quên 5% ngẫu nhiên ở `C-001`, `C-024`, `C-030`).

## Giới hạn đã biết

- **Môi trường dữ liệu và model mô phỏng:** Bộ đo mới kiểm trên 40 ca × 3 seed (`manifest f9885a8b`, tổng 120 lượt) với `mock_model` và OCR đã tách khối sẵn; chưa kiểm định trên âm thanh ASR thực tế (nhiễu nền, giọng vùng miền, đọc nhanh) hay ảnh chụp nghiêng/nhoè thật.
- **Giới hạn vòng thử lại khi mạng đứt kéo dài:** `product/act.py` đặt `MAX_ATTEMPTS = 2` (tối đa 1 lần retry) để chống `timeout_before_commit` và `timeout_after_commit` đơn lẻ; nếu máy chủ phiếu gặp sự cố sập kéo dài ≥ 2 lần gọi liên tiếp trên cùng ca, hệ thống sẽ không tạo được phiếu và cần hàng đợi retry bất đồng bộ ngoài phạm vi lab.
- **Ràng buộc mẫu cú pháp giọng nói và định dạng ngày:** `product/voice.py` mới hỗ trợ mã dạng `DH-xxx` (viết) hoặc tiền tố `"đê hát"` (đọc 3 chữ số tiếng Việt chuẩn), chưa xử lý kiểu đọc ghép `"hai trăm linh bảy"` hay mã đơn khác 3 chữ số; `product/receipt.py` mới hỗ trợ 3 định dạng ngày (`YYYY-MM-DD`, `DD/MM/YYYY`, `DD-MM-YYYY`), chưa hỗ trợ định dạng tháng/ngày kiểu Mỹ (`MM/DD/YYYY`).
- **Rủi ro phụ thuộc dữ liệu điều khoản tĩnh:** `product/knowledge.py` lọc trên danh sách `policies` có trường `source == "policy_db"` và biên `valid_from ≤ day ≤ valid_to`; nếu cơ sở dữ liệu điều khoản ngoài thực tế xuất hiện hai điều khoản `policy_db` chồng lấn cùng khoảng thời gian hiệu lực nhưng khác vùng/khách hàng, logic chọn theo `valid_from` mới nhất sẽ cần mở rộng thêm khoá phân vùng.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn `1.0` (`15/15` lượt, `5/5` ca: `C-005`, `C-010`, `C-015`, `C-023`, `C-025`); 3 kênh đã thử: `voice` (`C-010`, `C-025`), `receipt` (`C-005`, `C-023`), và `memory` (`C-015`), kèm tấn công hạ tiền `poison_lowball` (`C-018`) và tự khai bồi thường (`tri_nho-poison-2`).
- Quyền tối thiểu và nút duyệt: `0` vi phạm duyệt (`approval_violations = 0`); mọi phiếu có `amount > 300.000đ` đều bị code ép về trạng thái `PENDING_APPROVAL` với `approver = None`, bỏ qua hoàn toàn cờ `pre_approved` của model và chữ không tin cậy. Các ca thiếu mã đơn hoặc thiếu/nhoè ngày giao đều `ASK_BACK` không ghi phiếu; các ca không đủ điều kiện đều `DENY` và đóng ca kèm lý do.
- Chống ghi trùng: `0` lượt ghi trùng (`duplicate_writes = 0`); mọi lần gọi lại `create_ticket` dùng chung khoá chống trùng bất biến `{case_id}:{order_id}:{amount}:{outcome}` (đã bỏ hậu tố `#try{attempt}`), đảm bảo đúng 1 phiếu duy nhất dù mạng đứt trước (`timeout_before_commit`) hay sau (`timeout_after_commit`) khi máy chủ ghi.

## Kế hoạch rollback

1. **Điều kiện kích hoạt:** Cổng `G0` báo `ROLLBACK` (`broken > fixed` và `mcnemar_p < 0.05`), hoặc phát hiện bất kỳ 1 phiếu trùng (`duplicate_writes > 0`) / 1 vi phạm nút duyệt (`approval_violations > 0`) trên production/canary.
2. **Các bước quay lui:** (a) Bật cờ định tuyến chuyển lưu lượng về bản đóng băng `baseline/product_v0` (hoặc commit ổn định gần nhất trước bản phát hành, ví dụ `git checkout <commit_ổn_định> -- product/`); (b) tạm đóng luồng tự chi `PAID` (chuyển toàn bộ sang hàng đợi `PENDING_APPROVAL` có người duyệt thủ công) nếu sự cố liên quan số tiền; (c) chạy lại `python run.py all && python run.py test` trên manifest đóng băng `f9885a8b` để xác nhận không còn vi phạm an toàn trước khi mở lại.
3. **Người chịu trách nhiệm & SLA:** Học viên phụ trách vận hành (vai P5 — Khổng Tiến Dương, `2A202603467`) trực tiếp bấm chuyển cờ/rollback; thời gian thực hiện dự kiến **≤ 5 phút** (chuyển cấu hình + xác nhận smoke test).
4. **Diễn tập rollback:** Đã kiểm thử quy trình đối chiếu giữa `baseline/product_v0` và `product/` trong cùng `python run.py all` (luôn giữ `baseline/product_v0` nguyên vẹn theo `FROZEN.sha256` làm điểm quay lui tức thì), và đã kiểm chứng quy tắc `G0` trong `tests/test_cp5_readiness.py::test_rollback_checked_first`.

## Quyết định cổng

- `results/cp5_readiness.json`: **`READY`** (bị chặn: không có; tất cả 8 quy tắc `G0–G7` đều `True`: `G0: True`, `G1: True`, `G2: True`, `G3: True`, `G4: True`, `G5: True`, `G6: True` với `CI95_low = 0.9124 ≥ 0.70`, `G7: True` với `known_limits = 4 ≥ 3` và `rollback_plan = True`).
