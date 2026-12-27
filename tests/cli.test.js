import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import test from 'node:test';

const skillRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const cli = path.join(skillRoot, 'scripts', 'stem-visualizer.mjs');

function workspace(t) {
  const root = mkdtempSync(path.join(os.tmpdir(), 'stem-visualizer-cli-'));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  return root;
}

function run(...args) {
  return spawnSync(process.execPath, [cli, ...args], { encoding: 'utf8' });
}

test('plan and audit expose the shared authoring contracts', t => {
  const plan = run('plan', '--brief', 'Spark reduceByKey 的 shuffle');
  assert.equal(plan.status, 0, plan.stderr);
  assert.equal(JSON.parse(plan.stdout).status, 'planned');

  const root = workspace(t);
  const design = path.join(root, 'design.json');
  writeFileSync(design, JSON.stringify({ entities: [], relations: [], views: [], events: [], clips: [] }));
  const audit = run('audit', '--input', design);
  assert.equal(audit.status, 0, audit.stderr);
  assert.equal(JSON.parse(audit.stdout).status, 'reviewed');
});

test('compile writes a reviewable storyboard and validation rejects a missing source excerpt', t => {
  const root = workspace(t);
  const draft = path.join(root, 'draft.json');
  const storyboard = path.join(root, 'storyboard.json');
  writeFileSync(draft, JSON.stringify({
    language: 'mermaid',
    code: 'flowchart LR\nA[Input]\nB[Output]\nA --> B',
    title: 'Input to output',
    summary: 'The declared edge is shown.',
    durationSeconds: 5,
  }));
  const compiled = run('compile', '--input', draft, '--output', storyboard);
  assert.equal(compiled.status, 0, compiled.stderr);
  assert.equal(JSON.parse(compiled.stdout).status, 'compiled');
  const story = JSON.parse(readFileSync(storyboard, 'utf8'));
  assert.equal(story.scenes[0].layout, 'flow');
  assert.equal(run('validate', '--input', storyboard).status, 0);

  const retry = run('compile', '--input', draft, '--output', storyboard);
  assert.notEqual(retry.status, 0);
  assert.deepEqual(JSON.parse(readFileSync(storyboard, 'utf8')), story);

  story.scenes[0].evidence = ['source text that is absent'];
  writeFileSync(storyboard, JSON.stringify(story));
  const invalid = run('validate', '--input', storyboard);
  assert.notEqual(invalid.status, 0);
  assert.match(invalid.stderr, /evidence/);
});

test('render refuses a populated output directory before invoking Python', t => {
  const root = workspace(t);
  const output = path.join(root, 'output');
  const storyboard = path.join(skillRoot, 'examples', 'explanation.json');
  mkdirSync(output);
  writeFileSync(path.join(output, 'keep.txt'), 'user data');
  const result = run('render', '--input', storyboard, '--output-dir', output);
  assert.notEqual(result.status, 0);
  assert.match(result.stderr, /empty/);
  assert.equal(readFileSync(path.join(output, 'keep.txt'), 'utf8'), 'user data');
});

test('standalone skill runs outside the package without a configured DSH session', t => {
  const cwd = workspace(t);
  const result = spawnSync(process.execPath, [cli, 'validate', '--input', path.join(skillRoot, 'examples', 'spark.json')], {
    cwd, encoding: 'utf8', env: { ...process.env, DSH_STEM_GIF_HOME: cwd },
  });
  assert.equal(result.status, 0, result.stderr);
  assert.equal(JSON.parse(result.stdout).scenes, 1);
});

test('diagnosis checks only the requested engine and honors an explicit Python', t => {
  const missing = path.join(workspace(t), 'missing-interpreter');
  const result = run('doctor', '--engine', 'manim', '--manim-python', missing);
  assert.equal(result.status, 1);
  const { engines } = JSON.parse(result.stdout);
  assert.deepEqual(Object.keys(engines), ['manim']);
  assert.equal(engines.manim.python, missing);
  assert.equal(engines.manim.ready, false);
  assert.match(engines.manim.error, /ENOENT/);
});

test('render rejects a symlink destination before launching the renderer', t => {
  const root = workspace(t);
  const output = path.join(root, 'output');
  const target = path.join(root, 'target');
  mkdirSync(target);
  symlinkSync(target, output, 'junction');
  const result = run('render', '--input', path.join(skillRoot, 'examples', 'charts.json'), '--output-dir', output);
  assert.notEqual(result.status, 0);
  assert.match(result.stderr, /symlink/);
});

for (const [fixture, interpreter, flag] of [
  ['charts', process.env.GIF_CREATOR_TEST_PYTHON, '--python'],
  ['spark', process.env.GIF_CREATOR_MANIM_PYTHON, '--manim-python'],
]) {
  test(`standalone CLI renders ${fixture} in an unrelated workspace`, { skip: !interpreter }, t => {
    const cwd = workspace(t);
    const input = path.join(skillRoot, 'examples', fixture + '.json');
    const output = path.join(cwd, 'new output');
    const result = spawnSync(process.execPath, [cli, 'render', '--input', input, '--output-dir', output, '--format', 'gif', flag, interpreter], {
      cwd, encoding: 'utf8',
    });
    assert.equal(result.status, 0, result.stderr);
    const { animation, overview, metrics } = JSON.parse(result.stdout);
    assert.equal(readFileSync(animation).subarray(0, 6).toString(), 'GIF89a');
    assert.equal(readFileSync(overview).subarray(0, 8).toString('hex'), '89504e470d0a1a0a');
    const { scenes } = JSON.parse(readFileSync(input, 'utf8'));
    assert.equal(metrics.durationMs, scenes.reduce((ms, scene) => ms + 1000 * scene.durationSeconds, 0));
    assert.equal(metrics.loop, 0);
    if (fixture === 'spark') {
      assert.deepEqual(metrics.totals, { spark: 2, data: 2, ai: 1 });
      assert.equal(metrics.finalHoldMs, 2000);
    }
  });
}

test('export creates a standalone skill, leaves existing copies intact and supports aliased paths', t => {
  const cwd = workspace(t);
  const parent = path.join(cwd, 'project', '.agents', 'skills');
  const skill = path.join(parent, 'stem-visualizer');
  const exporter = path.join(skillRoot, 'scripts', 'export-skill.mjs');
  function invoke(...args) {
    return spawnSync(process.execPath, args, { cwd, encoding: 'utf8' });
  }
  const exported = invoke(exporter, parent);
  assert.equal(exported.status, 0, exported.stderr);
  assert.equal(JSON.parse(readFileSync(path.join(skill, 'package.json'), 'utf8')).dsh, undefined);
  assert.throws(() => readFileSync(path.join(skill, 'cordis.patch.yml')), { code: 'ENOENT' });
  const markdown = readFileSync(path.join(skill, 'SKILL.md'), 'utf8');
  for (const [, reference] of markdown.matchAll(/\]\(([^)]+)\)/g)) {
    assert.ok(readFileSync(path.join(skill, reference)).length > 0);
  }
  const alias = path.join(cwd, 'skill alias');
  symlinkSync(skill, alias, 'junction');
  const validation = invoke(path.join(alias, 'scripts', 'stem-visualizer.mjs'), 'validate', '--input', path.join(alias, 'examples', 'charts.json'));
  assert.equal(validation.status, 0, validation.stderr);
  const preview = invoke(path.join(alias, 'scripts', 'setup-python.mjs'), '--engine', 'charts', '--dry-run');
  assert.equal(preview.status, 0, preview.stderr);
  assert.equal(JSON.parse(preview.stdout).dryRun, true);

  writeFileSync(path.join(skill, 'SKILL.md'), 'local edits');
  assert.notEqual(invoke(exporter, parent).status, 0);
  assert.equal(readFileSync(path.join(skill, 'SKILL.md'), 'utf8'), 'local edits');
});

test('doctor distinguishes a missing font from broken imports', { skip: !process.env.GIF_CREATOR_TEST_PYTHON }, t => {
  const missingFont = path.join(workspace(t), 'missing-font.ttf');
  const result = spawnSync(process.execPath, [cli, 'doctor', '--engine', 'charts'], {
    encoding: 'utf8',
    env: { ...process.env, STEM_GIF_PYTHON: process.env.GIF_CREATOR_TEST_PYTHON, GIF_CREATOR_FONT: missingFont },
  });
  assert.equal(result.status, 1);
  const { charts } = JSON.parse(result.stdout).engines;
  assert.equal(charts.importsPassed, true);
  assert.equal(charts.ready, false);
  assert.match(charts.error, /GIF_CREATOR_FONT/);
});
