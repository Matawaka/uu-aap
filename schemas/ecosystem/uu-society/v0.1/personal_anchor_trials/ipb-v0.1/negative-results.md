# Preserved negative observations

Initial configuration: git commit `9f2e8c9ebe870f3ee22f1df6f8a50e1ab7b6c4d3` (paired pilot reference and exact
implementation). All 20 pairs matched in D; this did not prove completeness.
An additional adversarial case modified candidate delegation depth to -1,
then recomputed the candidate digest. Actual initial result:
```json
{"status":"ELIGIBLE","reason":"IPB_MODEL_EVIDENCE_ONLY","action_authorized":false,"identity_established":false,"authority_created":false,"external_effects_performed":false}
```
This is a candidate-validation defect, not real authorization. The subsequent
configuration adds closed bounded input validation for D and regressions for
negative, fractional, unsafe and string depths, unknown fields and malformed
source/parent bindings. Initial bytes and report are preserved in Git history.

The baseline and deliberately weak arms remain negative comparisons, not
deployed authorization mechanisms. All nonmatched observations and mutation
deviations are retained in the machine-readable report. The initial paired
suite did not detect the malformed-depth defect: pair coverage is incomplete.
