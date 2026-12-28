// Rebuild the README GIFs from the same offline players readers can explore.
import { execFileSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { chromium } from 'playwright-core';

const root = fileURLToPath(new URL('../', import.meta.url));
const options = process.env.STEM_BROWSER ? { executablePath: process.env.STEM_BROWSER } :
  { channel: existsSync('/Applications/Microsoft Edge.app') ? 'msedge' : 'chrome' };
const browser = await chromium.launch(options);
const temp = await mkdtemp(path.join(tmpdir(), 'stem-previews-'));
const fps = 12.5;
const frames = (count, f) => Array.from({ length: count }, (_, i) => f(i / count));
const hold = (value, count) => Array(count).fill(value);

// Ease into each endpoint and pause there before reversing the parameter.
function sweep(low, high) {
  const forward = frames(40, t => Math.round(low + (high - low) * (1 - Math.cos(Math.PI * t)) / 2));
  return [...hold(low, 10), ...forward, ...hold(high, 10), ...forward.reverse()];
}

async function capture(name, args, positions) {
  const html = path.join(temp, name + '.html');
  execFileSync(process.env.STEM_TEST_PYTHON || 'python3', ['-I', ...args, html], { cwd: root });
  const page = await browser.newPage({ offline: true, viewport: { width: 1280, height: 800 } });
  await page.goto(pathToFileURL(html).href + '#paused');
  const { issues } = await page.evaluate(() => window.stem.verify());
  if (issues.length) throw Error(JSON.stringify(issues));

  // Crop the actual SVG at its native dimensions. Omit controls that cannot work in a GIF.
  const clip = await page.evaluate(() => {
    if (document.documentElement.dataset.theme !== 'light') throw Error('README examples must use the default light theme');
    const svg = document.querySelector('#canvas');
    const { width, height } = svg.viewBox.baseVal;
    Object.assign(svg.style, { position: 'fixed', top: 0, left: 0, zIndex: 10,
      width: width + 'px', height: height + 'px', background: 'var(--paper)' });
    return { x: 0, y: 0, width, height };
  });
  const cache = new Map();
  for (const [index, position] of positions.entries()) {
    if (!cache.has(position)) {
      await page.evaluate(p => {
        if (window.stem.select) window.stem.select(p);
        else window.stem.seek(p);
      }, position);
      cache.set(position, await page.screenshot({ clip }));
    }
    await writeFile(path.join(temp, name + '-' + index + '.png'), cache.get(position));
  }
  await page.close();
  const gif = path.join(root, 'docs/assets', name + '.gif');
  execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-framerate', String(fps),
    '-i', name + '-%d.png', '-filter_complex',
    'split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=none', '-loop', '0', gif], { cwd: temp });
  console.log(gif);
}

try {
  await capture('attention', ['examples/math_gallery.py', 'attention'], sweep(14, 86));
  // Compress holds between the five steps, retaining the full dispatch transition.
  const routing = [...hold(0, 12), ...hold(3000, 14), ...hold(5400, 16),
    ...frames(18, t => Math.round(7200 + 1100 * t)), ...hold(8400, 13), ...hold(10500, 27)];
  await capture('moe', ['examples/moe.py'], routing);
  await capture('waves', ['examples/waves.py'], sweep(0, 100));
} finally {
  await browser.close();
  await rm(temp, { recursive: true, force: true });
}
