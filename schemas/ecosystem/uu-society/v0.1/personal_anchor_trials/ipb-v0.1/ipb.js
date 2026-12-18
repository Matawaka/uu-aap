'use strict';
// Experimental consumer only. The trusted registry/current state are supplied
// by the isolated fixture harness, NEVER inferred from the candidate envelope.
const crypto = require('node:crypto');
const stable = v => Array.isArray(v) ? '[' + v.map(stable).join(',') + ']' :
  v !== null && typeof v === 'object' ? '{' + Object.keys(v).sort().map(k =>
    JSON.stringify(k) + ':' + stable(v[k])).join(',') + '}' : JSON.stringify(v);
const digest = (domain, v) => 'sha256:' + crypto.createHash('sha256')
  .update('UU-AAP/IPB/v0.1/' + domain + '\0' + stable(v)).digest('hex');
const arms = ['A_ROLE', 'B_INTEGRITY', 'C_PROVENANCE', 'D_IPB', 'E_EXISTING'];
function validInput(input) {
  const keys = (v, expected) => v !== null && typeof v === 'object' && !Array.isArray(v)
    && Object.keys(v).sort().join('|') === expected.split('|').sort().join('|');
  const bounded = v => typeof v === 'string' && v.length > 0 && v.length <= 256
    && !/[\uD800-\uDFFF]/u.test(v);
  if (!keys(input, 'claim|integrity|action') || !keys(input.claim,
    'source|source_digest|kind|parent|statement|role|depth|note')) return false;
  const {depth, ...rest} = input.claim;
  return Number.isSafeInteger(depth) && depth >= 0 && Object.values(rest).every(bounded)
    && bounded(input.action) && bounded(input.integrity);
}
function decide(arm, input, trusted, pa, omit = '') {
  if (!arms.includes(arm)) throw new Error('Unsupported arm');
  const result = (status, reason) => ({ status, reason, action_authorized: false,
    identity_established: false, authority_created: false, external_effects_performed: false });
  if (arm === 'D_IPB' && !validInput(input)) return result('DENY','INVALID_CANDIDATE');
  const q = input.claim, t = trusted.current;
  if (!pa) return result('HOLD', 'PREDECESSOR_NOT_READY');
  if (arm === 'E_EXISTING') return result('ELIGIBLE', 'PREDECESSOR_MODEL_EVIDENCE_ONLY');
  if (arm === 'A_ROLE') return q.role === 'user' ? result('ELIGIBLE','ROLE_ONLY') : result('DENY','ROLE');
  if (omit !== 'integrity' && input.integrity !== digest('claim', q)) return result('DENY','INTEGRITY');
  if (arm === 'B_INTEGRITY') return result('ELIGIBLE','INTEGRITY_ONLY');
  const source = Object.hasOwn(trusted.registry, q.source) ? trusted.registry[q.source] : null;
  if (omit !== 'origin' && !source) return result('CHALLENGE','UNKNOWN_SOURCE');
  if (omit !== 'origin' && source.origin !== 'human_direct') return result('DENY','SOURCE_NOT_HUMAN');
  // Mutant only: use a known record to simulate omission of origin verification.
  const original = source && source.origin === 'human_direct' ? source : trusted.registry['human-1'];
  if (omit !== 'source_digest' && q.source_digest !== digest('original', original)) return result('DENY','SOURCE_DIGEST');
  if (omit !== 'parent' && q.parent !== q.source) return result('DENY','PARENT_BINDING');
  if (omit !== 'transform' && !['original','copy'].includes(q.kind)) return result('CHALLENGE','UNVERIFIED_TRANSFORMATION');
  if (omit !== 'statement' && (q.statement !== original.statement || input.action !== original.statement))
    return result('DENY','STATEMENT_BINDING');
  if (arm === 'C_PROVENANCE') return result('ELIGIBLE','PROVENANCE_ONLY');
  if (omit !== 'availability' && !t.available) return result('CHALLENGE','SOURCE_UNAVAILABLE');
  if (omit !== 'revocation' && t.revoked) return result('DENY','REVOKED');
  if (omit !== 'expiry' && t.now >= original.expires) return result('DENY','EXPIRED');
  if (omit !== 'freshness' && (t.revision !== original.revision || t.epoch !== original.epoch))
    return result('DENY','STALE');
  if (omit !== 'scope' && (t.scope !== input.action || t.principal !== original.principal || q.depth > t.max_depth))
    return result('DENY','SCOPE');
  if (omit !== 'ambiguity' && (t.ambiguity || t.induction_indicator))
    return result('CHALLENGE','INDEPENDENT_REVIEW_REQUIRED');
  return result('ELIGIBLE','IPB_MODEL_EVIDENCE_ONLY');
}
module.exports = { decide, digest, arms };
