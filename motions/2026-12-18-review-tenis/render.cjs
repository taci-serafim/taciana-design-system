// Render da peça: quadros com Playwright + narração original dela com ffmpeg.
// Uso: node render.cjs            (precisa de playwright e ffmpeg)
//      node render.cjs capa       (só a capa)
const { chromium } = require('playwright');
const { execFileSync } = require('node:child_process');
const fs = require('node:fs'), path = require('node:path'), os = require('node:os');

const D = __dirname, R = path.join(D, 'renders');
const FPS = 30, W = 1080, H = 1920;
const AUDIO = path.join(D, 'assets', 'narracao.m4a');   // voz natural, sem tratamento
const FIM = 1.4;                                        // segura o CTA depois da última fala
const dur = parseFloat(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', AUDIO]).toString());
const TOTAL = Math.ceil((dur + FIM) * FPS);
fs.mkdirSync(R, { recursive: true });

async function abrir(browser) {
  const p = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await p.addInitScript(() => { window.__RENDER__ = true; });
  await p.goto('file://' + path.join(D, 'index.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.evaluate(() => Promise.all([...document.images].map(i => i.complete || new Promise(r => i.onload = r))));
  return p;
}

(async () => {
  const browser = await chromium.launch();
  const p0 = await abrir(browser);
  await p0.evaluate(() => setCapa());
  await p0.screenshot({ path: path.join(R, 'review-tenis-9x16-capa.png') });
  await p0.close();
  if (process.argv[2] === 'capa') { await browser.close(); return console.log('capa ok'); }

  const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'tenis-'));
  const WORKERS = 4;
  await Promise.all([...Array(WORKERS)].map(async (_, w) => {
    const p = await abrir(browser);
    for (let f = w; f < TOTAL; f += WORKERS) {
      await p.evaluate(t => setTime(t), f / FPS);
      await p.screenshot({ path: path.join(TMP, String(f).padStart(5, '0') + '.png') });
      if (w === 0 && f % 300 === 0) console.log('quadro', f, '/', TOTAL);
    }
    await p.close();
  }));
  await browser.close();

  const out = path.join(R, 'review-tenis-9x16.mp4');
  execFileSync('ffmpeg', ['-y', '-v', 'error', '-framerate', String(FPS), '-i', path.join(TMP, '%05d.png'), '-i', AUDIO,
    '-filter_complex', '[1:a]apad,aformat=channel_layouts=stereo[a]', '-map', '0:v', '-map', '[a]',
    '-t', String(TOTAL / FPS), '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
    '-r', String(FPS), '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out], { stdio: 'inherit' });
  fs.rmSync(TMP, { recursive: true, force: true });
  console.log('ok', out);
})();
