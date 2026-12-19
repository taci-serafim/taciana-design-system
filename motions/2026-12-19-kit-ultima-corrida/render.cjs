// Render do vídeo do kit da última corrida.
// 1) python3 monta_base.py <pasta_dos_videos> <pasta_de_trabalho>   (cortes, B-roll, legendas)
// 2) node render.cjs <pasta_de_trabalho>          (camada de motion + composição final + capa)
//    node render.cjs <pasta_de_trabalho> capa     (só a capa)
const { chromium } = require('playwright');
const { execFileSync } = require('node:child_process');
const fs = require('node:fs'), path = require('node:path'), os = require('node:os');

const D = __dirname, R = path.join(D, 'renders'), WORK = process.argv[2];
const TL = JSON.parse(fs.readFileSync(path.join(D, 'timeline.json'), 'utf8'));
const LEG = JSON.parse(fs.readFileSync(path.join(D, 'legendas.json'), 'utf8'));
const FPS = TL.fps, TOTAL = Math.round(TL.total * FPS);
const PIP = { x: 52, y: 252, d: 440, crop: '760:760:160:150' };   // rosto dela dentro do aro do index.html
const SELFIE = { x: 330, y: 270, atraso: 0.5 };                     // janela da polaroid no cartão final
fs.mkdirSync(R, { recursive: true });

async function abrir(browser) {
  const p = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.join(D, 'index.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.evaluate(() => Promise.all([...document.images].map(i => i.complete || new Promise(r => i.onload = r))));
  const info = await p.evaluate(([tl, leg]) => monta(tl, leg), [TL, LEG]);
  return [p, info];
}

(async () => {
  const browser = await chromium.launch();
  const [p0, info] = await abrir(browser);
  await p0.evaluate(() => setCapa());
  await p0.screenshot({ path: path.join(R, 'kit-ultima-corrida-9x16-capa.png') });
  await p0.close();
  if (process.argv[3] === 'capa') { await browser.close(); return console.log('capa ok'); }

  // QUADROS=/pasta guarda os quadros; se a pasta já tiver todos, só refaz a composição
  const Q = process.env.QUADROS;
  const TMP = Q || fs.mkdtempSync(path.join(os.tmpdir(), 'kit-'));
  fs.mkdirSync(TMP, { recursive: true });
  const WORKERS = 4;
  if (fs.readdirSync(TMP).length < TOTAL) await Promise.all([...Array(WORKERS)].map(async (_, w) => {
    const [p] = await abrir(browser);
    for (let f = w; f < TOTAL; f += WORKERS) {
      await p.evaluate(t => setTime(t), f / FPS);
      await p.screenshot({ path: path.join(TMP, String(f).padStart(5, '0') + '.png'), omitBackground: true });
      if (w === 0 && f % 300 === 0) console.log('quadro', f, '/', TOTAL);
    }
    await p.close();
  }));
  await browser.close();

  const A = TL.cenas.ano, P = TL.cenas.porque, F = info.final + SELFIE.atraso;
  const fc = [
    `[0:v]split[bg][f]`,
    `[f]crop=${PIP.crop},scale=${PIP.d}:${PIP.d},format=yuva420p[fc]`,
    `color=c=black:s=${PIP.d}x${PIP.d}:r=${FPS}:d=${TOTAL / FPS},format=gray,geq=lum='if(lte(hypot(X-${PIP.d / 2},Y-${PIP.d / 2}),${PIP.d / 2 - 1}),255,0)'[m]`,
    `[fc][m]alphamerge[pip]`,
    `[1:v]setpts=PTS-STARTPTS+${A.broll_ini}/TB[b1]`,
    `[2:v]setpts=PTS-STARTPTS+${P.broll_ini}/TB[b2]`,
    `[4:v]tpad=start_duration=${F}:color=black[sf]`,
    `[bg][b1]overlay=eof_action=pass:enable='between(t,${A.broll_ini},${A.broll_fim})'[v1]`,
    `[v1][b2]overlay=eof_action=pass:enable='between(t,${P.broll_ini},${P.broll_fim})'[v2]`,
    `[v2][pip]overlay=${PIP.x}:${PIP.y}:shortest=1:enable='between(t,${A.broll_ini},${A.broll_fim})+between(t,${P.broll_ini},${P.broll_fim})'[v3]`,
    `[v3][3:v]overlay=0:0[v4]`,
    `[v4][sf]overlay=${SELFIE.x}:${SELFIE.y}:eof_action=repeat:enable='gte(t,${F})'[v]`,
  ].join(';');
  const out = path.join(R, 'kit-ultima-corrida-9x16.mp4');
  // áudio normalizado para -14 LUFS numa passada separada (loudnorm dentro do grafo encurtava o vídeo)
  const audio = path.join(TMP, 'audio.wav');
  execFileSync('ffmpeg', ['-y', '-v', 'error', '-i', path.join(WORK, 'base.mov'), '-vn',
    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000', '-ac', '2', audio], { stdio: 'inherit' });
  execFileSync('ffmpeg', ['-y', '-v', 'error',
    '-i', path.join(WORK, 'base.mov'), '-i', path.join(WORK, 'broll_ano.mov'), '-i', path.join(WORK, 'broll_porque.mov'),
    '-framerate', String(FPS), '-i', path.join(TMP, '%05d.png'), '-i', path.join(WORK, 'selfie.mov'), '-i', audio,
    '-filter_complex', fc, '-map', '[v]', '-map', '5:a', '-t', String(TOTAL / FPS),
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', String(FPS),
    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], { stdio: 'inherit' });
  if (!Q) fs.rmSync(TMP, { recursive: true, force: true });
  console.log('ok', out);
})();
