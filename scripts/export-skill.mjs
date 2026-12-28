// Export just the standalone runtime. Never register a plugin or replace an existing skill.
import { constants } from 'node:fs';
import { copyFile, mkdir, writeFile } from 'node:fs/promises';
import path from 'node:path';

const files = [
  'LICENSE', 'runtime.js', 'authoring.js', 'dsl.js', 'schema.js',
  'scripts/stem-visualizer.mjs', 'scripts/stem-gif.mjs', 'scripts/doctor.mjs', 'scripts/setup-python.mjs',
  'renderer/html.mjs', 'stemviz/__init__.py', 'stemviz/player.html', 'stemviz/palette.json', 'scripts/verify-html.mjs',
  'stemviz/mathviz.py', 'examples/grpo_ruler.py', 'examples/moe_balance.py',
  'examples/math_gallery.py', 'examples/waves.py', 'docs/math-intuition.md',
  'examples/grpo.py', 'examples/fsdp.py', 'examples/moe.py', 'docs/html-authoring.md',
  'renderer/render.py', 'renderer/manim_backend.py',
  'renderer/requirements.txt', 'renderer/requirements-manim.txt',
  'docs/environment.md', 'docs/dsl-contract.md', 'docs/manim-authoring.md', 'docs/visual-vocabulary.md',
  'examples/charts.json', 'examples/explanation.json', 'examples/spark.json',
  'SKILL.md', // Publish the discovery entry only after all its resources exist.
];

async function exportSkill(parent) {
  const destination = path.resolve(parent, 'stem-visualizer');
  await mkdir(parent, { recursive: true });
  await mkdir(destination);
  // The repository manifest also declares the optional DSH adapter and dev dependencies.
  await writeFile(path.join(destination, 'package.json'), '{"private":true,"type":"module"}\n', { flag: 'wx' });
  for (const file of files) {
    const target = path.join(destination, file);
    await mkdir(path.dirname(target), { recursive: true });
    await copyFile(new URL('../' + file, import.meta.url), target, constants.COPYFILE_EXCL);
  }
  console.log(destination);
}

const [parent, ...extra] = process.argv.slice(2);
if (!parent || parent.startsWith('-') || extra.length) {
  console.error('Usage: node scripts/export-skill.mjs SKILLS_DIRECTORY');
  if (parent !== '--help') process.exitCode = 1;
} else {
  await exportSkill(parent).catch(error => {
    console.error(error.message);
    process.exitCode = 1;
  });
}
