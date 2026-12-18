// Render da peça: camada de motion (Playwright, PNG transparente) + vídeo original (ffmpeg).
// Uso: node render.js "/caminho/do/video.mp4" [saida.mp4]
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path'), os = require('os');

const D = __dirname;
const VIDEO = process.argv[2];
const SAIDA = process.argv[3] || path.join(D, 'taci-achando-video-9x16.mp4');
const FPS = 25;                      // mesmo fps do vídeo original, legenda cola na fala
const ABERTURA = 1.8, ENCERRAMENTO = 2.0;
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'taci-'));

const dur = parseFloat(execFileSync('ffprobe', ['-v','error','-show_entries','format=duration','-of','csv=p=0', VIDEO]).toString());
const cenas = [['abertura', ABERTURA], ['video', dur], ['encerramento', ENCERRAMENTO]];

async function renderCena(browser, cena, segundos, workers = 4) {
  const dir = path.join(TMP, cena); fs.mkdirSync(dir);
  const total = Math.round(segundos * FPS);
  const legendas = fs.readFileSync(path.join(D, 'legendas.json'), 'utf8');
  const enfase = fs.readFileSync(path.join(D, 'enfase.json'), 'utf8');
  await Promise.all([...Array(workers)].map(async (_, w) => {
    const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
    await page.goto('file://' + path.join(D, 'index.html'));
    await page.evaluate(([l, e]) => { setLegendas(JSON.parse(l)); setEnfase(JSON.parse(e)); }, [legendas, enfase]);
    await page.evaluate(() => document.fonts.ready);
    for (let f = w; f < total; f += workers) {
      await page.evaluate(([t, c]) => setTime(t, c), [f / FPS, cena]);
      await page.screenshot({ path: path.join(dir, String(f).padStart(5, '0') + '.png'), omitBackground: true });
    }
    await page.close();
  }));
  console.log(cena, total, 'quadros');
  return dir;
}

(async () => {
  const browser = await chromium.launch();
  const dirs = {};
  for (const [c, s] of cenas) dirs[c] = await renderCena(browser, c, s);
  await browser.close();

  // 1) quadros congelados para abertura (primeiro quadro) e encerramento (último quadro)
  const ff = (...a) => execFileSync('ffmpeg', ['-y', '-v', 'error', ...a], { stdio: 'inherit' });
  const q0 = path.join(TMP, 'primeiro.png'), q1 = path.join(TMP, 'ultimo.png');
  ff('-i', VIDEO, '-frames:v', '1', q0);
  ff('-sseof', '-0.2', '-i', VIDEO, '-update', '1', q1);

  // 2) três trechos com o mesmo codec, depois junta sem recodificar
  const enc = ['-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
               '-r', String(FPS), '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2'];
  const seq = d => ['-framerate', String(FPS), '-i', path.join(d, '%05d.png')];
  const silencio = s => ['-f', 'lavfi', '-t', String(s), '-i', 'anullsrc=r=48000:cl=stereo'];
  const partes = ['p0.mp4', 'p1.mp4', 'p2.mp4'].map(p => path.join(TMP, p));
  ff('-loop', '1', '-framerate', String(FPS), '-t', String(ABERTURA), '-i', q0, ...seq(dirs.abertura), ...silencio(ABERTURA),
     '-filter_complex', '[0:v][1:v]overlay=0:0:shortest=1[v]', '-map', '[v]', '-map', '2:a', '-t', String(ABERTURA), ...enc, partes[0]);
  ff('-i', VIDEO, ...seq(dirs.video),
     '-filter_complex', '[0:v][1:v]overlay=0:0:eof_action=pass[v]', '-map', '[v]', '-map', '0:a', ...enc, partes[1]);
  ff('-loop', '1', '-framerate', String(FPS), '-t', String(ENCERRAMENTO), '-i', q1, ...seq(dirs.encerramento), ...silencio(ENCERRAMENTO),
     '-filter_complex', '[0:v][1:v]overlay=0:0:shortest=1[v]', '-map', '[v]', '-map', '2:a', '-t', String(ENCERRAMENTO), ...enc, partes[2]);
  const lista = path.join(TMP, 'lista.txt');
  fs.writeFileSync(lista, partes.map(p => `file '${p}'`).join('\n'));
  ff('-f', 'concat', '-safe', '0', '-i', lista, '-c', 'copy', '-movflags', '+faststart', SAIDA);
  fs.rmSync(TMP, { recursive: true, force: true });
  console.log('ok', SAIDA);
})();
