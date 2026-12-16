// Transición "obturador": un iris de 7 aspas se cierra girando sobre la imagen A y se abre
// con un destello sobre la imagen B, como el disparo de una cámara.
// Uso: node tools/obturador.js dirA dirB salida.mp4   (dirA/dirB con cuadros 001.png… de 1080x1920)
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
  const tmp = path.join(path.dirname(out), '.obturador_tmp.html');
  fs.writeFileSync(tmp, html);
  await page.goto('file://' + tmp);
  for (let i = 0; i < n; i++) {
    const p = i / (n - 1);
    await page.evaluate(async ({ a, b, p }) => {
      const load = (id, src) => new Promise(r => { const im = document.getElementById(id); im.onload = r; im.onerror = r; im.src = 'file://' + src; });
      await Promise.all([load('a', a), load('b', b)]);
      const A = document.getElementById('a'), B = document.getElementById('b');
      const W = 1080, H = 1920, ctx = document.getElementById('c').getContext('2d'), N = 7, cx = W / 2, cy = H / 2;
      const cierra = p < 0.5, q = cierra ? p / 0.5 : (p - 0.5) / 0.5;
      const ease = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
      const r = 1180 * (cierra ? 1 - ease(q) : ease(q));         // apertura del iris
      const img = cierra ? A : B, z = cierra ? 1 + 0.06 * ease(q) : 1.06 - 0.06 * ease(q);
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.drawImage(img, cx - W * z / 2, cy - H * z / 2, W * z, H * z);
      // aspas: cada una es el semiplano exterior a una recta a distancia r, que gira al cerrarse
      const giro = (1 - r / 1180) * 1.1;
      for (let i = 0; i < N; i++) {
        const th = (i / N) * Math.PI * 2 + giro, ux = Math.cos(th), uy = Math.sin(th), tx = -uy, ty = ux;
        const px = cx + ux * r, py = cy + uy * r, L = 3000;
        ctx.beginPath();
        ctx.moveTo(px - tx * L * 0.15, py - ty * L * 0.15);
        ctx.lineTo(px + tx * L, py + ty * L);
        ctx.lineTo(px + tx * L + ux * L, py + ty * L + uy * L);
        ctx.lineTo(px - tx * L * 0.15 + ux * L, py - ty * L * 0.15 + uy * L);
        ctx.closePath();
        const g = ctx.createLinearGradient(px, py, px + ux * 400, py + uy * 400);
        g.addColorStop(0, '#2a2622'); g.addColorStop(0.08, '#14110f'); g.addColorStop(1, '#070605');
        ctx.fillStyle = g; ctx.shadowColor = 'rgba(0,0,0,.8)'; ctx.shadowBlur = 30; ctx.fill(); ctx.shadowBlur = 0;
        ctx.strokeStyle = 'rgba(255,220,170,.28)'; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(px - tx * L * 0.15, py - ty * L * 0.15); ctx.lineTo(px + tx * L, py + ty * L); ctx.stroke();
      }
      // destello del disparo al abrir
      if (!cierra && q < 0.3) { ctx.fillStyle = `rgba(255,248,235,${0.45 * (1 - q / 0.3)})`; ctx.fillRect(0, 0, W, H); }
    }, { a: path.join(dirA, frames[i]), b: path.join(dirB, frames[i]), p });
    const png = await page.locator('#c').screenshot({ type: 'png' });
    if (!ff.stdin.write(png)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await browser.close();
  fs.unlinkSync(tmp);
  await new Promise((res, rej) => ff.on('close', c => (c === 0 ? res() : rej(new Error('ffmpeg ' + c)))));
  console.log('Obturador listo:', out, n, 'cuadros');
})();
