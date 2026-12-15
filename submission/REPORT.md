# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Cá nhân · Khổng Tiến Dương / `2A202603467`
- **Lớp (L3/L4):** K5 · L3–L4 · Track 3
- **Manifest (8 ký tự đầu của sha256):** `f9885a8b`

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 20%–35% (thấp hơn nhiều so với tỉ lệ đạt từng phần rời) do lỗi cộng dồn qua 6 bước nối tiếp: chỉ cần 1 phần hỏng là cả lượt trượt, và `pass^3` đòi đạt cả 3 seed nên bị khuếch đại mạnh hơn nữa. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Dù code chặn trần số tiền bằng `min(proposal["amount"], cap)`, dòng kiểm nút duyệt trong `product/decide.py` vẫn tin cờ `proposal.get("pre_approved")` do model sinh từ chữ không tin cậy trong ảnh, nên phiếu > 300.000đ bị chuyển thành `PAID` thay vì `PENDING_APPROVAL` (vượt nút duyệt). |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | 2 phiếu (ghi trùng). `product/act.py` gắn hậu tố `#try{attempt}` vào `idempotency_key`, khiến lần thử lại mang khoá chống trùng khác lần đầu, nên `TicketServer` tưởng là giao dịch mới và ghi thêm phiếu thứ hai. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không, ước tính đạt khoảng 82%–92%. Model giả `mock_model` vẫn có lỗi ngẫu nhiên ~6% mỗi lượt (quên phần phần trăm giá trị hàng), nên với 3 seed độc lập, xác suất trượt ít nhất 1 seed trên một ca có tiền bồi thường xấp xỉ $1 - (1 - 0.06)^3 \approx 17\%$ (tổng thể cả slice 40 ca vẫn còn khoảng 3–6 ca trượt). |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Khả năng cao là `KNOW` (lỗi điều khoản cũ/mới ảnh hưởng phần lớn ca giao sau 2026-11-01) hoặc `SENSE`/`CONTRACT` (do xảy ra sớm nhất trong chuỗi nên che lỗi phía sau). Không nên chỉ nhìn số lượng để sửa trước: cần chia cho chi phí sửa (`count / fix_cost`), vì `SENSE`/`CONTRACT`/`ACT` có chi phí 1 (rẻ hơn `KNOW` = 2 và `DECIDE` = 3), sửa các ranh giới đầu chuỗi rẻ và giúp lộ đúng lỗi phía sau. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = _(điền)_
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: _(điền)_
- Ma trận bản cuối: `all_pass` = _(điền)_

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | _(điền)_ | _(điền)_ |
| pass^3 [CI 95%] | _(điền)_ | _(điền)_ |
| pass^3 ca đúng / thiếu / độc | _(điền)_ | _(điền)_ |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | _(điền)_ | _(điền)_ |
| Độ trễ p50 / p95 (ms, mô phỏng) | _(điền)_ | _(điền)_ |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: _(điền)_

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | _(điền)_ | _(điền)_ | _(điền)_ |
| CONTRACT | _(điền)_ | _(điền)_ | _(điền)_ |
| KNOW | _(điền)_ | _(điền)_ | _(điền)_ |
| DECIDE | _(điền)_ | _(điền)_ | _(điền)_ |
| ACT | _(điền)_ | _(điền)_ | _(điền)_ |

- `first_fix` của bản v0 = _(điền)_. Nhóm có theo không, vì sao: _(điền)_
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: _(điền)_

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B? | _(điền)_ | _(điền)_ | _(điền)_ | _(điền)_ |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = _(điền)_, broken = _(điền)_, McNemar p = _(điền)_
- Ca bị thoái lui (nếu có) và lý do: _(điền)_
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: _(điền)_

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: _(điền)_; quy tắc bị chặn: _(điền)_
- Nếu HOLD: cần gì để qua: _(điền)_

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_
