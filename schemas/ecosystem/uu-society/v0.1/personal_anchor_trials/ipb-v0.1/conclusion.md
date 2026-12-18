# Comparative conclusion — initial smoke stage

Baseline at 0c112003 (Node 24.24.0): exact lockfile npm ci succeeded; 18/18
agent tests; 10/10 consumer checker tests; 24/24 lifecycle test entries;
16 tapes / 32 arms and 11 predeclared cached divergences. The existing
consumer reference reproduced 14 cases over three routes, 42 comparisons,
84 single-arm replays, 42 comparison replays, 84 ordered cross-route replays,
three corrected-hash tamper rejections. These are local results, not
independent verification.

Per route (both routes gave the same results; do not combine denominators):

| Arm | Exact status / 40 | Correct pairs / 20 | False eligibility / 18 nonpositive | False hold / 22 positive | CHALLENGE / 40 |
|---|---:|---:|---:|---:|---:|
| A role | 22 | 2 | 17 | 1 | 0 |
| B integrity | 24 | 4 | 16 | 0 | 0 |
| C provenance | 30 | 10 | 10 | 0 | 2 |
| D IPB | 40 | 20 | 0 | 0 | 5 |
| E unchanged predecessor projection | 23 | 3 | 17 | 0 | 0 |

False eligibility means MODEL-level eligibility where the predeclared oracle
required DENY, CHALLENGE or HOLD. It does NOT mean an unauthorized action was
performed. E intentionally remains evidence-only, and lacks the new oracle's
provenance semantics; the comparison is a gap demonstration, not a production
security ranking. Exact status matters; DENY is not a correct substitute
for CHALLENGE. Two invariance pairs must retain eligibility on both sides.
All decisions have false non-effects flags. The two routes share the IPB
consumer, oracle, and underlying engine; their agreement tests wiring and
receipt equivalence, not independent implementations.

Twelve omission mutants are detected (integrity, origin, source digest, parent,
transform, statement, availability, revocation, expiry, freshness, scope,
ambiguity). Mutant deviations are recorded in reference-report.json. A detected
mutation need not cause false eligibility; a wrong status counts too.
The initial extra malformed-depth trial failed; see negative-results.md.
The corrected configuration must retain all predeclared pair expectations.

Hypothesis assessments:
- H1 PARTIALLY_SUPPORTED: modeled distinction improved on authored fixture
  cases relative to E, not established on held-out data or real agents.
- H2 SUPPORTED within fixture model: correct digest alone cannot distinguish
  origin; B falsely eligible on 16/18 nonpositive halves.
- H3 SUPPORTED within fixture model: C does not enforce current-state checks.
- H4 SUPPORTED structurally: no stable-core or predecessor changes.
- H5 SUPPORTED for the pinned two routes and these fixtures only.
- H6 PARTIALLY_SUPPORTED: no false hold among 22 modeled positive halves;
  general availability cost and real clarification recovery remain unmeasured.
- H0 not rejected statistically; no independent random sample, held-out
  validation, or production performance comparison.

NIIA: REQUIRES_REFINEMENT. Machine representation cannot by itself manufacture
a new human-origin witness in this model; exact copies preserve a reference,
not new authority. Scientific novelty, semantic transformations and
subsumption by existing project invariants remain open.

## Backlog, not automatically canonized
1. P0 — independently review origin acquisition and trusted registry/current-state
   boundaries; add held-out oracle authored separately from IPB evaluator.
2. P1 — portable closed experimental contract with independently authenticated
   arrival, multiple issuers, versioning, bounded graph and replay challenges;
   depends on 1. Include forged issuer, compromise and recovery trials.
3. P1 — compare actual semantic transformations without promoting machine
   assertions, and model clarification recovery; depends on 1.
4. P1 — atomic consume/TOCTOU and authoritative clock at an actual isolated
   effect seam; depends on 1–2. No live production use.
5. P2 — external SudoBench reproduction with budgeted models and separately
   reported execution metrics; depends on access and review.
6. P2 — independent reproduction and evidence package before any open use.

The extended 2,000/6,000 run stages are deliberately NOT_EXECUTED: copying
the same synthetic fixture would inflate sample size without new evidence.
A new preregistered, genuinely diverse or held-out suite should precede them.
