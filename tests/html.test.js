import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, mkdtempSync, rmSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { renderHtml, sparkModel } from '../renderer/html.mjs';

const cli = fileURLToPath(new URL('../scripts/stem-visualizer.mjs',import.meta.url));
const fixture = name=>JSON.parse(readFileSync(new URL('../examples/'+name+'.json',import.meta.url)));
const film = doc=>JSON.parse(doc.split('id="film">')[1].split('</script>')[0]);

test('Spark compiles key-preserving copies and combines with a two-second final hold',async()=>{
  const input = fixture('spark');
  const {document,metrics} = await renderHtml(input);
  const {packets,totals} = sparkModel(input.scenes[0].technical.partitions);
  assert.equal(packets.length,4);
  assert.deepEqual(Object.fromEntries(totals),{spark:2, data:2, ai:1});
  assert.deepEqual(packets.map(p=>p.dest),[0,1,0,1]);
  const steps = film(document).variants[0].steps;
  const tokens = steps.map(step=>step.items.filter(x=>x.type==='token'));
  assert.deepEqual(tokens.map(t=>t.length),[5,4,4,3]);
  assert.equal(tokens[0][2].mergeInto,tokens[1][0].id);
  for (const row of tokens) assert.equal(row.reduce((sum,x)=>sum+Number(x.text.split(' · ')[1]),0),5);
  assert.equal(metrics.durationMs,8000);
  assert.equal(metrics.finalHoldMs,2000);
  assert.ok(metrics.bytes<100000);
});

test('HTML defaults work in an unrelated workspace with no Python or plugin',t=>{
  const cwd=mkdtempSync(path.join(os.tmpdir(),'stem-html-'));
  t.after(()=>rmSync(cwd,{recursive:true,force:true}));
  const run=(...args)=>spawnSync(process.execPath,[cli,...args],{cwd,encoding:'utf8',
    env:{...process.env, STEM_GIF_PYTHON:'missing-interpreter'}});
  const plan=JSON.parse(run('plan','--brief','GRPO 组内优势').stdout);
  assert.equal(plan.motionPlan.example,'examples/grpo.py');
  assert.equal(plan.motionPlan.defaultDeliverables[0],'standalone HTML');
  const args=['render','--input',fileURLToPath(new URL('../examples/charts.json',import.meta.url)),
    '--output-dir',path.join(cwd,'chart'),'--theme','dark'];
  const result=run(...args);
  assert.equal(result.status,0,result.stderr);
  const {format,metrics,animation}=JSON.parse(result.stdout);
  assert.equal(format,'html');
  assert.equal(metrics.durationMs,15000);
  assert.equal(film(readFileSync(animation,'utf8')).theme,'dark');
  assert.match(run(...args).stderr,/empty/);
  assert.match(run(...args,'--format','html','--python','unwanted').stderr,/gif/);
  assert.match(run(...args,'--format','mp4').stderr,/format/);
});

test('untrusted text and replacement patterns remain inert JSON with exact values',async()=>{
  const input=fixture('explanation');
  const payload="</script><script>window.injected=1</script>$&$`$'Ω";
  input.title=payload;
  input.scenes[0].nodes[0].label=payload;
  const {document}=await renderHtml(input);
  assert.ok(!document.includes(payload));
  assert.equal(film(document).title,payload);
  assert.equal(film(document).variants[0].steps[0].items.find(i=>i.id==='0:name0').hint,payload);
  input.source='invalid';
  await assert.rejects(renderHtml(input),/evidence/);
});

test('line series keep a shared nonzero baseline and preserve sample values',async()=>{
  const input=fixture('charts');
  const scene=input.scenes[2];
  input.scenes=[scene];
  scene.chart.type='line';
  scene.chart.baseline=100;
  scene.chart.series.push({id:'second',label:'第二组',values:[100,100,120,120]});
  const {document}=await renderHtml(input);
  const items=film(document).variants[0].steps.at(-1).items;
  assert.equal(items.find(i=>i.id==='0:point1.0').y,328);
  assert.equal(items.find(i=>i.id==='0:point0.0').y,items.find(i=>i.id==='0:point1.3').y);
  assert.equal(items.find(i=>i.id==='0:point0.3').y,96);
});

test('a formula question selects an executable math example and preserves the mechanism route',()=>{
  const plain=spawnSync(process.execPath,[cli,'plan','--brief','customer support flow'],{encoding:'utf8'});
  assert.equal(JSON.parse(plain.stdout).motionPlan.experiment,undefined);
  for (const [brief,path,arg] of [
    ['为什么 GRPO 要标准化','grpo_ruler'],['MoE 加权重心','moe_balance'],['Attention 投影','math_gallery','attention'],
    ['PPO 裁剪','math_gallery','ppo'],['LayerNorm','math_gallery','layernorm'],
  ]) {
    const res=spawnSync(process.execPath,[cli,'plan','--brief',brief],{encoding:'utf8'});
    const plan=JSON.parse(res.stdout).motionPlan;
    assert.equal(plan.example,'examples/'+path+'.py');
    assert.equal(plan.experiment.argument,arg);
    assert.equal(plan.guide,'docs/math-intuition.md');
  }
});
