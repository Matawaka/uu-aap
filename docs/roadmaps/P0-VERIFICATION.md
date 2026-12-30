# P0 verification record · 30 December 2026

Scope: integration of the research archive, reproducibility of retained CI evidence and regression checks. This record carries no certification, activation, merge or release authority.

## Evidence reader

The two artifacts for the original run 36316768214 were no longer listed. The default offline expectation remains pinned to that historical run. For the live check, [#1014](https://github.com/Matawaka/uu-aap/pull/1014) added a distinct expectation for [HA-1 run 52482505465](https://github.com/Matawaka/uu-aap/actions/runs/52482505465). [Reader run 52483277370](https://github.com/Matawaka/uu-aap/actions/runs/52483277370) captured public metadata.

| Archive | Artifact ID | SHA-256 |
| --- | --- | --- |
| Python 3.12 | 18128193259 | `ee1437d4cab4c799471a1f9aa9877b0f5970d848705e09e8584858cb4fd796f4` |
| Python 3.13 | 18126969311 | `e4918122131359a55fd8860ad212cd9a349256191577a1aa541fa731e2dafa28` |
| Reader metadata and test logs | 18129150443 | `ab5ad5d5bf3906407e8d80d2af01481313b75c53482d3a9ff35e527fcd619f24` |

After verifying the three archive digests, extract the reader archive into a separate directory. Keep both HA-1 ZIPs intact. From the repository root, set EVIDENCE to that directory, with the two HA-1 files named by ID as below.

```bash
reader=tools/ci_evidence_reader/v0_1
python -I -B "$reader/prepare_smoke.py" --live > "$EVIDENCE/expected.json"
cmp "$EVIDENCE/expected.json" "$EVIDENCE/live/expectation.json"
python -I -B "$reader/reader.py" --expectation "$EVIDENCE/expected.json" \
  --capture "$EVIDENCE/live/capture.json" \
  --py312 "$EVIDENCE/github-actions-artifact-18128193259.zip" \
  --py313 "$EVIDENCE/github-actions-artifact-18126969311.zip"
```

The offline replay returned `CAPTURE_MATCHED`. Omitting the Python 3.13 archive returned `CAPTURE_INCOMPLETE`. The reader retained `workflow_assurance=INSUFFICIENT_EVIDENCE`. Capture consistency alone cannot authenticate a recorder or establish independent acceptance. The [retention procedure](../design/harness-assurance/CI-EVIDENCE-RETENTION.md) describes how to refresh the live profile.

## Research lineage

Run `python -B tooling/p0/verify_archive.py 19` after checkout. The expected Git trees come from the original chain through `ec4e6826ff2a1be90751e44077d8fec3e96ecbb2`. This checks the archived data and source identities. Squash commits have distinct identities.

- v0.8. [Run 52485165473](https://github.com/Matawaka/uu-aap/actions/runs/52485165473) failed exact replay. [Run 52752458538](https://github.com/Matawaka/uu-aap/actions/runs/52752458538) passed 245 upstream tests and confirmed the only byte change was the observed Linux platform string. The workflow verifies each result digest independently. Exact replay remains NONPASS on that runner.
- v0.13. [Run 34217497382](https://github.com/Matawaka/uu-aap/actions/runs/34217497382) failed the namespace ownership gate. Preserve the [complete negative observation and earlier inconclusive attempts](../../research/related-work-novelty-boundary-2025-2026/v0.13/STATUS.md). The archive check verifies identity and negative evidence. It does not qualify the original environment.
- v0.14–v0.19. The selected environment and synthetic adapters have narrower scopes. [Original upstream Task and metric](../../research/related-work-novelty-boundary-2025-2026/v0.19/STATUS.md) remain NONPASS. No model evaluation or dispatch is asserted.

## Review evidence and limits

The public API for [comment 5471862585](https://github.com/Matawaka/uu-aap/issues/422#issuecomment-5471862585) returned HTTP 404 on 29 and 30 December 2026. The authenticated connector listed no comments on #422. Retain the original receipt and the later pilot disposition. Source availability and reviewer independence remain unresolved. No cause of the 404 is inferred.

Use separate checkouts for time-specific assertions. The external input validator passed at #845 (`1c134694`), the frontier reconciliation at #841 (`9bce100a`) and the backlog registry at #876 (`3a8c836b`). Their original roadmap markers or changed-path constraints do not describe later main revisions.

Changes to this record select the native C2PA, source-adapter, attestation, KONTUR ledger, IPB and CI reader checks. Their existing tests, permissions and evidence conditions remain in force. Release and deployment are separate actions.

## Structural checks

The initial scan found two malformed documents. Validate the [Interface Registry schema](../../protocols/interface-registry/v0.1/interface-registry.schema.json) and the [Capability Selection erratum](../../protocols/integration/capability-selection/errata/v0.1/README.md) with `python -B tooling/p0/check_schemas.py`. The latter retains the protected predecessor. A strict JSON scan of that original still reports extra data at byte offset 7823. Use the erratum for current parsing. No FCL protection was relaxed.

Run the archive workflow on an exact checkout with full history. It verifies all 19 source trees, historical receipt validators for v0.1–v0.11 and offline controls for v0.12–v0.19. These tests do not reinstall or qualify earlier external environments. A historical result can remain negative while its integrity check succeeds.
