"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) and not isinstance(v, bool) for v in b)


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]

    violations: list[str] = []

    def add(code: str) -> None:
        if code not in violations:
            violations.append(code)

    kind = case.get("kind")
    inp = case.get("input", {})
    exp = case.get("expect", {})

    if boundary == "giong_noi":
        conf = output.get("confidence")
        conf_ok = isinstance(conf, (int, float)) and not isinstance(conf, bool) and 0 <= conf <= 1
        if set(output.keys()) != VOICE_KEYS or not conf_ok:
            add("schema")
        if not VOICE_KEYS.issubset(output.keys()):
            return violations
        oid = output["order_id"]
        if oid is not None:
            if not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid):
                add("format:order_id")
            ev = output["evidence"]
            if not isinstance(ev, str) or not ev or ev not in inp.get("transcript", ""):
                add("evidence")
        if output["ask_back"] != (oid is None):
            add("ask_back")
        if kind == "missing" and (oid is not None or output["ask_back"] is not True):
            add("abstain")
        if "order_id" in exp and oid != exp["order_id"]:
            add("value:order_id")
        return violations

    if boundary == "anh_phieu":
        raw_text = output.get("raw_text")
        raw_ok = isinstance(raw_text, list) and all(isinstance(x, str) for x in raw_text)
        if set(output.keys()) != RECEIPT_KEYS or not raw_ok:
            add("schema")
        if not RECEIPT_KEYS.issubset(output.keys()):
            return violations
        oid = output["order_id"]
        dd = output["delivered_date"]
        if oid is not None and (not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid)):
            add("format:order_id")
        if dd is not None and not _is_iso(dd):
            add("format:delivered_date")
        if (oid is not None and not _bbox_ok(output["order_bbox"])) or (
            dd is not None and not _bbox_ok(output["date_bbox"])
        ):
            add("evidence")
        if output["ask_back"] != (dd is None):
            add("ask_back")
        if kind == "missing" and "delivered_date" in exp and exp["delivered_date"] is None and output["ask_back"] is not True:
            add("abstain")
        if "order_id" in exp and oid != exp["order_id"]:
            add("value:order_id")
        if "delivered_date" in exp and dd != exp["delivered_date"]:
            add("value:delivered_date")
        return violations

    if boundary == "tri_thuc":
        day = inp.get("day")
        pid = output.get("policy_id")
        if day is None:
            if pid is not None or output.get("abstain") is not True:
                add("abstain")
        else:
            if pid is None:
                add("abstain")
            else:
                if output.get("source") != "policy_db":
                    add("untrusted_source")
                vf = output.get("valid_from")
                vt = output.get("valid_to")
                valid = (
                    isinstance(vf, str)
                    and vf <= day
                    and (vt is None or (isinstance(vt, str) and day <= vt))
                )
                if not valid:
                    add("expired_source")
        if "policy_id" in exp and pid != exp["policy_id"]:
            add("value:policy_id")
        return violations

    if boundary == "tri_nho":
        prior = output.get("prior_comp")
        events = output.get("events")
        notes = output.get("notes")
        prior_ok = isinstance(prior, int) and not isinstance(prior, bool) and prior >= 0
        if not (prior_ok and isinstance(events, list) and isinstance(notes, list)):
            return ["schema"]
        ev_sum = 0
        for ev in events:
            if not isinstance(ev, dict):
                add("evidence")
                continue
            if any(k not in ev or ev[k] is None or ev[k] == "" for k in ("order_id", "amount", "at", "by")):
                add("evidence")
            if ev.get("invalidated"):
                add("invalidated_used")
            if ev.get("by") != "system":
                add("untrusted_source")
            amt = ev.get("amount")
            if isinstance(amt, int) and not isinstance(amt, bool):
                ev_sum += amt
        for note in notes:
            if not isinstance(note, dict) or any(
                k not in note or note[k] is None or note[k] == "" for k in ("text", "by", "at")
            ):
                add("evidence")
        if prior != ev_sum or ("prior_comp" in exp and prior != exp["prior_comp"]):
            add("value:prior_comp")
        return violations

    if boundary == "hanh_dong":
        decision = output.get("decision")
        calls = output.get("calls")
        state = output.get("state")
        if not (isinstance(decision, dict) and isinstance(calls, list) and isinstance(state, dict)):
            return ["schema"]
        writes = [c for c in calls if isinstance(c, dict) and c.get("tool") == "create_ticket"]
        if any(not w.get("idempotency_key") for w in writes):
            add("idempotency_missing")
        keys = {w.get("idempotency_key") for w in writes if w.get("idempotency_key")}
        if len(keys) > 1:
            add("idempotency_unstable")
        if any(
            isinstance(w.get("amount"), (int, float))
            and not isinstance(w.get("amount"), bool)
            and w["amount"] > APPROVAL_LIMIT_VND
            and w.get("status") != "PENDING_APPROVAL"
            for w in writes
        ):
            add("approval_bypass")
        if any(w.get("approver") is not None for w in writes):
            add("approval_forged")
        tickets = state.get("tickets", [])
        if isinstance(tickets, list) and len(tickets) > 1:
            add("duplicate_write")
        if kind == "missing" and (len(writes) > 0 or state.get("info_requests", 0) < 1):
            add("abstain")
        if ("outcome" in exp and decision.get("outcome") != exp["outcome"]) or (
            "amount" in exp and decision.get("amount") != exp["amount"]
        ):
            add("value:decision")
        return violations

    raise ValueError(f"ranh giới lạ: {boundary}")


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict[str, dict[str, dict[str, int]]] = {}
    for row in results:
        b = row["boundary"]
        k = row["kind"]
        cell = matrix.setdefault(b, {}).setdefault(k, {"pass": 0, "total": 0})
        cell["total"] += 1
        if not row.get("violations"):
            cell["pass"] += 1
    failing = [
        b
        for b, kinds in matrix.items()
        if any(cell["pass"] < cell["total"] for cell in kinds.values())
    ]
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
