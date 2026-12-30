"""Verify the two v0.1 schemas against their original fixtures and negative controls."""
import json
from pathlib import Path
from jsonschema.validators import validator_for

CASES = (
    ("protocols/interface-registry/v0.1/interface-registry.schema.json", "interface-registry.json", ("non_claims",)),
    ("protocols/integration/capability-selection/v0.1/capability-selection.schema.json",
     "conformance.fixture.json", ("result", "non_effects", "content_hash")),
)


def check(path, fixture, fields):
    source = Path(path)
    schema = json.loads(source.read_text(encoding="utf-8"))
    cls = validator_for(schema)
    cls.check_schema(schema)
    validator = cls(schema)
    record = json.loads(source.with_name(fixture).read_text(encoding="utf-8"))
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
    for case in CASES:
        check(*case)
