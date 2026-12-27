import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import {installPlan,parseOptions,environmentPython,acquireSetupLock} from '../scripts/setup-python.mjs';
import {runtimeHome,resolveRendererPython,environmentHelp} from '../runtime.js';
test('setup explicitly selects engines, rejects unknown options and supports dry run',()=>{assert.deepEqual(parseOptions(['--engine','all','--dry-run']),{engine:'all',dryRun:true});assert.throws(()=>parseOptions(['--sudo']));assert.throws(()=>parseOptions(['--engine','anything']));});
test('setup isolates engines and uses fixed requirements without a shell', () => {
  const home = path.resolve('cache');
  const plan = installPlan({engine:'all', home, uv:true});
  assert.equal(plan.length, 2);
  assert.equal(plan[0].envRoot, path.join(home, 'charts'));
  assert.equal(plan[1].envRoot, path.join(home, 'manim'));
  assert.deepEqual(plan[0].commands[0], ['uv', 'venv', '--python', '3.12', path.join(home, 'charts')]);
  assert.equal(path.basename(plan[1].commands[1].at(-1)), 'requirements-manim.txt');
});
test('platform paths use Windows Scripts/python.exe and Unix bin/python', () => {
  const home = path.resolve('cache');
  assert.equal(environmentPython(home, 'charts', 'win32'), path.join(home, 'charts', 'Scripts', 'python.exe'));
  assert.equal(environmentPython(home, 'charts', 'linux'), path.join(home, 'charts', 'bin', 'python'));
  assert.equal(runtimeHome({DSH_STEM_GIF_HOME:home}), home);
});
test('explicit configured interpreters override discovery',async()=>{assert.equal(await resolveRendererPython('charts',{python:'/custom/python'}),'/custom/python');assert.equal(await resolveRendererPython('manim',{manimPython:'/custom/manim'}),'/custom/manim');});
test('setup lock rejects concurrent writers and releases cleanly',async()=>{const home=await fs.mkdtemp(path.join(os.tmpdir(),'stem-lock-'));const release=await acquireSetupLock(home);try{await assert.rejects(()=>acquireSetupLock(home),/busy/);}finally{await release();}const second=await acquireSetupLock(home);await second();await fs.rmdir(home);});
test('AI environment help requires permission and no postinstall',()=>{const r=environmentHelp();assert.ok(r.steps.some(s=>s.includes('permission')));assert.ok(r.constraints.some(s=>s.includes('postinstall')));});
