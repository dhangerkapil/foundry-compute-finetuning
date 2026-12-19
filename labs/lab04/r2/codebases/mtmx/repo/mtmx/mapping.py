"""MT103 to pacs.008 mapping (workshop subset of the cross-border rules)."""
from mtmx.fields import parse_block4, value_date, party
from mtmx.amounts import mt_amount, mt_rate
from mtmx.truncation import join_lines, truncate

CHARGE_BEARER = {"OUR": "DEBT", "BEN": "CRED", "SHA": "SHAR"}
NAME_MAX = 140
USTRD_MAX = 140
E2E_MAX = 35


def is_iban(account):
    if len(account) < 15 or len(account) > 34:
        return False
    head = account[:2]
    return head.isalpha() and head.isupper() and account[2:4].isdigit() and account[4:].isalnum()


def account_element(account):
    if is_iban(account):
        return {"Id": {"IBAN": account}}
    return {"Id": {"Othr": {"Id": account}}}


def party_element(info):
    element = {"Nm": truncate(info["name"], NAME_MAX)}
    if info["address"]:
        element["PstlAdr"] = {"AdrLine": info["address"]}
    return element


def amount_element(text):
    value = mt_amount(text[3:], text[:3])
    return None if value is None else {"Ccy": text[:3], "value": value}


def end_to_end(lines):
    for line in lines:
        if line.startswith("/ROC/") and line[5:].strip():
            return line[5:].strip()[:E2E_MAX]
    return "NOTPROVIDED"


def charges(fields, errors):
    out = []
    bearer = fields.get("71A")
    for value in fields.get("71F", []):
        if bearer == "OUR":
            errors.append("71F NOT ALLOWED")
        amount = amount_element(value)
        if amount is None:
            errors.append("INVALID 71F")
        out.append({"Amt": amount, "Tp": "CRED"})
    if "71G" in fields:
        if bearer != "OUR":
            errors.append("71G NOT ALLOWED")
        amount = amount_element(fields["71G"])
        if amount is None:
            errors.append("INVALID 71G")
        out.append({"Amt": amount, "Tp": "DEBT"})
    return out


def translate(text, msg_id, created):
    parsed = parse_block4(text)
    if not parsed["ok"]:
        return {"ok": False, "errors": parsed["errors"]}
    f = parsed["fields"]
    errors = []
    if f["23B"] != "CRED":
        errors.append("UNSUPPORTED 23B")
    remittance = f.get("70", "").split("\n")
    tx = {"PmtId": {"InstrId": f["20"], "EndToEndId": end_to_end(remittance)}}
    settlement = f["32A"]
    tx["IntrBkSttlmAmt"] = amount_element(settlement[6:])
    tx["IntrBkSttlmDt"] = value_date(settlement[:6])
    if tx["IntrBkSttlmDt"] is None:
        errors.append("INVALID 32A DATE")
    if tx["IntrBkSttlmAmt"] is None:
        errors.append("INVALID 32A AMOUNT")
    instructed_text = f.get("33B")
    if instructed_text:
        tx["InstdAmt"] = amount_element(instructed_text)
        if tx["InstdAmt"] is None:
            errors.append("INVALID 33B")
    needs_rate = instructed_text is not None and instructed_text[:3] != settlement[6:9]
    if "36" in f and not needs_rate:
        errors.append("36 NOT ALLOWED")
    elif "36" in f:
        tx["XchgRate"] = mt_rate(f["36"])
    elif needs_rate:
        errors.append("MISSING 36")
    tx["ChrgBr"] = CHARGE_BEARER[f["71A"]]
    charge_list = charges(f, errors)
    if charge_list:
        tx["ChrgsInf"] = charge_list
    debtor = party(f.get("50K") or f.get("50F"), "50F" in f)
    tx["Dbtr"] = party_element(debtor)
    if debtor["account"]:
        tx["DbtrAcct"] = account_element(debtor["account"])
    for tag, key in (("52A", "DbtrAgt"), ("57A", "CdtrAgt")):
        if tag in f:
            tx[key] = {"FinInstnId": {"BICFI": f[tag].split("\n")[-1]}}
    creditor = party(f.get("59") or f.get("59F"), "59F" in f)
    tx["Cdtr"] = party_element(creditor)
    if creditor["account"]:
        tx["CdtrAcct"] = account_element(creditor["account"])
    ustrd = truncate(join_lines([line for line in remittance if line and not line.startswith("/ROC/")]), USTRD_MAX)
    if ustrd:
        tx["RmtInf"] = {"Ustrd": ustrd}
    if errors:
        return {"ok": False, "errors": sorted(errors)}
    header = {"MsgId": msg_id, "CreDtTm": created, "NbOfTxs": "1", "SttlmInf": {"SttlmMtd": "INDA"}}
    return {"ok": True, "document": {"GrpHdr": header, "CdtTrfTxInf": [tx]}}
