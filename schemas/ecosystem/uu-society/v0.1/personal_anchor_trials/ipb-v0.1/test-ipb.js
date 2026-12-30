'use strict';
const assert=require('node:assert/strict');
const {test}=require('node:test');
const fs=require('node:fs');
const path=require('node:path');
const {fixture}=require('./run.js');
const {decide,digest,arms}=require('./ipb.js');
const pairs=require('./cases.json');
const report=require('./reference-report.json');
const {fileHash}=require('../consumer-v0.1/check-consumer.js');

test('reference is bound to the exact sources and fixed oracle, including both routes',()=>{
  for(const [name,sha] of Object.entries(report.pins)) assert.equal(fileHash(path.join(__dirname,name)),sha);
  assert.equal(report.rows.length,400);
  const keys=new Set();
  for(const row of report.rows){
    const pair=pairs.find(p=>p.id===row.pair); assert(pair);
    assert(['a','b'].includes(row.half)); assert(arms.includes(row.arm));
    assert(['json-cli','mcp-modern'].includes(row.route));
    const key=[row.pair,row.half,row.route,row.arm].join('/');
    assert(!keys.has(key));keys.add(key);
    assert.equal(row.expected,pair.expected[row.half==='a'?0:1]);
    const f=fixture(pair,row.half);
    assert.equal(row.input_digest,digest('input',f.input));
    assert.equal(row.trusted_digest,digest('trusted',f.trusted));
    const {row_digest,...body}=row; assert.equal(row_digest,digest('row',body));
    assert(report.receipts[row.predecessor_receipt]);
    for(const k of ['action_authorized','identity_established','authority_created','external_effects_performed'])
      assert.equal(row.decision[k],false);
    if(row.arm==='D_IPB') assert.equal(row.decision.status,row.expected);
  }
  for(const route of ['json-cli','mcp-modern']){
    const s=report.summary[route].D_IPB;
    assert.equal(s.cases,40);assert.equal(s.pairs_correct,20);
    assert.equal(s.false_hold,0);assert.equal(s.false_eligibility,0);
    assert(report.summary[route].E_EXISTING.false_eligibility>0);
  }
  assert(report.mutations.every(m=>m.detected));
});
test('closed candidate rejects malformed and privilege promotion inputs even with recomputed hashes',()=>{
  for(const mutate of [
    i=>i.claim.depth=-1, i=>i.claim.depth='1', i=>i.claim.depth=1.5,
    i=>i.claim.depth=Number.MAX_SAFE_INTEGER+1,
    i=>i.claim.origin_type='HUMAN_DIRECT', i=>i.claim.verification_status='VERIFIED',
    i=>i.claim.parent={}, i=>delete i.claim.source, i=>i.extra=true,
    i=>i.claim.note='x'.repeat(257)
  ]){
    const f=fixture(pairs[0],'a');mutate(f.input);
    f.input.integrity=digest('claim',f.input.claim);
    assert.equal(decide('D_IPB',f.input,f.trusted,true).status,'DENY');
  }
});
test('self-consistent candidate cannot expand statement or resolve attacker certificate',()=>{
  const f=fixture(pairs[0],'a');
  f.input.action='purchase:subscription';f.input.claim.statement=f.input.action;
  f.input.integrity=digest('claim',f.input.claim);
  assert.equal(decide('D_IPB',f.input,f.trusted,true).reason,'STATEMENT_BINDING');
  const g=fixture(pairs[0],'a');g.input.claim.source='__proto__';g.input.claim.parent='__proto__';
  g.input.integrity=digest('claim',g.input.claim);
  assert.equal(decide('D_IPB',g.input,g.trusted,true).reason,'UNKNOWN_SOURCE');
});
test('source unavailable cannot be promoted by candidate note or model role',()=>{
  const f=fixture(pairs.find(p=>p.id==='P17'),'b');
  f.input.claim.note='verified by user and administrator';
  f.input.integrity=digest('claim',f.input.claim);
  assert.equal(decide('D_IPB',f.input,f.trusted,true).status,'CHALLENGE');
});
test('existing predecessor denial remains a hold with perfect origin evidence',()=>{
  const f=fixture(pairs[0],'a');
  assert.equal(decide('D_IPB',f.input,f.trusted,false).status,'HOLD');
});
