// Real Chromium, file://, with network disabled. Requires devDependencies only in the test checkout.
import { after, before, test } from 'node:test';
import assert from 'node:assert/strict';
import { chromium } from 'playwright-core';
import { execFileSync, spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, writeFileSync, rmSync, existsSync } from 'node:fs';
import { pathToFileURL, fileURLToPath } from 'node:url';
import os from 'node:os';
import path from 'node:path';
import { renderHtml } from '../renderer/html.mjs';

const root = fileURLToPath(new URL('../',import.meta.url));
const palettes = JSON.parse(readFileSync(path.join(root,'stemviz/palette.json'),'utf8'));
const paperRgb = theme => palettes[theme].paper.slice(1).match(/../g).map(part => parseInt(part, 16));
const tmp = mkdtempSync(path.join(os.tmpdir(),'stem-browser-'));
const skill = path.join(tmp,'stem-visualizer');
const examples = ['grpo','fsdp','moe','charts','explanation','spark'];
const standaloneLabs=['grpo_ruler','moe_balance','waves'];
const labs=[...standaloneLabs,'attention','softmax','layernorm','ppo','momentum','muon'];
const file = name=>path.join(tmp,name+'.html');
const python = process.env.STEM_TEST_PYTHON || 'python3';
const verify = (...files)=>spawnSync(process.execPath,[path.join(skill,'scripts/verify-html.mjs'),...files],{encoding:'utf8',cwd:tmp});
let browser;
before(async()=>{
  execFileSync(process.execPath,[path.join(root,'scripts/export-skill.mjs'),tmp]);
  for (const name of examples.slice(0,3)) execFileSync(python,['-I',path.join(skill,'examples',name+'.py'),file(name)],{cwd:tmp});
  for (const name of examples.slice(3)) {
    const result = JSON.parse(execFileSync(process.execPath,[path.join(skill,'scripts/stem-visualizer.mjs'),'render',
      '--input',path.join(skill,'examples',name+'.json'),'--output-dir',path.join(tmp,name)],{cwd:tmp}));
    writeFileSync(file(name),readFileSync(result.animation));
  }
  for (const name of labs) {
    const standalone=standaloneLabs.includes(name);
    const script=path.join(skill,'examples',standalone?name+'.py':'math_gallery.py');
    execFileSync(python,['-I',script,...(standalone?[]:[name]),file(name)],{cwd:tmp});
  }
  const options = process.env.STEM_BROWSER ? {executablePath:process.env.STEM_BROWSER} :
    existsSync('/Applications/Microsoft Edge.app') ? {channel:'msedge'} : {channel:'chrome'};
  browser = await chromium.launch({...options,headless:true});
});
after(async()=>{await browser?.close();rmSync(tmp,{recursive:true,force:true})});

async function open(t,name,width=1280,height=720) {
  const page = await browser.newPage({offline:true,viewport:{width,height}});
  const errors = [];
  page.on('pageerror',e=>errors.push(e.message));
  page.on('request',req=>{if(!req.url().startsWith('file:')) errors.push(req.url())});
  t.after(async()=>{await page.close();assert.deepEqual(errors,[])});
  await page.goto(pathToFileURL(file(name)).href);
  await checkTheme(page, 'light');
  return page;
}

async function checkTheme(page, theme) {
  const actual = await page.evaluate(keys => {
    const root = getComputedStyle(document.documentElement);
    const colors = Object.fromEntries(keys.map(k => [k, root.getPropertyValue('--'+k).trim()]));
    const paper = getComputedStyle(document.querySelector('.viewport')).backgroundColor;
    return {colors, paper};
  }, Object.keys(palettes[theme]));
  assert.deepEqual(actual.colors, palettes[theme]);
  assert.equal(actual.paper, 'rgb(' + paperRgb(theme).join(', ') + ')');
}

test('README cover and GIF previews use the same warm paper as the player', async t => {
  assert.equal(palettes.light.paper, '#f5f3ee');
  const page = await browser.newPage({offline:true});
  t.after(()=>page.close());
  const assets = ['stem-showcase.svg', 'attention.gif', 'moe.gif', 'waves.gif'];
  for (const asset of assets) {
    const data = readFileSync(path.join(root, 'docs/assets', asset)).toString('base64');
    const mime = asset.endsWith('.svg') ? 'svg+xml' : 'gif';
    const color = await page.evaluate(async url => {
      const image = new Image();
      image.src = url;
      await image.decode();
      const ctx = document.createElement('canvas').getContext('2d');
      ctx.drawImage(image, -20, -20);
      return Array.from(ctx.getImageData(0, 0, 1, 1).data);
    }, 'data:image/' + mime + ';base64,' + data);
    assert.deepEqual(color, [...paperRgb('light'), 255], asset);
  }
});

for (const name of examples) test(name+' works offline from the standalone export and all variants pass geometry checks',async t=>{
  const page=await open(t,name);
  const result=await page.evaluate(()=>window.stem.verify());
  assert.deepEqual(result.issues,[]);
  assert.ok(result.samples>25);
  const play = await page.locator('#play').boundingBox();
  assert.ok(play.y+play.height<=720,'Controls below fold');
  await page.click('#theme');
  assert.equal(await page.locator('html').getAttribute('data-theme'),'dark');
  await checkTheme(page,'dark');
  await page.click('#refs');
  assert.ok(await page.locator('#source').isVisible());
  await page.click('#refs');
  await page.setViewportSize({width:375,height:812});
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),375);
  await page.click('#zoom');
  assert.equal(await page.evaluate(()=>document.querySelector('.viewport').scrollWidth>=920),true);
  await page.click('#zoom');
  await page.click('#next');
  assert.equal(await page.textContent('#counter'),'02');
  await page.click('#back');
  assert.equal(await page.textContent('#counter'),'01');
});

test('play, pause, scrub, rewind, click, keyboard, loop, speed and stable final hold',async t=>{
  const page=await open(t,'spark');
  assert.equal(await page.evaluate(()=>window.stem.playing),true);
  await page.click('#reset');
  await page.selectOption('#speed','2');
  await page.click('#play');
  await page.waitForFunction(()=>window.stem.time>100);
  await page.click('#play');
  const start=await page.evaluate(()=>window.stem.time);
  assert.ok(start>0);
  assert.equal(await page.evaluate(()=>window.stem.playing),false);
  await page.keyboard.press('ArrowRight');
  assert.equal(await page.textContent('#counter'),'02');
  await page.keyboard.press('ArrowLeft');
  assert.equal(await page.textContent('#counter'),'01');
  const range = await page.locator('#position').boundingBox();
  await page.mouse.move(range.x+8,range.y+range.height/2);
  await page.mouse.down();
  await page.mouse.move(range.x+range.width*.45,range.y+range.height/2,{steps:10});
  await page.mouse.up();
  const time=await page.evaluate(()=>window.stem.time);
  assert.ok(time>3400 && time<3800);
  const frame = ms=>page.evaluate(ms=>{window.stem.seek(ms);return document.querySelector('#canvas').innerHTML},ms);
  const gap = await page.evaluate(()=>{
    let min=Infinity;
    for (let ms=3010;ms<4200;ms+=10) {
      window.stem.seek(ms);
      const packets=[...document.querySelectorAll('#canvas circle')];
      if (packets.length!==4) return -1;
      packets.forEach((a,i)=>packets.slice(i+1).forEach(b=>{
        min=Math.min(min,Math.hypot(a.cx.baseVal.value-b.cx.baseVal.value,a.cy.baseVal.value-b.cy.baseVal.value));
      }));
    }
    return min;
  });
  assert.ok(gap>20,'Shuffle packets overlap. Minimum separation: '+gap);
  const moving = await frame(3600);
  assert.ok(moving.includes('<circle'));
  const final=await frame(6000);
  assert.notEqual(moving,final);
  assert.equal(await frame(8000),final);
  assert.equal(await frame(3600),moving);
  await page.click('#steps button:last-child');
  assert.equal(await page.evaluate(()=>window.stem.time),6000);
  await page.click('#loop');
  await frame(7960);
  await page.click('#play');
  await page.waitForFunction(()=>window.stem.time<1000 && window.stem.playing);
  await page.click('#reset');
  assert.equal(await page.evaluate(()=>window.stem.time),0);
  await page.click('#loop');
  await frame(7960);
  await page.click('#play');
  await page.waitForFunction(()=>window.stem.time===8000 && !window.stem.playing);
});

test('parameter controls change the calculations while retaining the selected step',async t=>{
  for (const [name,query,before,after] of [
    ['moe','[data-key^="packet"]',6,3],['fsdp','[data-key$=".chip"]',4,2],
    ['grpo','[data-key="v2"]', '-0.302','+0.000'],
  ]) {
    const page=await open(t,name);
    await page.click('#steps button:last-child');
    const read=()=>name==='grpo'?page.textContent(query):page.locator(query).count();
    assert.equal(await read(),before);
    await page.click('#variants button:last-child');
    assert.equal(await read(),after);
  }
});

test('checker detects between-step collisions, out-of-bounds labels, width limits and invalid timing',async()=>{
  const program = `
import sys
sys.path.insert(0,sys.argv[1])
from stemviz import Animation, Text
a=Animation("test","topic","synthetic")
for x in (100,900):
    a.step("move","",ms=1000,tween=800 if x==900 else 0).add(
        Text("a",x,50,"a"),Text("b",1000-x,50,"b"),Text("c",0,180,"outside",limit=1))
a.save(sys.argv[2])`;
  execFileSync(python,['-I','-c',program,skill,file('collision')]);
  const bad = verify(file('collision'));
  assert.equal(bad.status,1,bad.stderr);
  const {issues}=JSON.parse(bad.stdout);
  assert.deepEqual(new Set(issues.map(i=>i.type)),new Set(['bounds','label-width','text-overlap']));
  assert.equal(issues.find(i=>i.type==='text-overlap').ms,1400);
  const source=readFileSync(file('collision'),'utf8');
  writeFileSync(file('timing'),source.replace('"tween":800','"tween":1000'));
  const timing=verify(file('timing'));
  assert.equal(timing.status,1);
  assert.match(timing.stderr,/Invalid timing/);
  writeFileSync(file('unsafe'),source+'<script>alert(1)</script>');
  assert.match(verify(file('unsafe')).stderr,/unmodified/);
});

test('data cannot close the JSON block or inject active markup',async t=>{
  const story=JSON.parse(readFileSync(path.join(skill,'examples/explanation.json')));
  story.title='</script><script>window.injected=1</script>';
  story.scenes[0].nodes[0].label='<img src=x onerror=alert(1)>';
  writeFileSync(file('escape'),(await renderHtml(story)).document);
  const page=await open(t,'escape');
  assert.equal(await page.textContent('h1'),story.title);
  assert.equal(await page.evaluate(()=>window.injected),undefined);
  assert.equal(await page.locator('img').count(),0);
});

for (const name of labs) test(name+' verifies every parameter and proof offline from the exported skill',async t=>{
  const page=await open(t,name);
  const report=await page.evaluate(()=>window.stem.verify());
  assert.deepEqual(report.issues,[]);
  assert.equal(report.samples,name==='momentum'?96:101);
  const slider=page.locator('#scrub input');
  await slider.focus();
  await page.keyboard.press('End');
  assert.equal(await page.evaluate(()=>window.stem.index),report.samples-1);
  await page.click('#equation button');
  assert.equal(await page.locator('#equation button').first().getAttribute('aria-pressed'),'true');
  assert.ok(await page.locator('.dim').count()>0);
  await page.click('#theme');
  await page.click('#refs');
  assert.ok(await page.locator('#source').isVisible());
  await page.setViewportSize({width:375,height:812});
  await page.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),375);
  assert.deepEqual(await page.evaluate(()=>window.stem.verify().issues),[]);
  assert.equal(await page.evaluate(()=>window.stem.index),report.samples-1);
});

test('drag, reveal, synchronized proof slider, formula highlight, demo and reset',async t=>{
  const page=await open(t,'grpo_ruler');
  const dot=page.locator('[data-key="r1"] circle');
  const start=await dot.boundingBox(), end=await page.locator('[data-key="r4"] circle').boundingBox();
  await page.mouse.move(start.x+start.width/2,start.y+start.height/2);
  await page.mouse.down();
  await page.mouse.move(end.x+end.width/2,start.y+start.height/2,{steps:10});
  await page.mouse.up();
  assert.equal(await page.evaluate(()=>window.stem.index),100);
  assert.equal(await page.textContent('button[data-term="adv"] output'),'-0.302');
  await page.locator('summary').first().click();
  await page.locator('details input').first().fill('25');
  assert.equal(await page.locator('#scrub input').inputValue(),'25');
  assert.equal(await page.locator('[data-key="sq0"] rect').getAttribute('width'),'0');
  await page.locator('[data-key="one"]').click();
  assert.equal(await page.locator('#equation [data-term="unit"]').getAttribute('aria-pressed'),'true');
  await page.click('#demo');
  await page.waitForFunction(()=>window.stem.index>25);
  await page.click('#demo');
  assert.equal(await page.evaluate(()=>window.stem.playing),false);
  await page.getByText('复位',{exact:true}).click();
  assert.equal(await page.evaluate(()=>window.stem.index),0);
  assert.equal(await page.textContent('button[data-term="adv"] output'),'-0.577');
  assert.equal(await page.locator('.dim').count(),0);
});

test('browser checker identifies the sample and invariant even inside a valid experiment shell',()=>{
  const doc=readFileSync(file('moe_balance'),'utf8');
  const payload=doc.split('id="film">')[1].split('</script>')[0];
  const model=JSON.parse(payload);
  model.experiment.samples[43].checks['geometric fraction'][0]=.6;
  writeFileSync(file('badMath'),doc.replace(payload,()=>JSON.stringify(model)));
  const result=verify(file('badMath'));
  assert.equal(result.status,1,result.stderr);
  const {issues}=JSON.parse(result.stdout);
  assert.deepEqual(issues,[{sample:43,label:'t = 0.43',type:'invariant',item:'geometric fraction'}]);
});
