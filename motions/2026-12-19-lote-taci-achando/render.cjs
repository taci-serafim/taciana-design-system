// Renderiza o lote inteiro: motion em MP4 e estáticos em PNG.
// Uso: node render.cjs [motion|estaticos]   (precisa de Playwright e ffmpeg)
const { chromium } = require('playwright');
const { spawn } = require('node:child_process');
const { pathToFileURL } = require('node:url');
const path = require('node:path');
const fs = require('node:fs');

const here = __dirname;
const renders = path.join(here, 'renders');
fs.mkdirSync(renders, { recursive: true });
const url = f => pathToFileURL(path.join(here, f)).href;
const so = process.argv[2];

async function motion(browser) {
  const FPS = 30, DUR = 6, W = 1080, H = 1920;
  const out = path.join(renders, 'bom-dia-taci-9x16.mp4');
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await page.addInitScript(() => { window.__RENDER__ = true; });
  await page.goto(url('bom-dia-taci-9x16.html'), { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-preset', 'slow',
    '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = 0; f < FPS * DUR; f++) {
    await page.evaluate(t => window.render(t), f / FPS);
    const buf = await page.screenshot({ type: 'png' });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  // Capa: quadro final
  await page.evaluate(() => window.render(5.0));
  await page.screenshot({ path: path.join(renders, 'bom-dia-taci-9x16-capa.png') });
  await page.close();
  console.log('ok:', out);
}

async function estaticos(browser) {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  for (let s = 1; s <= 6; s++) {
    await page.goto(url('carta-pra-mim-4x5.html') + '?s=' + s, { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    const f = path.join(renders, `carta-pra-mim-4x5-${String(s).padStart(2, '0')}.png`);
    await page.screenshot({ path: f });
    console.log('ok:', f);
  }
  await page.goto(url('um-numero-do-meu-ano-4x5.html'), { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  const f = path.join(renders, 'um-numero-do-meu-ano-4x5.png');
  await page.screenshot({ path: f });
  console.log('ok:', f);
  await page.close();
}

(async () => {
  const browser = await chromium.launch();
  if (so !== 'estaticos') await motion(browser);
  if (so !== 'motion') await estaticos(browser);
  await browser.close();
})();
