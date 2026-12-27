import { spawnSync } from 'node:child_process';
import { realpathSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { runtimeHome, resolveRendererPython } from '../runtime.js';

async function probe(engine, config) {
  let python;
  try {
    python = await resolveRendererPython(engine, config);
    const script = engine === 'manim' ? 'manim_backend.py' : 'render.py';
    const renderer = fileURLToPath(new URL('../renderer/' + script, import.meta.url));
    const result = spawnSync(python, ['-I', renderer, '--doctor'], {
      encoding: 'utf8', timeout: 30000, maxBuffer: 65536, env: { ...process.env, MPLBACKEND: 'Agg' },
    });
    if (result.error) throw result.error;
    if (result.status !== 0) throw new Error(result.stderr.trim().slice(-1000) || 'Renderer check failed');
    const { version, font, error } = JSON.parse(result.stdout);
    return { python, importsPassed: true, ready: Boolean(version && font), version, font, error };
  } catch (error) {
    return { python, importsPassed: false, ready: false, error: error.message };
  }
}

export async function diagnose(engine, config) {
  if (!['charts', 'manim', 'all'].includes(engine)) throw new Error('--engine must be charts, manim or all.');
  const report = { platform: process.platform, architecture: process.arch, home: runtimeHome(), engines: {}, prerequisites: {} };
  for (const command of ['uv', 'python3', 'pkg-config', 'ffmpeg']) {
    const result = spawnSync(command, [command === 'ffmpeg' ? '-version' : '--version'], { timeout: 5000, stdio: 'ignore' });
    report.prerequisites[command] = result.status === 0;
  }
  for (const name of engine === 'all' ? ['charts', 'manim'] : [engine]) {
    report.engines[name] = await probe(name, config);
    if (!report.engines[name].ready) process.exitCode = 1;
  }
  console.log(JSON.stringify(report, null, 2));
}

if (process.argv[1] && realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)) {
  await diagnose('all', {});
}
