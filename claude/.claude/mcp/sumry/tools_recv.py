"""Receivables ("Rückzahlung erwartet"): money other people owe Elyes for things he paid."""
from __future__ import annotations

from urllib.parse import quote

from client import SumryClient, SumryError
from tools import _day, money, resolve_account, resolve_transaction_id, table


def _cut(text, n=45):
    text = (text or "").strip()
    return text if len(text) <= n else text[: n - 1] + "…"


def repay_body(repay) -> dict | None:
    """`repay` from a tool call: a person's name, or {person, amount | share}."""
    if not repay:
        return None
    if isinstance(repay, str):
        return {"person": repay.strip()}
    if not isinstance(repay, dict) or not str(repay.get("person") or "").strip():
        raise SumryError("repay needs a person, e.g. {\"person\": \"Mama\", \"share\": 0.5}.")
    body = {"person": str(repay["person"]).strip()}
    if repay.get("amount") is not None:
        body["amount"] = abs(float(repay["amount"]))
    elif repay.get("share") is not None:
        body["share"] = float(repay["share"])
    return body


def _list(client: SumryClient, status: str) -> str:
    data = client.get(f"/api/receivables?status={status}") or {}
    people = data.get("people") or []
    items = data.get("items") or []
    out = [f"## Expected back: **{money(data.get('totalOpen'))} CHF**", ""]
    if people:
        out.append(table(["Person", "Open", "Items"], [[p["person"], money(p["open"]), p.get("count", "")] for p in people], {1, 2}))
    if items:
        out += ["", f"### {status.capitalize()} items"]
        out.append(table(
            ["Id", "Person", "Date", "Expense", "Owed", "Open", "Status"],
            [[i["id"][:8], i["person"], _day((i.get("transaction") or {}).get("date")),
              _cut((i.get("transaction") or {}).get("description") or (i.get("transaction") or {}).get("categoryLabel")),
              money(i["amount"]), money(i["open"]), i.get("status", "")] for i in items],
            {4, 5},
        ))
    elif not people:
        out.append("Nothing open.")
    return "\n".join(out)


def _resolve_receivables(client: SumryClient, refs: list[str]) -> list[str]:
    items = (client.get("/api/receivables?status=all") or {}).get("items") or []
    ids = []
    for ref in refs:
        hit = [i["id"] for i in items if i["id"].startswith(ref.strip())]
        if len(hit) != 1:
            raise SumryError(f"Receivable `{ref}` matches {len(hit)} items; use more of the id.")
        ids.append(hit[0])
    return ids


def receivables(
    client: SumryClient, action="list", status="open", transaction_id=None, person=None, amount=None, share=None,
    receivable_ids=None, incoming_transaction_id=None, note=None, pattern=None, rule_id=None, days=45, aliases=None,
    into_account=None, category=None, date=None, **_
) -> str:
    action = (action or "list").lower()
    if action == "list":
        return _list(client, status or "open")

    if action == "create":
        if not transaction_id or not person:
            raise SumryError("create needs transaction_id (the expense) and person.")
        body = {"transactionId": resolve_transaction_id(client, transaction_id), "person": person}
        if amount is not None:
            body["amount"] = abs(float(amount))
        elif share is not None:
            body["share"] = float(share)
        r = client.post("/api/receivables", body)
        return f"{r['person']} owes **{money(r['amount'])} CHF** for {_cut((r.get('transaction') or {}).get('description'), 60)}. Spending stats now count only your share."

    if action == "suggestions":
        sug = client.get(f"/api/receivables/suggestions?days={int(days)}") or []
        if not sug:
            return "No incoming money that looks like a repayment."
        return table(
            ["Incoming", "Date", "CHF", "Suggestion", "Confidence", "Receivables"],
            [[s["transactionId"][:8] if s.get("transactionId") else "—", s["date"], money(s["amount"]), s["label"],
              s.get("confidence", ""), ",".join(i[:8] for i in s["receivableIds"])] for s in sug],
            {2},
        ) + "\n\nSettle one with action=settle, receivable_ids and incoming_transaction_id."

    if action == "settle":
        refs = receivable_ids or []
        if isinstance(refs, str):
            refs = [x for x in refs.replace(" ", ",").split(",") if x]
        if not refs and person:
            open_items = (client.get("/api/receivables?status=open") or {}).get("items") or []
            refs = [i["id"] for i in open_items if i["person"].lower() == person.lower()]
        if not refs:
            raise SumryError("settle needs receivable_ids, or a person to settle everything they owe.")
        ids = _resolve_receivables(client, refs)
        allocations = [{"receivableId": i} for i in ids]
        if amount is not None and len(ids) == 1:
            allocations[0]["amount"] = abs(float(amount))
        if incoming_transaction_id and into_account:
            raise SumryError("Give incoming_transaction_id (money already booked) or into_account (book it now), not both.")
        body = {"allocations": allocations, "note": note}
        if incoming_transaction_id:
            body["transactionId"] = resolve_transaction_id(client, incoming_transaction_id)
        elif into_account:
            target = resolve_account(client, into_account)
            deposit = {"accountId": target["id"]}
            if category:
                deposit["categoryLabel"] = category
            if date:
                deposit["date"] = str(date).strip()[:10]
            body["deposit"] = deposit
        elif date:
            body["date"] = str(date).strip()[:10]
        done = client.post("/api/receivables/settle", body) or []
        left = sum(float(r.get("open") or 0) for r in done)
        if into_account:
            booked = [s for r in done for s in (r.get("settlements") or []) if s.get("booked")]
            if not booked:
                return (f"WARNING: settled {len(done)} item(s) but the server booked no money (its backend predates into_account). "
                        "Undo the settlement and settle again with incoming_transaction_id after logging the income.")
            last = booked[-1]
            paid = sum(float(a.get("amount") or 0) for a in allocations) if all("amount" in a for a in allocations) else None
            where = " · ".join(x for x in [last.get("accountName"), last.get("categoryLabel")] if x)
            how = f"and booked the money{f' ({money(paid)} CHF)' if paid else ''} on {where or target['accountName']}; balance up, not counted as income"
        elif incoming_transaction_id:
            how = "with the incoming payment"
        else:
            how = "as forgiven / outside Sumry; nothing was booked, no balance changed"
        return f"Settled {len(done)} item(s) {how}." + (f" Still open on them: {money(left)} CHF." if left else "")

    if action == "delete":
        ids = _resolve_receivables(client, [str(x) for x in (receivable_ids or [])] if not isinstance(receivable_ids, str) else [receivable_ids])
        for i in ids:
            client.delete(f"/api/receivables/{i}")
        return f"Removed {len(ids)} receivable(s); those expenses count fully again."

    if action == "rules":
        rules = client.get("/api/receivables/rules") or []
        if not rules:
            return "No repayment rules."
        return table(["Id", "Pattern", "Match", "Person", "Share", "Active"],
                     [[r["id"][:8], r["pattern"], r["matchType"], r["person"], f"{float(r['share']) * 100:.0f}%", "yes" if r.get("active") else "no"] for r in rules])

    if action == "add_rule":
        if not pattern or not person:
            raise SumryError("add_rule needs pattern (text in the booking) and person.")
        r = client.post("/api/receivables/rules", {"pattern": pattern, "matchType": "CONTAINS", "person": person, "share": float(share or 1)})
        return f"Rule added: bookings containing '{r['pattern']}' are {float(r['share']) * 100:.0f}% owed by {r['person']} (log and import)."

    if action == "delete_rule":
        rules = client.get("/api/receivables/rules") or []
        hit = [r["id"] for r in rules if r["id"].startswith(str(rule_id or "x"))]
        if len(hit) != 1:
            raise SumryError(f"rule_id matches {len(hit)} rules.")
        client.delete(f"/api/receivables/rules/{hit[0]}")
        return "Rule removed."

    if action == "aliases":
        if not person:
            return table(["Person", "Aliases"], [[p["person"], ", ".join(p.get("aliases") or [])] for p in client.get("/api/receivables/people") or []])
        r = client.put(f"/api/receivables/people/{quote(person, safe='')}", {"aliases": aliases or []})
        return f"{r['person']}: {', '.join(r.get('aliases') or []) or 'no aliases'}."

    raise SumryError(f"Unknown action '{action}'.")
