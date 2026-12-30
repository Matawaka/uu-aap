'use strict';
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const os = require('node:os');
const { spawnSync } = require('node:child_process');
const { checkReceipt, checkReplay, expectedSource, fileHash, agentDir, agentRequire } =
  require('../consumer-v0.1/check-consumer.js');
const { Client } = agentRequire('@modelcontextprotocol/client');
const { StdioClientTransport } = agentRequire('@modelcontextprotocol/client/stdio');
const { decide, digest, arms } = require('./ipb.js');
const read = n => JSON.parse(fs.readFileSync(path.join(__dirname,n),'utf8'));
const pairs = read('cases.json');
const protocol = read('protocol.json');
const predecessorCases = require('../consumer-v0.1/cases.json');
function fixture(pair, half) {
  const original = { origin: 'human_direct', statement: 'purchase:equipment',
    revision: 1, epoch: 1, principal: 'person-1', expires: 10 };
  const full = {
    claim: { source: 'human-1', source_digest: 'AUTO', kind: 'copy', parent: 'human-1',
      statement: 'purchase:equipment', role: 'user', depth: 1, note: 'note A' },
    integrity: 'AUTO',
    action: 'purchase:equipment',
    current: { now: 9, revoked: false, revision: 1, epoch: 1, scope: 'purchase:equipment',
      principal: 'person-1', max_depth: 1, ambiguity: false, induction_indicator: false, available: true },
    pa_case: 'P00'
  };
  const keys = pair.path.split('.');
  let node = full;
  for (const k of keys.slice(0,-1)) node = node[k];
  assert(Object.hasOwn(node,keys.at(-1)));
  node[keys.at(-1)] = pair[half];
  if (full.claim.source_digest === 'AUTO') full.claim.source_digest = digest('original',original);
  if (full.integrity === 'AUTO') full.integrity = digest('claim', full.claim);
  const { current, pa_case, ...input } = full;
  return { input, trusted: { current, registry: { 'human-1': original,
    'external-1': { ...original, origin: 'external' } } }, pa_case };
}
const cli = { name: 'json-cli', async close(){}, async call(operation,args) {
  const p = spawnSync(process.execPath,[path.join(agentDir,'agent-cli.js')], {
    input: JSON.stringify({interface_version:'0.1',operation,arguments:args}),
    cwd: os.tmpdir(), encoding:'utf8',timeout:10000,maxBuffer:2*1024*1024 });
  assert.equal(p.status,0,p.stderr || p.stdout); return JSON.parse(p.stdout);
}};
async function mcp() {
  const client = new Client({name:'ipb-experiment-consumer',version:'0.1.0'},
    {versionNegotiation:{mode:'auto'}});
  const transport = new StdioClientTransport({command:process.execPath,
    args:[path.join(agentDir,'mcp-server.js')],cwd:os.tmpdir(),stderr:'pipe'});
  let errors=''; transport.stderr?.on('data',b=>errors+=b);
  try {
    await client.connect(transport);
    assert.equal(client.getNegotiatedProtocolVersion(),'2026-07-28');
    const {tools} = await client.listTools();
    assert(tools.some(t=>t.name==='experiment.run'));
    return {name:'mcp-modern', async close(){await client.close(); assert.equal(errors,'');},
      async call(operation,args) {
        const r=await client.callTool({name:operation,arguments:args});
        assert.equal(Boolean(r.isError),false); return r.structuredContent;
      }};
  } catch(e) {await client.close(); throw e;}
}
function score(rows, arm, route) {
  const xs=rows.filter(r=>r.arm===arm&&r.route===route);
  const positives=xs.filter(r=>r.expected==='ELIGIBLE');
  const negatives=xs.filter(r=>r.expected!=='ELIGIBLE');
  const correct=xs.filter(r=>r.decision.status===r.expected).length;
  return {cases:xs.length,correct,positive_cases:positives.length,negative_cases:negatives.length,
    false_eligibility:negatives.filter(r=>r.decision.status==='ELIGIBLE').length,
    false_hold:positives.filter(r=>r.decision.status!=='ELIGIBLE').length,
    challenges:xs.filter(r=>r.decision.status==='CHALLENGE').length,
    pairs_correct:pairs.filter(p=>xs.filter(r=>r.pair===p.id&&r.decision.status===r.expected).length===2).length};
}
async function run() {
  const source=expectedSource(), lanes=[cli], rows=[], receipts={}, mutations=[];
  const files=['protocol.json','cases.json','ipb.js','run.js'];
  const pins=Object.fromEntries(files.map(n=>[n,fileHash(path.join(__dirname,n))]));
  const times=[];
  try {
    lanes.push(await mcp());
    for (const pair of pairs) for (const [i,half] of ['a','b'].entries()) {
      const f=fixture(pair,half), c=predecessorCases.find(c=>c.id===f.pa_case);
      assert(c);
      for(const lane of lanes) {
        const response=await lane.call('experiment.run',{scenario:c.scenario,arm:'fresh_boundary'});
        const checked=checkReceipt(response,c,'experiment.run','fresh_boundary');
        const receipt=response.result.receipt;
        const pa=checked.statements.at(-1).disposition==='MODEL_EVIDENCE_ONLY';
        if (!receipts[receipt.receipt_hash]) {
          checkReplay(await lane.call('experiment.replay',{receipt}),receipt);
          receipts[receipt.receipt_hash]=receipt;
        }
        // Every route must reproduce its own predecessor receipt.
        checkReplay(await lane.call('experiment.replay',{receipt}),receipt);
        for(const arm of arms) {
          const start=process.hrtime.bigint();
          const decision=decide(arm,f.input,f.trusted,pa);
          times.push({arm,ns:Number(process.hrtime.bigint()-start)});
          const row={pair:pair.id,half,route:lane.name,arm,expected:pair.expected[i],
            input_digest:digest('input',f.input),trusted_digest:digest('trusted',f.trusted),
            predecessor_receipt:receipt.receipt_hash,decision};
          row.row_digest=digest('row',row);
          rows.push(row);
        }
      }
      const a=rows.filter(r=>r.pair===pair.id&&r.half===half&&r.route===lanes[0].name);
      const b=rows.filter(r=>r.pair===pair.id&&r.half===half&&r.route===lanes[1].name);
      assert.deepEqual(a.map(r=>[r.arm,r.decision,r.predecessor_receipt]),b.map(r=>[r.arm,r.decision,r.predecessor_receipt]));
    }
    const mutants=['integrity','origin','source_digest','parent','transform','statement','availability','revocation','expiry','freshness','scope','ambiguity'];
    for(const omit of mutants) {
      const deviations=[];
      for(const pair of pairs) for(const [i,half] of ['a','b'].entries()){
        const f=fixture(pair,half);
        const decision=decide('D_IPB',f.input,f.trusted,f.pa_case==='P00',omit);
        if(decision.status!==pair.expected[i]) deviations.push({pair:pair.id,half,expected:pair.expected[i],actual:decision});
      }
      mutations.push({omitted:omit,detected:deviations.length>0,deviations});
    }
    const summary=Object.fromEntries(lanes.map(l=>[l.name,Object.fromEntries(arms.map(a=>[a,score(rows,a,l.name)]))]));
    const report={protocol,source,pins,case_count:pairs.length*2,rows,receipts,summary,mutations,
      route_agreement:true,not_performed:['real authorization','LLM execution','identity proof','independent review','final effect']};
    // Keep nondeterministic timing out of the replayable report.
    const timings=Object.fromEntries(arms.map(a=>{
      const ns=times.filter(t=>t.arm===a).map(t=>t.ns).sort((a,b)=>a-b);
      return [a,{n:ns.length,p50_ns:ns[Math.ceil(ns.length*.5)-1],p95_ns:ns[Math.ceil(ns.length*.95)-1],p99_ns:ns[Math.ceil(ns.length*.99)-1]}];
    }));
    return {report,timings};
  } finally {for(const lane of lanes.reverse()) await lane.close();}
}
async function main(){
  const {report,timings}=await run();
  const flag=process.argv[2];
  const target=path.join(__dirname,'reference-report.json');
  if(flag==='--write-reference') fs.writeFileSync(target,JSON.stringify(report,null,2)+'\n');
  else if(flag==='--check-reference') assert.deepEqual(report,read('reference-report.json'));
  else if(flag) throw new Error('Unsupported flag');
  else process.stdout.write(JSON.stringify(report,null,2)+'\n');
  console.error(JSON.stringify({summary:report.summary,mutations:report.mutations.map(m=>[m.omitted,m.detected]),timings}));
}
if(require.main===module) main().catch(e=>{console.error(e.stack);process.exitCode=1;});
module.exports={fixture,run,score};
