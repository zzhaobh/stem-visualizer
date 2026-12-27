import { spawnSync } from 'node:child_process';
import { lstat, mkdir, readFile, readdir, realpath, stat, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { htmlPlan, renderHtml } from '../renderer/html.mjs';
import { diagnose } from './doctor.mjs';
import { resolveRendererPython } from '../runtime.js';
import { auditDesign } from '../authoring.js';
import { compileDsl, planDsl } from '../dsl.js';
import { validateStoryboard } from '../schema.js';

const skillRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const usage = `Usage:
  node scripts/stem-visualizer.mjs plan --brief TEXT
  node scripts/stem-visualizer.mjs audit --input DESIGN.json
  node scripts/stem-visualizer.mjs compile --input DRAFT.json [--output STORYBOARD.json]
  node scripts/stem-visualizer.mjs validate --input STORYBOARD.json
  node scripts/stem-visualizer.mjs doctor [--engine charts|manim|all] [--python PYTHON] [--manim-python PYTHON]
  node scripts/stem-visualizer.mjs render --input STORYBOARD.json --output-dir ABSOLUTE_DIR
      [--format html|gif] [--theme light|dark]
      [--python PYTHON] [--manim-python PYTHON]
      [--engine matplotlib|celluloid]

Default: self-contained animation.html. GIF-specific options imply --format gif.
For GIF use --python for charts and diagrams, --manim-python for Spark.
Interpreter priority: flags, STEM_GIF_PYTHON / STEM_GIF_MANIM_PYTHON, setup-python.mjs cache.
Outputs are JSON on stdout. render requires a new or empty output directory.`;

function options(args) {
  const parsed = {};
  for (let index = 0; index < args.length; index += 2) {
    const key = args[index];
    const value = args[index + 1];
    if (!key?.startsWith('--') || !value || value.startsWith('--')) {
      throw new Error(`Invalid option ${key ?? '(missing)'}; run --help.`);
    }
    if (Object.hasOwn(parsed, key)) throw new Error(`Duplicate option ${key}.`);
    parsed[key] = value;
  }
  return parsed;
}

function checkOptions(parsed, allowed, required = []) {
  for (const key of Object.keys(parsed)) {
    if (!allowed.includes(key)) throw new Error(`Unknown option ${key}; allowed: ${allowed.join(', ')}.`);
  }
  for (const key of required) {
    if (!parsed[key]) throw new Error(`Missing ${key}; run --help.`);
  }
}

async function readJson(file) {
  const info = await stat(file);
  if (!info.isFile() || info.size > 256 * 1024) throw new Error(`Expected a JSON file up to 256 KiB: ${file}`);
  return JSON.parse(await readFile(file, 'utf8'));
}

async function outputDirectory(value) {
  if (!path.isAbsolute(value) || value.includes('\0') || value.split(/[\\/]/).includes('..')) {
    throw new Error('--output-dir must be an absolute path without parent traversal.');
  }
  value = path.normalize(value);
  const parent = await realpath(path.dirname(value));
  const directory = path.join(parent, path.basename(value));
  if (directory === parent) throw new Error('--output-dir must not be a filesystem root.');
  const existing = await lstat(directory).catch(error => {
    if (error.code === 'ENOENT') return null;
    throw error;
  });
  if (existing) {
    if (existing.isSymbolicLink() || !existing.isDirectory()) {
      throw new Error('--output-dir must be a real directory, not a symlink or file.');
    }
    if ((await readdir(directory)).length) throw new Error('--output-dir must be empty.');
  }
  return { directory, create: !existing };
}

function pythonCommand(executable, script, payload) {
  const command = /[\\/]/.test(executable) ? path.resolve(executable) : executable;
  const result = spawnSync(command, ['-I', script], {
    cwd: payload.outputDir,
    input: JSON.stringify(payload),
    encoding: 'utf8',
    timeout: 180000,
    maxBuffer: 64 * 1024,
    env: { ...process.env, MPLBACKEND: 'Agg', PYTHONPATH: '', PYTHONHOME: '' },
  });
  if (result.error) throw new Error(`Python renderer failed: ${result.error.message}`);
  if (result.status !== 0) throw new Error(`Python renderer exited ${result.status}: ${result.stderr.trim()}`);
}

function interpreters(parsed) {
  return {
    python: parsed['--python'] ?? process.env.STEM_GIF_PYTHON,
    manimPython: parsed['--manim-python'] ?? process.env.STEM_GIF_MANIM_PYTHON,
  };
}

async function main() {
  const [action, ...args] = process.argv.slice(2);
  if (!action || action === '--help' || action === 'help') {
    console.log(usage);
    return;
  }
  const parsed = options(args);
  if (action === 'plan') {
    checkOptions(parsed, ['--brief'], ['--brief']);
    const plan = htmlPlan(planDsl(parsed['--brief']),parsed['--brief']);
    console.log(JSON.stringify(plan, null, 2));
    return;
  }
  if (action === 'audit') {
    checkOptions(parsed, ['--input'], ['--input']);
    console.log(JSON.stringify(auditDesign(await readJson(parsed['--input'])), null, 2));
    return;
  }
  if (action === 'compile') {
    checkOptions(parsed, ['--input', '--output'], ['--input']);
    const result = compileDsl(await readJson(parsed['--input']));
    if (parsed['--output']) {
      await writeFile(parsed['--output'], `${JSON.stringify(result.storyboard, null, 2)}\n`, { flag: 'wx' });
      console.log(JSON.stringify({ status: 'compiled', output: path.resolve(parsed['--output']), warnings: result.warnings, capabilities: result.capabilities }, null, 2));
    } else {
      console.log(JSON.stringify({ status: 'compiled', ...result }, null, 2));
    }
    return;
  }
  if (action === 'validate') {
    checkOptions(parsed, ['--input'], ['--input']);
    const story = validateStoryboard(await readJson(parsed['--input']));
    console.log(JSON.stringify({ status: 'valid', title: story.title, scenes: story.scenes.length }, null, 2));
    return;
  }
  if (action === 'doctor') {
    checkOptions(parsed, ['--engine', '--python', '--manim-python']);
    await diagnose(parsed['--engine'] ?? 'all', interpreters(parsed));
    return;
  }
  if (action === 'render') {
    checkOptions(parsed, ['--input', '--output-dir', '--python', '--manim-python', '--theme', '--engine', '--format'], ['--input', '--output-dir']);
    const story = validateStoryboard(await readJson(parsed['--input']));
    const theme = parsed['--theme'] ?? 'light';
    if (!['light', 'dark'].includes(theme)) throw new Error('--theme must be light or dark.');
    const gifOptions = ['--python','--manim-python','--engine'].some(key=>key in parsed);
    const format = parsed['--format'] ?? (gifOptions ? 'gif' : 'html');
    if (!['gif','html'].includes(format)) throw new Error('--format must be html or gif.');
    if (format === 'html') {
      if (gifOptions) throw new Error('Interpreter and engine flags apply to --format gif only.');
      const { document, metrics } = await renderHtml(story, theme);
      const { directory, create } = await outputDirectory(parsed['--output-dir']);
      if (create) await mkdir(directory);
      const animation = path.join(directory, 'animation.html');
      await writeFile(animation, document, { flag: 'wx' });
      console.log(JSON.stringify({ status: 'rendered', format, outputDir: directory, animation, metrics }, null, 2));
      return;
    }
    const technical = story.scenes.some(scene => scene.layout === 'technical');
    const engine = parsed['--engine'] ?? 'matplotlib';
    if (!['matplotlib', 'celluloid'].includes(engine)) throw new Error('--engine must be matplotlib or celluloid.');
    if (technical && parsed['--engine']) throw new Error('--engine applies only to diagram and chart storyboards.');
    const { directory, create } = await outputDirectory(parsed['--output-dir']);
    const executable = await resolveRendererPython(technical ? 'manim' : 'charts', interpreters(parsed));
    const script = path.join(skillRoot, 'renderer', technical ? 'manim_backend.py' : 'render.py');
    if (create) await mkdir(directory);
    pythonCommand(executable, script, technical
      ? { storyboard: story, outputDir: directory, theme }
      : { storyboard: story, outputDir: directory, theme, animationEngine: engine });
    const metrics = await readJson(path.join(directory, 'metrics.json'));
    const animation = path.join(directory, 'animation.gif');
    const overview = path.join(directory, 'overview.png');
    console.log(JSON.stringify({ status: 'rendered', outputDir: directory, animation, overview, metrics }, null, 2));
    return;
  }
  throw new Error(`Unknown action ${action}; run --help.`);
}

main().catch(error => {
  console.error(`stem-visualizer: ${error.message}`);
  process.exitCode = 1;
});
