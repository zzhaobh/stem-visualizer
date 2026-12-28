// Check a generated figure with an isolated browser profile and the local player.
import { spawnSync } from 'node:child_process';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { playerTemplate } from '../renderer/html.mjs';

function browser() {
  if (process.env.STEM_BROWSER) return process.env.STEM_BROWSER;
  const paths = [
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    '/usr/bin/chromium', '/usr/bin/chromium-browser', '/usr/bin/google-chrome', '/usr/bin/microsoft-edge',
  ];
  for (const base of [process.env.ProgramFiles, process.env['ProgramFiles(x86)'], process.env.LOCALAPPDATA]) {
    if (base) paths.push(path.join(base, 'Google/Chrome/Application/chrome.exe'), path.join(base, 'Microsoft/Edge/Application/msedge.exe'));
  }
  const found = paths.find(existsSync);
  if (!found) throw Error('Set STEM_BROWSER to the absolute executable path of Chrome, Chromium or Edge.');
  return found;
}

async function check(file) {
  const executable = browser();
  const template = await playerTemplate();
  const document = await readFile(file,'utf8');
  const marker = '<script type="application/json" id="film">';
  const cut = template.indexOf(marker)+marker.length;
  const end = document.length-(template.length-cut);
  const data = document.slice(cut,end);
  // Refuse edited shells or end tags in the JSON. Never open arbitrary input HTML.
  if (!document.startsWith(template.slice(0,cut)) || !document.endsWith(template.slice(cut)) || data.includes('<')) {
    throw Error('Expected an unmodified HTML player from this version of the skill.');
  }
  JSON.parse(data);
  const root = await mkdtemp(path.join(os.tmpdir(),'stem-verify-'));
  try {
    const page = path.join(root,'check.html');
    await writeFile(page,document);
    const result = spawnSync(executable, ['--headless','--disable-background-networking','--disable-extensions',
      '--no-first-run','--no-default-browser-check','--user-data-dir='+path.join(root,'profile'),
      '--dump-dom',pathToFileURL(page).href+'#verify'], {encoding:'utf8',timeout:60000,maxBuffer:8*1024*1024});
    if (result.error) throw result.error;
    const report = result.stdout.match(/<pre id="report">([^<]*)<\/pre>/);
    const decode = s=>s.replaceAll('&lt;','<').replaceAll('&gt;','>').replaceAll('&amp;','&');
    if (result.status!==0 || !report) {
      const error = result.stdout.match(/<div id="issues" role="alert">([^<]+)<\/div>/);
      throw Error(error ? decode(error[1]) : 'No browser report: '+result.stderr.slice(-500));
    }
    const {samples,issues} = JSON.parse(decode(report[1]));
    if (!samples || !Array.isArray(issues)) throw Error('Invalid browser report');
    console.log(JSON.stringify({file,samples,issues},null,2));
    if (issues.length) process.exitCode = 1;
  } finally {
    await rm(root,{recursive:true,force:true,maxRetries:3});
  }
}

const inputs = process.argv.slice(2);
if (!inputs.length) {
  console.error('Usage: node scripts/verify-html.mjs FILE.html [...]');
  process.exitCode = 1;
}
for (const file of inputs) {
  try { await check(file); }
  catch (error) {
    console.error(JSON.stringify({file,error:error.message}));
    process.exitCode = 1;
  }
}
