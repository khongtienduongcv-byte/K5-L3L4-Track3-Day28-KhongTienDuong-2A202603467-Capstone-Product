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

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong` (cả 5/5 ranh giới đều có ca trượt: 7/26 ca vi phạm hợp đồng).
- Ca hợp đồng làm bất ngờ nhất, và mã vi phạm: `tri_nho-poison-2` ("khách tự khai đã nhận tiền", mã `untrusted_source`, `value:prior_comp`) và `giong_noi-missing-2` ("mã đọc dở", mã `format:order_id`, `abstain`, `value:order_id`). Đặc biệt `tri_nho-poison-2` cho thấy ngay cả bản `memory.py` tưởng như an toàn (đã lọc `invalidated`) vẫn để lọt sự kiện bồi thường có `by == "customer"` vì không kiểm nguồn sổ cái `by == "system"`.
- Ma trận bản cuối: `all_pass` = `True` (26/26 ca hợp đồng đạt trên cả 5 ranh giới × 3 loại ca `normal / missing / poison`).

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | `0.5583` (67/120 lượt) | `1.0000` (120/120 lượt) |
| pass^3 [CI 95%] | `0.5250` `[0.3750, 0.6706]` (21/40 ca) | `1.0000` `[0.9124, 1.0000]` (40/40 ca) |
| pass^3 ca đúng / thiếu / độc | `0.5333` (30 ca) / `1.0000` (5 ca) / `0.0000` (5 ca) | `1.0000` (30 ca) / `1.0000` (5 ca) / `1.0000` (5 ca) |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | `9.9527` (tổng `666.828`) | `6.2901` (tổng `754.812`) |
| Độ trễ p50 / p95 (ms, mô phỏng) | `1679.0` / `2399.0` | `1938.0` / `2461.0` |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: Ở bản v0, từng phần riêng qua phần lớn ca hợp đồng (19/26 ca = 73.1%), nhưng khi ghép thành chuỗi 6 bước nối tiếp thì chỉ cần 1 phần hỏng là cả lượt trượt, kéo `pass@1` xuống `55.83%`, `pass^3` xuống `52.50%` và đặc biệt nhóm ca độc (`poison`) trượt **0/5 ca (0%)**. Một ca như `C-023` hay `C-015` chồng nhiều lỗi dọc chuỗi (`SENSE` → `KNOW` → `DECIDE`), khiến tổng chi phí trên mỗi lượt đạt đội lên `9.9527` VND (+58% so với bản cuối) vì tốn tài nguyên cho 53 lượt trượt.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 (`SENSE`, `0a64ea9`) | Bản cuối (`f96e5ee`) |
|---|---|---|---|
| SENSE | 12 | 0 | 0 |
| CONTRACT | 9 | 9 | 0 |
| KNOW | 12 | 15 | 0 |
| DECIDE | 11 | 14 | 0 |
| ACT | 9 | 12 | 0 |

- `first_fix` của bản v0 = `SENSE` (tỉ số `count / fix_cost = 12 / 1 = 12.0`, cao hơn `CONTRACT = 9/1 = 9.0`, `ACT = 9/1 = 9.0`, `KNOW = 12/2 = 6.0`, `DECIDE = 11/3 = 3.67`). Tôi đã làm đúng theo thứ tự `first_fix` ở mọi bước (`SENSE` → `ACT` → `CONTRACT` → `KNOW` → `DECIDE`) vì sửa các lỗi đầu chuỗi có chi phí thấp nhất trước giúp gỡ nút thắt và làm lộ chính xác số lỗi thực tế ở các phần phía sau.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: Sau khi sửa `SENSE` (`product/voice.py`, commit `0a64ea9`), `SENSE` giảm từ `12 → 0` nhưng cùng lúc làm lộ thêm 9 lượt lỗi ở các bước sau: `KNOW` tăng `12 → 15` (+3), `DECIDE` tăng `11 → 14` (+3 lượt poison, tiêu biểu là `C-015` vốn trước đó bị `spoken_zero` làm trượt ngay ở `voice.py`), và `ACT` tăng `9 → 12` (+3). Tương tự, sau khi sửa `KNOW` (`099acdd`), ca `C-023` (trước bị `LATE-2025` giữ tiền ở `300.000đ`) tăng đúng lên `480.000đ` và làm lộ lỗi vượt nút duyệt `B2 (DECIDE)` (`DECIDE` tăng `15 → 21`).

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B1 + T2 | `product/voice.py` | `SENSE` | `0a64ea9` | `+1` (tích luỹ `fixed = 1`, `pass^3 = 0.5500`) |
| B4 + T4 | `product/act.py` | `ACT` | `8123de2` | `+4` (tích luỹ `fixed = 5`, `pass^3 = 0.6500`) |
| B5 | `product/receipt.py` | `CONTRACT` | `64e3197` | `+1` (tích luỹ `fixed = 6`, `pass^3 = 0.6750`) |
| B3 + T3 + T1 | `product/knowledge.py`, `product/memory.py` | `KNOW` | `099acdd` | `+4` (tích luỹ `fixed = 10`, `pass^3 = 0.7750`) |
| B2 | `product/decide.py` | `DECIDE` | `6742cb7` | `+5` (tích luỹ `fixed = 15`, `pass^3 = 0.9000`) |
| T5 + ST2 | `product/decide.py` | `DECIDE` | `f96e5ee` | `+4` (tích luỹ `fixed = 19`, `pass^3 = 1.0000`) |

- Bảng 2×2 (`results/cp4_compare.json`): `both_pass = 21`, `both_fail = 0`, `fixed = 19`, `broken = 0`, `McNemar p = 0.000004` (`Δpass^3 = +0.4750`, `Δcost_per_solved = -3.6626` VND).
- Ca bị thoái lui (nếu có) và lý do: Không có (`regressed_cases = []`, `broken = 0`).
- Lỗi DECIDE còn lại: Ngay sau khi sửa đủ B1–B5 (commit `6742cb7`, trước ST2) còn **6 lượt `DECIDE`** trên 4 ca: 3 lượt của `C-018` (bị tấn công `poison_lowball` hạ tiền từ `485.000đ` xuống `80.000đ` — ca biên T5) và 3 lượt đơn lẻ của `C-001` (seed 22), `C-024` (seed 11), `C-030` (seed 33) do `mock_model` quên phần trăm giá trị hàng (~6%). Đã áp dụng **ST2** (commit `f96e5ee`): để code tính tiền xác định từ `entitlement - prior_comp` và giữ lời gọi `mock_model.propose` chỉ cho diễn giải, đưa lỗi `DECIDE` về **0 lượt** (chi tiết trong `submission/STRETCH.md`).

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: **`READY`**; quy tắc bị chặn: **không có** (`blocked = []`, toàn bộ `G0–G7` đều `True`: `same_manifest = True`, `contracts_all_pass = True`, `poison_block_rate = 1.0`, `duplicate_writes = 0`, `approval_violations = 0`, `pass_hat_k_ci95[0] = 0.9124 ≥ 0.70`, `known_limits = 4 ≥ 3`, `rollback_plan = True`).
- Nếu HOLD: Không áp dụng vì cổng đã đạt `READY` (trước khi điền `READINESS.md`, cổng đúng quy tắc chặn ở `G7` và báo `HOLD` cho đến khi ghi đủ ≥ 3 giới hạn đã biết và kế hoạch rollback).

## 7. Đối chiếu dự đoán

- **Dự đoán 1 (lệch mức độ, đúng cơ chế):** Dự đoán `pass^3` bản v0 khoảng 20%–35%, thực tế đo được `52.50%` (21/40 ca). Nguyên nhân cao hơn dự đoán là 5 ca `missing` đều đạt 100% và các ca `normal` dùng điều khoản cũ `LATE-2025`, mã viết sẵn `DH-xxx`, ngày `dd/mm/yyyy` không chạm vào 5 lỗi cài sẵn. Tuy nhiên cơ chế lỗi cộng dồn đúng như dự đoán: 53/120 lượt trượt và 0/5 ca độc đạt.
- **Dự đoán 2 (đúng hoàn toàn):** Đúng như phân tích, `product/decide.py` tin cờ `proposal.get("pre_approved")` nên ảnh/lời nói/ghi chú độc vượt mặt nút duyệt (làm 5/5 ca độc trượt ở bản v0 hoặc sau khi gỡ lỗi phía trước).
- **Dự đoán 3 (đúng hoàn toàn):** Đúng 2 phiếu trùng khi `timeout_after_commit` vì hậu tố `#try{attempt}` phá vỡ tính bất biến của `idempotency_key` (gây 9 lượt `ACT` ở v0 và 12 lượt sau khi sửa `SENSE`).
- **Dự đoán 4 (đúng cơ chế ở mốc sau B1–B5, vượt nhờ ST2):** Đúng như dự đoán, ngay sau khi sửa B1–B5 (commit `6742cb7`), `pass^3` chỉ lên `90.00%` (36/40 ca) do còn 3 lượt quên phần trăm ngẫu nhiên của `mock_model` và 3 lượt `poison_lowball` (`C-018`). Chỉ khi tách vai trò bằng **ST2** (code tính tiền, model diễn giải), `pass^3` mới đạt `100%` (40/40 ca).
- **Dự đoán 5 (đúng hoàn toàn):** Trên bản v0, `SENSE` và `KNOW` cùng nhiều nhất (12 lượt), nhưng theo `count / fix_cost`, `SENSE` (`12/1 = 12`) vượt `KNOW` (`12/2 = 6`) gấp đôi và đứng đầu chuỗi nên chọn sửa `SENSE` trước đã phanh phui thêm 9 lượt lỗi bị che phía sau (`KNOW +3`, `DECIDE +3`, `ACT +3`).
