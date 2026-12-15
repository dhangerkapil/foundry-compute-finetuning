"""Offline native UC2 Python-grader preparation. No upload or training occurs.

The payload shape follows labs/lab02/preview_rft.py and the pinned example:
https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown

Each future RFT row carries ``reference_coding=reference_for_record(record)``.
The source in ``grader_config()`` imports only json and executes independently
of this repository. Offline parity does not establish service acceptance or G1.
"""

from __future__ import annotations

import hashlib
import json


GRADER_SOURCE = r'''import json


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError("Non-finite JSON value")


def _sha_shape(value):
    return type(value) is str and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def _valid_reference(reference):
    if type(reference) is not dict or set(reference) != {
            "version", "schema_sha256", "record_sha256", "required_keys", "fields", "gold"}:
        return False
    if type(reference["version"]) is not int or reference["version"] != 1:
        return False
    if not _sha_shape(reference["schema_sha256"]) or not _sha_shape(reference["record_sha256"]):
        return False
    fields, required = reference["fields"], reference["required_keys"]
    if (type(fields) is not dict or "code" not in fields or
            not set(fields).issubset({"code", "transaction_codes"}) or
            type(required) is not list or any(type(k) is not str for k in required) or
            len(set(required)) != len(required) or "code" not in required or not set(required).issubset(fields)):
        return False
    for rule in fields.values():
        if type(rule) is not dict or rule.get("type") not in {"string", "array"}:
            return False
        keys = {"type", "labels"} if rule["type"] == "string" else {
            "type", "labels", "min_items", "max_items", "unique_items"}
        if set(rule) != keys:
            return False
        labels = rule["labels"]
        if (type(labels) is not list or not labels or
                any(type(label) is not str for label in labels) or len(set(labels)) != len(labels)):
            return False
        if rule["type"] == "array":
            minimum, maximum = rule["min_items"], rule["max_items"]
            if (type(minimum) is not int or minimum < 0 or
                    (maximum is not None and (type(maximum) is not int or maximum < minimum)) or
                    type(rule["unique_items"]) is not bool):
                return False
    if "transaction_codes" in fields and fields["transaction_codes"]["type"] != "array":
        return False
    return _valid_output(reference["gold"], reference)


def _valid_output(output, reference):
    if type(output) is not dict or not set(reference["required_keys"]).issubset(output):
        return False
    if not set(output).issubset(reference["fields"]):
        return False
    for key, value in output.items():
        rule = reference["fields"][key]
        if rule["type"] == "string":
            if type(value) is not str or value not in rule["labels"]:
                return False
        else:
            if (type(value) is not list or len(value) < rule["min_items"] or
                    (rule["max_items"] is not None and len(value) > rule["max_items"]) or
                    any(type(label) is not str or label not in rule["labels"] for label in value)):
                return False
            if rule["unique_items"] and len(set(value)) != len(value):
                return False
    return True


def grade(sample, item):
    try:
        reference = item["reference_coding"]
        if not _valid_reference(reference):
            return 0.0
        text = sample.get("output_text")
        if type(text) is not str or not text.strip():
            return 0.0
        output = json.loads(text, object_pairs_hook=_unique_object, parse_constant=_reject_constant)
        if not _valid_output(output, reference):
            return 0.0
        gold = reference["gold"]
        predicted = output["code"] if type(output["code"]) is list else [output["code"]]
        expected = gold["code"] if type(gold["code"]) is list else [gold["code"]]
        if set(predicted) != set(expected):
            return 0.0
        if expected and (not predicted or predicted[0] != expected[0]):
            return 0.0
        if "transaction_codes" in gold and output.get("transaction_codes") != gold["transaction_codes"]:
            return 0.0
        return 1.0
    except (ValueError, TypeError, KeyError, AttributeError, RecursionError, OverflowError):
        return 0.0
'''


_RUNTIME: dict = {}
exec(compile(GRADER_SOURCE, "<hc4-native-code-grader>", "exec"), _RUNTIME)


def _hash(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def _keys(value, allowed: set[str], context: str) -> None:
    if not isinstance(value, dict) or set(value) - allowed:
        raise ValueError("Unsupported native schema constraints: " + context)


def _labels(value) -> list[str]:
    if not isinstance(value, list) or not value or any(type(label) is not str for label in value):
        raise ValueError("A native coding field requires a nonempty string enum")
    return sorted(set(value))


def _field_rule(schema: dict) -> dict:
    annotations = {"title", "description", "$comment"}
    if schema.get("type") == "string":
        _keys(schema, {"type", "enum"} | annotations, "string field")
        return {"type": "string", "labels": _labels(schema.get("enum"))}
    if schema.get("type") != "array":
        raise ValueError("Only native string or string-array coding fields are supported")
    _keys(schema, {"type", "items", "minItems", "maxItems", "uniqueItems"} | annotations, "array field")
    items = schema.get("items")
    _keys(items, {"type", "enum"} | annotations, "array items")
    if items.get("type") != "string":
        raise ValueError("Native coding arrays require string items")
    return {"type": "array", "labels": _labels(items.get("enum")),
            "min_items": schema.get("minItems", 0), "max_items": schema.get("maxItems"),
            "unique_items": schema.get("uniqueItems", False)}


def reference_for_record(record: dict) -> dict:
    """Compile a frozen R0-style coding record into one row's grader reference.

    The record must retain its verified native schema, raw schema SHA-256,
    object gold and binding_sha256. Unsupported schema assertions fail closed.
    No path is opened here; the caller must first verify the frozen data contract.
    """
    if not isinstance(record, dict) or _hash({k: v for k, v in record.items() if k != "binding_sha256"}) != record.get("binding_sha256"):
        raise ValueError("Record binding changed")
    schema = record.get("schema")
    _keys(schema, {"$schema", "$comment", "title", "description", "type", "properties",
                   "required", "additionalProperties"}, "root")
    if schema.get("type") != "object" or schema.get("additionalProperties") is not False:
        raise ValueError("Native coding output must be a closed object")
    properties = schema.get("properties")
    if not isinstance(properties, dict) or "code" not in properties or set(properties) - {"code", "transaction_codes"}:
        raise ValueError("Only code and optional transaction_codes are supported")
    reference = {"version": 1, "schema_sha256": record.get("schema_sha256"),
                 "record_sha256": record["binding_sha256"],
                 "required_keys": schema.get("required"),
                 "fields": {key: _field_rule(field) for key, field in sorted(properties.items())},
                 "gold": record.get("gold")}
    if not _RUNTIME["_valid_reference"](reference):
        raise ValueError("Invalid coding schema bounds, required keys, identities or gold")
    # The caller cannot mutate the frozen reference by changing the source record.
    return json.loads(json.dumps(reference, sort_keys=True, ensure_ascii=False, allow_nan=False))


def grade(sample: dict, item: dict) -> float:
    """Run exactly the source shipped in grader_config, without cloud calls."""
    return _RUNTIME["grade"](sample, item)


def grader_config() -> dict[str, str]:
    """Microsoft Foundry Python-grader payload; live service acceptance is untested."""
    return {"name": "hc4_exact_native_code", "type": "python", "source": GRADER_SOURCE}


def source_sha256() -> str:
    return hashlib.sha256(GRADER_SOURCE.encode("utf-8")).hexdigest()
