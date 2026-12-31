"""Partial Core replay for the published ASCII fixture only."""
import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator

CORE = Path(__file__).resolve().parents[3] / "protocols/core/v0.1"
FIXTURE = CORE / "end-to-end.fixture.json"
SCHEMA = Draft202012Validator(json.loads((CORE / "receipt-envelope.schema.json").read_bytes()))
REQUIRED = {"IntentReceipt": "action_performed", "AuthorityReceipt": "permissions_expanded"}


def identity(receipt):
    body = {k: v for k, v in receipt.items() if k not in ("content_hash", "signature_profile")}
    data = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return "sha256:" + hashlib.sha256(data.encode("ascii")).hexdigest()


def check_permit(permit, parents):
    """Core v0.1 direct prerequisites and pre-action revision only."""
    types = {parent["receipt_type"] for parent in parents}
    if "CoordinationReceipt" not in types:
        raise ValueError("missing_coordination")
    if not {"StateReceipt", "IntentReceipt"} <= types or not types.intersection(
        {"AuthorityReceipt", "ResponsibilityReceipt"}
    ):
        raise ValueError("missing_prerequisite")
    revision = permit["frontier"]["revision"]
    if any(parent["frontier"]["revision"] != revision for parent in parents):
        raise ValueError("frontier_mismatch")


def replay(receipts):
    seen = {}
    for r in receipts:
        digest = identity(r)
        if digest != r["content_hash"]:
            raise ValueError("identity")
        flags = r["non_effects"]
        key = REQUIRED.get(r["receipt_type"])
        if (key and flags.get(key) is not False) or any(v is not False for v in flags.values()):
            raise ValueError("non_effects")
        SCHEMA.validate(r)
        subject = (r["subject"]["id"], r["subject"]["scope"])
        parents = []
        for ref in r["predecessor_receipt_hashes"]:
            if ref not in seen or seen[ref][0] != subject:
                raise ValueError("predecessor")
            parents.append(seen[ref][1])
        if r["receipt_type"] == "CoordinationReceipt":
            types = {parent["receipt_type"] for parent in parents}
            if not {"AvailabilityClaim", "IntentReceipt"} <= types or not types.intersection(
                {"AuthorityReceipt", "ResponsibilityReceipt"}
            ):
                raise ValueError("missing_coordination_prerequisite")
        elif r["receipt_type"] == "ActionPermit":
            check_permit(r, parents)
        seen[digest] = (subject, r)
    return list(seen)


if __name__ == "__main__":
    print(json.dumps(replay(json.loads(FIXTURE.read_bytes())["receipts"]), indent=2))
