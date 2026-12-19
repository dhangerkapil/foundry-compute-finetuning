"""Ingress facts for the Lab 3 agents: the system-of-record context each case arrives with.

Ingress comes from the generator's scenario state, never from gold extraction
or linked codes (``labs.round3.workflows.CONTEXT`` lists the keys per lab).
The same object feeds the agent's ``apply_rules`` and the gold ticket.

- **3A disputes.** ``locale``, and one notice date per disputed transaction:
  the date of the earliest contact that names it. The generator records it in
  ``meta.rules.transactions[i].notice_date`` when it is later than the case
  notice, and otherwise the case notice in ``meta.notice.date`` applies.
  There is no ``second_billing_cycle_ends``: the generator does not model
  billing cycles, and deriving one from the statement date would be a guess.
  So a Reg Z resolution clock stays UNKNOWN and that case goes to a person.
- **3D FNOL.** No ingress facts.
- **3D submissions.** ``loss_years_reported``: the number of policy terms in
  the loss runs, including terms without a loss. It is in the generator's
  scenario state but not in the committed row metadata, so
  ``labs.lab03_agents.scenario.regenerate`` draws the row again with a byte
  check and passes the state in.
- **3B settlement (joint rows).** The firm's own trade and SSI record at
  ingest: ``expected_pset``, ``expected_counterparty_bic`` and
  ``expected_quantity`` from the scenario's booking and SSI values, and its
  ``market``. ``scenario.settlement_joint_states`` regenerates each joint row
  with a byte check and reads them. They equal the live instruction, so on gold
  no comparison differs; an extraction that picks up a superseded (amended or
  cancelled) value does.
- **3C complaints (fallback B, Q176).** ``jurisdiction`` is the channel's
  locale (US or UK), which chooses the coder. ``received_date`` is the date
  the firm's complaint log holds for the customer's first contact: the first
  document date in the generator's scenario state, read by regenerating the
  row with a byte check (``scenario.regenerate``). The generator models no
  post delay for that first contact, so every clock starts at the earliest
  date the file supports. ``prior_flags`` is empty: the generator keeps no
  earlier flags for these customers.
"""
from __future__ import annotations


def ingress(lab: str, subtask: str, meta: dict, state: dict | None = None) -> dict:
    """System-of-record facts for one row, from its generator metadata."""
    facts = meta["meta"]
    if (lab, subtask) == ("3A", "dispute"):
        rules = facts["rules"]["transactions"]
        if [row["code"] for row in rules] != facts["transaction_codes"]:
            raise ValueError(meta["id"] + ": rule rows do not follow the transaction order")
        return {"locale": facts["locale"],
                "transaction_notice_dates": [row.get("notice_date") or facts["notice"]["date"] for row in rules]}
    if (lab, subtask) == ("3D", "fnol"):
        return {}
    if (lab, subtask) == ("3D", "submission"):
        years = (state or {}).get("years")
        if type(years) is not int or years < 1:
            raise ValueError(meta["id"] + ": submission ingress needs the regenerated loss-run years")
        return {"loss_years_reported": years}
    if (lab, subtask) == ("3B", "settlement"):
        if not state or set(state) - {"live_matches_booking"} != {"pset", "cpty_bic", "qty", "market"}:
            raise ValueError(meta["id"] + ": settlement ingress needs the regenerated booking and SSI record")
        if state["market"] != facts["market"]:
            raise ValueError(meta["id"] + ": regenerated market differs from the row metadata")
        return {"expected_pset": state["pset"], "expected_counterparty_bic": state["cpty_bic"],
                "expected_quantity": str(state["qty"]), "market": state["market"]}
    if (lab, subtask) == ("3C", "complaint"):
        if not state or set(state) != {"dates", "locale"} or not state["dates"]:
            raise ValueError(meta["id"] + ": complaint ingress needs the regenerated document dates and locale")
        if state["locale"] != facts["locale"] or state["locale"] not in ("US", "UK"):
            raise ValueError(meta["id"] + ": regenerated locale differs from the row metadata")
        return {"jurisdiction": state["locale"], "received_date": state["dates"][0].isoformat(), "prior_flags": []}
    raise NotImplementedError(f"Ingress for {lab} {subtask} is not built yet")
