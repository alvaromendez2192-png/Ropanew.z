// Transición "franjas": la imagen A se abre en 6 franjas verticales que se deslizan (alternando arriba/abajo)
// con un hilo de luz cálida en cada borde, y debajo aparece B con un leve acercamiento.
// (base: cambio de página): la imagen A se despega desde la esquina inferior derecha como la hoja
// de una revista (doblez con dorso de papel, brillo y sombra) y deja ver la imagen B.
// Uso: node tools/pagina.js dirA dirB salida.mp4   (dirA/dirB con cuadros 001.png… de 1080x1920)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const [dirA, dirB, out] = process.argv.slice(2).map(p => path.resolve(p));
const frames = fs.readdirSync(dirA).filter(f => f.endsWith('.png')).sort();
const n = frames.length;
const html = `<html><body style="margin:0;background:#000"><canvas id="c" width="1080" height="1920"></canvas><img id="a"><img id="b"></body></html>`;

(async () => {
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'png', '-i', '-',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  const tmp = path.join(path.dirname(out), '.franjas_tmp.html');
  fs.writeFileSync(tmp, html);
  await page.goto('file://' + tmp);
  for (let i = 0; i < n; i++) {
    const p = i / (n - 1);
    await page.evaluate(async ({ a, b, p }) => {
      const load = (id, src) => new Promise(r => { const im = document.getElementById(id); im.onload = r; im.onerror = r; im.src = 'file://' + src; });
      await Promise.all([load('a', a), load('b', b)]);
      const A = document.getElementById('a'), B = document.getElementById('b');
      const W = 1080, H = 1920, ctx = document.getElementById('c').getContext('2d'), N = 6, sw = W / N;
      const ease = x => x <= 0 ? 0 : x >= 1 ? 1 : (x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
      const z = 1.1 - 0.1 * ease(p);
      ctx.drawImage(B, (W - W * z) / 2, (H - H * z) / 2, W * z, H * z);
      for (let k = 0; k < N; k++) {
        const orden = [2, 3, 1, 4, 0, 5][k];
        const q = ease((p - orden * 0.07) / 0.62), dir = k % 2 ? 1 : -1, dy = dir * q * (H + 80);
        if (q >= 1) continue;
        ctx.save(); ctx.beginPath(); ctx.rect(k * sw, dy, sw, H); ctx.clip();
        ctx.shadowColor = 'rgba(0,0,0,.5)'; ctx.shadowBlur = 40;
        ctx.drawImage(A, 0, dy, W, H); ctx.restore();
        if (q > 0) {
          const g = ctx.createLinearGradient(k * sw, 0, k * sw + 14, 0);
          g.addColorStop(0, `rgba(255,214,150,${0.85 * Math.sin(Math.PI * q)})`); g.addColorStop(1, 'rgba(255,214,150,0)');
          ctx.fillStyle = g; ctx.fillRect(k * sw, dy, 14, H);
          ctx.fillRect(k * sw + sw - 14, dy, 14, H);
        }
      }
    }, { a: path.join(dirA, frames[i]), b: path.join(dirB, frames[i]), p });
    const png = await page.locator('#c').screenshot({ type: 'png' });
    if (!ff.stdin.write(png)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await browser.close();
  fs.unlinkSync(tmp);
  await new Promise((res, rej) => ff.on('close', c => (c === 0 ? res() : rej(new Error('ffmpeg ' + c)))));
  console.log('Franjas listas:', out, n, 'cuadros');
})();
