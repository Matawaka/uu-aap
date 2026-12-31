# P1 · Core v0.1 fixture replay

Baseline main `25c4794491568830c9159d728cab091c117bd9b4`. Python implementation from the public envelope, fixture and validator guide. No JS imports or execution by the consumer. This is a separate implementation by the same project, pending independent external reproduction.

Run from repository root in a Python virtual environment:

```sh
python -m pip install jsonschema==4.26.0
python -B tooling/core-replay/v0.1/replay.py
python -B tooling/core-replay/v0.1/test_replay.py
node protocols/core/v0.1/validate-core.js
```

Local observations before any contract changes:

- Python reproduced 9/9 ordered content hashes, validated the envelopes and resolved prior links within subject ID and scope. The JS suite accepted the published chain.
- Python rejected stale issuer identity and an unknown predecessor. It rejected missing IntentReceipt.action_performed and true AuthorityReceipt.permissions_expanded under non_effects after recomputing each mutated identity. Both unmodified prefixes passed. Prefixes isolate the flag check from downstream links.
- JS reported PASS for its own four negative controls including missing intent non-effect and implicit permission expansion. No shared mutated inputs were compared. Gate coordination and frontier controls remain JS-only here.

Scope is the published ASCII fixture. Only the two named flags are checked for presence. All supplied non-effects must be false. No general canonicalization, signature verification, complete chain or ActionPermit decision is implemented.

Next: replay the same two flag mutations through both implementations on full chains with all downstream references rebuilt. Record first rejection reasons and any divergence before changing rules.
