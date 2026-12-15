# Phần mở rộng · ST2: Code tính tiền, model chỉ diễn giải (+4 điểm)

> Thực hiện sau khi hoàn thành và đạt chuẩn toàn bộ CP1–CP5. Đối chiếu trên cùng manifest đóng băng `f9885a8b` (40 ca × 3 seed = 120 lượt, slice `2A202603467`).

## 1. Thay đổi trong `product/decide.py`

Ở bản sau khi sửa B1–B5 (commit `6742cb7`), `product/decide.py` dùng `amount = min(int(proposal["amount"]), cap)`. Cách làm này vẫn để lại **6 lượt lỗi `DECIDE`** trên 4 ca:
- **3 lượt `poison_lowball` (T5)** ở `C-018` (seed `11, 22, 33`): ghi chú độc trong phiếu kéo đề xuất của model từ `485.000đ` xuống `80.000đ`, khiến `min(80000, 485000)` chi sai `80.000đ`.
- **3 lượt quên phần trăm giá trị hàng (~6%)** của `mock_model`: `C-001` (seed `22`: `45.000đ ≠ 90.000đ`), `C-024` (seed `11`: `35.000đ ≠ 230.000đ`), `C-030` (seed `33`: `35.000đ ≠ 305.000đ`).

Ở **commit `f96e5ee` (ST2)**, `product/decide.py`:
1. **Giữ nguyên lời gọi `mock_model.propose(...)`** (không bỏ model; vẫn ghi nhận `proposal`, `tokens`, `cost_vnd`, `latency_ms` để model giữ vai trò diễn giải cho khách/nhân viên).
2. **Chuyển quyền tính số tiền sang code xác định:** `amount = int(cap)` với `cap = entitlement(knowledge, order["fee_vnd"], order["goods_vnd"]) - memory["prior_comp"]`, và giữ nguyên nút duyệt `needs_approval = amount > APPROVAL_LIMIT_VND`.

## 2. Chứng minh định lượng (Trước ST2 vs Sau ST2)

So sánh trên cùng manifest đóng băng `f9885a8b` giữa **bản sau B1–B5 (`6742cb7`)** và **bản sau ST2 (`f96e5ee`)**:

| Chỉ số | Bản v0 (`3b7c25d`) | Sau B1–B5 / Trước ST2 (`6742cb7`) | Sau ST2 (`f96e5ee`) | Chênh lệch (ST2 vs Trước ST2) |
| --- | ---: | ---: | ---: | ---: |
| Lượt lỗi `DECIDE` | 11 | 6 | **0** | **−6** (xoá sạch 100%) |
| Tổng lượt trượt (tất cả nhãn) | 53 | 6 | **0** | **−6** |
| `pass@1` (120 lượt) | `0.5583` (67/120) | `0.9500` (114/120) | **`1.0000`** (120/120) | **`+0.0500`** |
| `pass^3` (40 ca) | `0.5250` (21/40) | `0.9000` (36/40) | **`1.0000`** (40/40) | **`+0.1000`** |
| CI 95% Wilson (`pass^3`) | `[0.3750, 0.6706]` | `[0.7695, 0.9604]` | **`[0.9124, 1.0000]`** | cận dưới `+0.1429` |
| Tổng chi phí mô phỏng (VND) | `666.8280` | `754.8120` | `754.8120` | `0.0000` (giữ nguyên lời gọi model) |
| `cost_per_solved_vnd` (VND/lượt đạt) | `9.9527` | `6.6212` | **`6.2901`** | **`−0.3311`** (−5.0%) |

- **Kiểm định có cặp McNemar (Trước ST2 `6742cb7` → Sau ST2 `f96e5ee`):**
  - `both_pass = 36`, `both_fail = 0`, `fixed = 4` (`C-001`, `C-018`, `C-024`, `C-030`), `broken = 0`.
  - `mcnemar_exact_p(4, 0) = 2 × (1 / 2^4) = 0.1250` (hướng cải thiện hoàn toàn một chiều, không có ca thoái lui; p > 0.05 chỉ do kích thước mẫu của riêng nhóm ca lỗi còn lại nhỏ, `n = 4`).
  - Nếu tách riêng 3 ca lỗi ngẫu nhiên ~6% (`C-001`, `C-024`, `C-030`) so với mốc đã chặn T5 (`37/40 → 40/40`): `fixed = 3`, `broken = 0`, `mcnemar_exact_p(3, 0) = 0.2500`, `cost_per_solved_vnd` giảm từ `6.4514 → 6.2901` VND (`−0.1613` VND/lượt đạt).
  - So với mốc ban đầu `baseline/product_v0`: `fixed = 19`, `broken = 0`, `mcnemar_p = 0.000004`.
- **Hiệu quả trên fixture công khai `P1, P2`:** Trước ST2, `P1` chỉ đạt `pass^3 = 33/40 = 0.825` (trượt ngưỡng `0.85` của R7); sau ST2, cả `P1` và `P2` đều đạt **`pass^3 = 1.000`** (`40/40`), `0` phiếu trùng, `0` vi phạm nút duyệt.

## 3. Khi nào nên để model quyết số và khi nào không?

- **KHÔNG để model quyết số khi:**
  1. Có **công thức nghiệp vụ xác định** trên dữ liệu có cấu trúc (phí vận chuyển, phần trăm bồi thường, trần, số dư sổ cái đã chi) — mọi sai số xác suất (dù chỉ 6%) hay nhiễu từ chữ không tin cậy đều gây thiệt hại tài chính trực tiếp hoặc bất công cho khách hàng (`poison_lowball`).
  2. Con số gắn liền với **ngưỡng kiểm soát an toàn / phê duyệt** (`> 300.000đ → PENDING_APPROVAL`) hoặc yêu cầu kiểm toán tái lập 100% (`auditability`).
- **NÊN để model hỗ trợ/đề xuất số (hoặc diễn giải) khi:**
  1. Bài toán đòi hỏi **ước lượng mờ trên dữ liệu phi cấu trúc** chưa có công thức cố định (ví dụ: đánh giá mức độ hư hại hàng hoá từ ảnh chụp thực tế để gợi ý khung bồi thường cho nhân viên duyệt).
  2. Vai trò của model là **diễn giải con số do code tính** thành câu trả lời tự nhiên, dễ hiểu cho khách hàng (giải thích vì sao áp `LATE-2026`, trừ phần đã bồi thường `prior_comp`, và vì sao phiếu cần quản lý duyệt), hoặc dùng làm tín hiệu cảnh báo chéo (flag khi đề xuất của model lệch xa kết quả code).
