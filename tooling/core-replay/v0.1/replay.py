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
        for parent in r["predecessor_receipt_hashes"]:
            if seen.get(parent) != subject:
                raise ValueError("predecessor")
        seen[digest] = subject
    return list(seen)


if __name__ == "__main__":
    print(json.dumps(replay(json.loads(FIXTURE.read_bytes())["receipts"]), indent=2))
