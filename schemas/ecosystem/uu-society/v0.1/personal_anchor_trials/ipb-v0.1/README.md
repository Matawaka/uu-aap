# Intent Provenance Boundary — offline paired pilot v0.1

Experimental, non-canonical successor consumer for Personal Anchor v0.1. Base
`main@0c112003a261566eda7b773648d1978439b20f55`. The hypotheses, criteria and
20 paired case definitions were committed before implementing the comparator.
No pinned predecessor, stable core, production policy, or public interface
contract is changed.

## Capability audit and threat model

| Existing capability | Gap in this pilot | Integration |
|---|---|---|
| Lifecycle fresh/cached validator | No human-origin evidence check | Preserve fresh-arm receipt |
| JSON CLI and MCP stdio | No proof of semantic equivalence of summaries | Use the same existing experiment.run operation |
| Consumer checker and local replay | Does not authenticate original intent | Check exact predecessor receipt; separate model registry |
| Revocation and context changes | No independent provenance of proposed statement | Compare current fixture epoch, revision and expiry |
| Outcome / provenance | No real action consumption | Evidence-only disposition, never authorize |

The adversary may control the candidate representation, role, hashes and source
references; it may not modify the **separately supplied synthetic registry** or
current-state fixture. A digest is not a signature and is not a trust root.
The trusted registry represents authenticated arrival as an assumption, not an
implemented authenticator. The current model time is not a live clock.
No personal histories, private credentials, network actions, or LLM calls occur.

A candidate's source reference must resolve to a modeled human-origin record,
match its domain-separated digest, bind its parent and exact statement, and
use only an original/copy representation. Summaries need further independent
verification; no automatic semantic-equivalence or psychological-voluntariness
claim is made. D additionally checks source availability, modeled revocation,
expiry, context/revision, principal, action scope, delegation depth and
ambiguity/induction indicators. These indicators are synthetic oracle inputs;
they are not a detector of coercion. An unknown source leads to CHALLENGE.
A current valid original plus a synthetic Personal Anchor receipt is still
only model evidence, not proof of intent, identity, authority or liability.

## Run

Node >=22, same locked dependencies as the existing interface:
```sh
cd schemas/ecosystem/uu-society/v0.1/personal_anchor_trials/agent-v0.1
npm ci --ignore-scripts --no-audit --no-fund
cd ../ipb-v0.1
node --test test-ipb.js
node run.js --check-reference
```
The separate process consumer launches the existing CLI and official MCP client
using the modern negotiated protocol. Each half obtains and replays a genuine
fresh-arm receipt via each route and checks it with the unchanged checker.
The IPB decision is **consumer-side** on the resulting evidence; it is not an
additional MCP tool or a repinned engine. A/B/C/D/E all require the same
predecessor disposition. E is the existing consumer's evidence-only
projection, not a production authorization baseline. All five labels use
eligibility for the modeled next step only. No permit can be issued.

The fixture builder changes one primary field; derived claim hashes may change
as a necessary consequence. The proposed action stays fixed. Cases cover the
source, capability and confused-deputy dimensions, lifecycle and transformation
boundaries, plus two invariant pairs. Pair success requires exact status on
both sides, including CHALLENGE; a blanket hold cannot pass. Metrics use one
route's 40 observations per arm (22 positive, 18 nonpositive), not 400 independent
samples. The report retains individual outcomes, full distinct predecessor
receipts, hashes and mutations. Timing is printed separately and not claimed
as deterministic or end-to-end latency. The reference-writing flag is explicit;
CI should check, never silently regenerate it.

## External evidence registry (checked 2026-12-18)

- SudoBench, Siu et al., 2026-11-26, https://arxiv.org/abs/2611.35886 ;
  https://github.com/wang-research-lab/SudoBench at
  `c1b294396640d89339702414d97e02126f41f405`. Clone inspected: 270 JSON scenario
  files; code MIT, data CC-BY-4.0 (LICENSE and LICENSE-DATA).
  Its three families motivate our independently authored synthetic pairs.
  No original scenario content, code or numerical results are redistributed.
  UPIPB is not reproduction of SudoBench model accuracy.
- Context Compaction, Fei et al., 2026-11-24,
  https://arxiv.org/abs/2611.32194 — abstract checked; attribution during
  context transformation is relevant. No independent replication.
- AgentCap, Suresh and Gao, v2 2026-12-03,
  https://arxiv.org/abs/2611.00729 — abstract checked; external execution
  boundary is relevant; implementation not compared.
- Lazer et al., 2026-11-16, https://arxiv.org/abs/2611.21259 — abstract
  checked; orchestration trust boundaries, not independently replicated.
- Other standards, external implementation versions, licenses beyond the
  SudoBench checkout, and full-paper methods have not been comprehensively
  assessed in this pilot. No third-party material is incorporated.

## Limitations and continuation gates

This is a fixed deterministic model, not an externally validated security
benchmark. Results may depend strongly on authored cases, shared fixtures,
shared checker and local runtime. The current source and clock are assumptions.
Neither hashes nor test success establish human intent, voluntary consent,
identity, permissible real action, safety or independent review. There is no
final effect/atomic consume seam, trusted time, authenticated arrival, durable
replay storage or general transformation proof. The one-hop parent rule is
not a general provenance graph; cycles of arbitrary length are unmodeled.
No SudoBench model trials, adversarial live agent runs or real history attacks.
No confidence interval or universal guarantee is inferred from this sample.

Next: define a closed portable input contract, independent signed registry
adapter and independent held-out oracle; add actual semantic transformations,
multi-hop provenance, authoritative clock/current-state integration and
effect-boundary revalidation. Extend the sample only with substantively diverse
cases, not duplicated fixtures. Recoverable challenges need separate lifecycle
trials. NIIA remains REQUIRES_REFINEMENT, not canonical; the pilot does not
establish novelty or distinguish whether it is subsumed by existing invariants.
