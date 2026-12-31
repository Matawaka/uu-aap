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
- JS reported PASS for its own four negative controls including missing intent non-effect and implicit permission expansion. The first cycle used separate inputs. See P1.2 below. Gate coordination and frontier controls remain JS-only here.

Scope is the published ASCII fixture. Only the two named flags are checked for presence. All supplied non-effects must be false. No general canonicalization, signature verification, complete chain or ActionPermit decision is implemented.

## P1.2 · Shared full-chain controls

Base `2c69a00bcaa4df2e55d4827f0dccc71fab2bc23d`. With Node 24 and the Python environment above:

```sh
cd tooling/core-replay/v0.1
python -B -m unittest discover
```

Local result: 8/8 tests passed, including three shared inputs. The harness regenerates all nine identities in order after each mutation, replaces exact old hash references throughout the receipts and checks identities and backward links before replay. Both readers consume the same compact JSON bytes. JS runs from a temporary copy with its original schema.

| Input | Python | JS | SHA-256 of serialized input |
| --- | --- | --- | --- |
| Baseline | accept | accept | edeab0e5837969add0dc666958e437d32f9ecad57a7354771f56469b0542a075 |
| Delete IntentReceipt action_performed | reject: non_effects | receipts[2] missing required non_effect action_performed | 12e6e37d02536b4e049af3e237198710c0bf46867abceb0fa614efc2de8f80d9 |
| Set AuthorityReceipt permissions_expanded true | reject: non_effects | receipts[3] non_effect permissions_expanded must be exactly false | 09cfbb643ef8db309d23a185fd17d5d7815ee1a48c41585797e3b34a7053cb7c |

No decision differences in these three cases. Python gives a coarser diagnostic. This does not establish gate parity. Next: measure missing coordination and mismatched frontier on full ActionPermit chains before changing either reader. Preserve any differing decisions.

## P1.3 · Historical ActionPermit divergence record

Base `ca722c986ca318f8eb4b563f988810ae24826742`. Run the P1.2 discovery command above. Local result: 10/10 tests passed on Node 24 and Python, including **two observed disagreements** on five shared inputs. The three earlier decisions and input hashes remained unchanged. A passing observation test preserves the discrepancy. It does not certify conformance.

Each case starts from the original nine receipts. The harness rebuilds identities and references and checks links before both readers see identical bytes. Neither validator was modified.

| Mutation | Python partial replay | JS first error | SHA-256 of input |
| --- | --- | --- | --- |
| Remove only the direct CoordinationReceipt predecessor from ActionPermit, keeping the coordination receipt in the chain | accepted | ActionPermit missing required predecessor type: one of CoordinationReceipt | 54167721ae9c32942a7439810f2066fa0c94a24bb5c9e31c1fc28ab760d70fe8 |
| Change only ActionPermit frontier.revision before rebuilding | accepted | ActionPermit prerequisite frontier mismatch | 661c8e4bf7c90c4ab6ec667021a015c173321bebe8df49bb406120f773f86e55 |

Python resolves supplied links but checks neither required predecessor types nor prerequisite frontier agreement. Its acceptance gives no execution authority. Gate parity failed in both cases.

P1.4: verify the two gate requirements against the public contract and document any ambiguity. Implement supported checks in the independent reader, retain this historical result, and replay these exact inputs plus the three controls. Report remaining differences.

## P1.4 · Direct prerequisites and revision

Reproduce the two historical failures at [#1059](https://github.com/Matawaka/uu-aap/commit/018fd328e21d7ee2afa5513888589826c9feae56) using the P1.2 discovery command. Run the same command on this revision for the corrected observations.

[Core v0.1](../../../protocols/core/v0.1/README.md#frontier-rules) requires a shared pre-action frontier and rejects missing prerequisites. [Validator guide, step 6](../../../docs/core/UU-AAP-Core-VALIDATOR-v0.1.ru.md#L74) specifies direct StateReceipt, IntentReceipt, AuthorityReceipt or ResponsibilityReceipt, and CoordinationReceipt. Python now requires these groups on ActionPermit and compares every direct predecessor revision to the permit revision. Mere earlier presence of coordination is insufficient. Observation times need not be identical for this check.

Local replay before and after the change: 10/10 tests passed in both versions under their respective expectations. The five serialized input SHA-256 values matched the P1.2 and P1.3 tables. JS, the contract and mutation generation were unchanged.

| Scenario | Python before | Python after | JS both runs |
| --- | --- | --- | --- |
| Baseline | accept | accept | accept |
| Missing intent flag | reject | reject | reject |
| Expanded permissions | reject | reject | reject |
| Missing coordination link | accept | reject (missing_coordination) | reject |
| Permit revision mismatch | accept | reject (frontier_mismatch) | reject |

Decision agreement increased from 3/5 to 5/5 on these inputs only. Python still reports coarser non-effect errors. Replay is partial and grants no authority. P1.5: test the alternative ResponsibilityReceipt path and absence of both authority types on shared chains. Preserve any differences before further changes.

## P1.5 · Responsibility branch and missing evidence

Base `3e92f8e4386c09525a9b856ef842be7462a2389a`. Run the P1.2 discovery command with Node 24. Local result: 13/13 observation tests passed. Seven of eight shared inputs agreed at chain level. The CLI exit status and the first rejection point are separate observations. No reader changes.

| Mutation | Python replay | JS validateChain | SHA-256 of serialized input |
| --- | --- | --- | --- |
| Substitute a synthetic ResponsibilityReceipt and rebuild links | accept | accept, then CLI exits 1 | 81bfb941eebd343a1c42130998eda59485f6fcf2bbbd2296d6097ccdd1a32a28 |
| Remove AuthorityReceipt and both incoming references, leaving eight receipts and neither type | reject at ActionPermit (missing_prerequisite) | reject at CoordinationReceipt | 8b74e5cefe9c12e348ac2ffa00e64c82ca07410ab06a71c010294226d9bdd2e0 |
| Remove only the authority link from CoordinationReceipt, retaining the direct ActionPermit link | accept | reject at CoordinationReceipt | 8f1a908135db64b3ac46ed0180f868ed68ba9203c41915438295e8be0da57f07 |

The JS CLI prints PASS positive after validateChain returns. Its later permission-expansion self-test assumes AuthorityReceipt exists and dereferences an undefined receipt on the alternative branch. The observation test explicitly expects this TypeError on Node 24. The synthetic responsibility assertion is a test input only.

Both JS rejections report a missing direct AuthorityReceipt or ResponsibilityReceipt at coordination. The isolated third control shows why the eight-receipt decision alone misses the Python coverage gap. No execution authority follows from acceptance.

P1.6: check direct coordination prerequisites against the public contract, implement confirmed Python checks, and separate JS candidate validation from fixture-specific self-tests while retaining the original negative controls. Update observation expectations only after preserving these results and rerun all eight inputs.

## P1.6 · Coordination checks and separate JS candidate validation

P1.5 is retained above. To reproduce the earlier 7/8 result and CLI TypeError use [the pre-fix revision](https://github.com/Matawaka/uu-aap/commit/7dd2a3011b38d1ee571a09a004c77720aa00adf9). The same P1.2 discovery command now runs 15 tests, including eight shared chains, isolated missing availability and intent checks in Python, and a JS self-test regression.

From the repository root, validate one Core v0.1 fixture with the existing fixture ID requirement:

```sh
node protocols/core/v0.1/validate-core.js --input protocols/core/v0.1/end-to-end.fixture.json
```

With no arguments the CLI runs the bundled positive and all four negative controls. With --input it validates only the specified file. Python now requires direct AvailabilityClaim, IntentReceipt and at least one of AuthorityReceipt or ResponsibilityReceipt for CoordinationReceipt per [validator guide step 5](../../../docs/core/UU-AAP-Core-VALIDATOR-v0.1.ru.md#L73).

Local comparison: 15/15 tests passed. All eight serialized input hashes matched the pre-fix run. Both readers accepted baseline and responsibility (JS exit 0). Both rejected neither and coordination_only_gap at coordination. The missing intent flag, expanded permissions, missing coordination link at permit, and mismatched permit revision stayed rejected. Agreement on these inputs: 8/8. This does not establish full conformance.

Next: compare revision mismatch isolated at coordination and the combined authority + responsibility case. Record differences before further changes.
