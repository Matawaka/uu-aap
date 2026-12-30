# Capability Selection v0.1 schema erratum

Use [this JSON Schema](capability-selection.schema.json) with the [existing fixture](../../v0.1/conformance.fixture.json). It retains the original logical schema ID. Load only one representation for that ID.

The protected [original](../../v0.1/capability-selection.schema.json) contains an extra closing brace before the result definition. It fails JSON parsing. The erratum removes that single byte, placing result, non_effects and content_hash inside properties. The P0 check verifies the source digest, exact correction, fixture and negative controls. Historical validators, selection rules and receipts stay unchanged.

The error remains present in the protected path. Consumers must select the corrected schema explicitly.
