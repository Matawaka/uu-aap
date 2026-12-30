"""Verify the two v0.1 schemas against their original fixtures and negative controls."""
import hashlib
import json
from pathlib import Path
from jsonschema.validators import validator_for

CASES = (
    ("protocols/interface-registry/v0.1/interface-registry.schema.json", "interface-registry.json", ("non_claims",)),
    ("protocols/integration/capability-selection/errata/v0.1/capability-selection.schema.json",
     "../../v0.1/conformance.fixture.json", ("result", "non_effects", "content_hash")),
)


def check(path, fixture, fields):
    source = Path(path)
    schema = json.loads(source.read_text(encoding="utf-8"))
    cls = validator_for(schema)
    cls.check_schema(schema)
    validator = cls(schema)
    record = json.loads((source.parent / fixture).read_text(encoding="utf-8"))
    validator.validate(record)
    for field in fields:
        if field not in schema["properties"] or field not in schema["required"]:
            raise ValueError(f"{field} must be a required property of {source}")
        missing = dict(record)
        del missing[field]
        if validator.is_valid(missing) or validator.is_valid({**record, field: None}):
            raise ValueError(f"{source} accepted a missing or null {field}")
    print(f"{fixture}: valid, {2 * len(fields)} negative controls rejected")


if __name__ == "__main__":
    original = Path("protocols/integration/capability-selection/v0.1/capability-selection.schema.json")
    raw = original.read_bytes()
    if hashlib.sha256(raw).hexdigest() != "7a6f8eaa8decd5611dca0c0fb4c92f186926ce72cad636ae4672bee25594302f":
        raise ValueError("Protected input changed. Reassess the erratum.")
    index = raw.index(b'},"result":')
    if Path(CASES[1][0]).read_bytes() != raw[:index] + raw[index + 1:]:
        raise ValueError("Unexpected change beyond the single-byte repair")
    for path in Path("protocols").rglob("*.schema.json"):
        try:
            json.loads(path.read_bytes())
        except json.JSONDecodeError as error:
            if path != original or error.pos != 7823 or error.msg != "Extra data":
                raise
            print(f"Known invalid historical schema: {path} (see errata/v0.1)")
    for case in CASES:
        check(*case)
