// Transición "esfera navideña": una esfera de árbol baja colgando de un hilo dorado con la imagen B
// reflejada dentro, y crece hasta llenar la pantalla.
// Uso: node tools/esfera.js dirA dirB salida.mp4   (dirA/dirB con cuadros 001.png… de 1080x1920)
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
  const tmp = path.join(path.dirname(out), '.esfera_tmp.html');
  fs.writeFileSync(tmp, html);
  await page.goto('file://' + tmp);
  for (let i = 0; i < n; i++) {
    const p = i / (n - 1);
    await page.evaluate(async ({ a, b, p }) => {
      const load = (id, src) => new Promise(r => { const im = document.getElementById(id); im.onload = r; im.onerror = r; im.src = 'file://' + src; });
      await Promise.all([load('a', a), load('b', b)]);
      const A = document.getElementById('a'), B = document.getElementById('b');
      const W = 1080, H = 1920, ctx = document.getElementById('c').getContext('2d');
      const cl = (x) => Math.max(0, Math.min(1, x)), io = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
      const back = x => { const c1 = 1.4, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
      const p1 = cl(p / 0.46), p2 = io(cl((p - 0.46) / 0.54));
      // fondo: A, que se oscurece y desenfoca mientras baja la esfera
      ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.filter = `blur(${10 * p1}px) brightness(${1 - .35 * p1})`;
      ctx.drawImage(A, -20, -36, W + 40, H + 72); ctx.filter = 'none';
      // esfera: baja con un vaivén y luego crece hasta llenar la pantalla
      const sw = Math.sin(p1 * 10) * 70 * (1 - p1);
      let cx = 540 + sw, cy = -280 + (820 + 280) * back(p1), R = 235;
      cx = cx + (540 - cx) * p2; cy = cy + (960 - cy) * p2; R = R + (1150 - R) * p2;
      const s = 0.5 + 0.5 * p2;                       // escala de la imagen B dentro de la esfera
      // hilo dorado
      ctx.globalAlpha = 1 - cl(p2 * 3);
      ctx.strokeStyle = '#d9b45a'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(540 + (cx - 540) * .2, -10); ctx.lineTo(cx, cy - R - 40); ctx.stroke();
      ctx.globalAlpha = 1;
      // sombra suave de la esfera
      ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.55)'; ctx.shadowBlur = 60; ctx.shadowOffsetY = 25;
      ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.fillStyle = '#000'; ctx.fill(); ctx.restore();
      // B dentro de la esfera, con leve efecto de lente (más grande al centro)
      ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.clip();
      const k = s * (1 + 0.12 * (1 - p2));
      ctx.drawImage(B, cx - 540 * k, cy - 960 * k, W * k, H * k);
      // volumen: borde oscuro, reflejo de luz y brillo cálido
      const g = ctx.createRadialGradient(cx - R * .35, cy - R * .4, R * .1, cx, cy, R);
      g.addColorStop(0, `rgba(255,255,255,${.10 * (1 - p2)})`); g.addColorStop(.65, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(10,5,0,${.6 * (1 - p2)})`);
      ctx.fillStyle = g; ctx.fillRect(cx - R, cy - R, 2 * R, 2 * R);
      ctx.globalAlpha = .55 * (1 - p2); ctx.fillStyle = '#fff';
      ctx.beginPath(); ctx.ellipse(cx - R * .42, cy - R * .48, R * .2, R * .09, -0.7, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.ellipse(cx - R * .58, cy - R * .2, R * .04, R * .03, -0.7, 0, Math.PI * 2); ctx.fill();
      ctx.restore(); ctx.globalAlpha = 1;
      // aro fino dorado
      ctx.strokeStyle = `rgba(233,201,138,${.8 * (1 - p2)})`; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.stroke();
      // tapa dorada
      const ca = 1 - cl(p2 * 3);
      if (ca > 0) {
        ctx.globalAlpha = ca; const cw = 70, ch = 46, top = cy - R - ch + 8;
        const gg = ctx.createLinearGradient(cx - cw / 2, 0, cx + cw / 2, 0);
        gg.addColorStop(0, '#9a6d1d'); gg.addColorStop(.5, '#ffe08a'); gg.addColorStop(1, '#a8771f');
        ctx.fillStyle = gg; ctx.beginPath(); ctx.roundRect(cx - cw / 2, top, cw, ch, 8); ctx.fill();
        ctx.strokeStyle = '#d9b45a'; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(cx, top - 8, 12, 0, Math.PI * 2); ctx.stroke();
        ctx.globalAlpha = 1;
      }
    }, { a: path.join(dirA, frames[i]), b: path.join(dirB, frames[i]), p });
    const png = await page.locator('#c').screenshot({ type: 'png' });
    if (!ff.stdin.write(png)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await browser.close();
  fs.unlinkSync(tmp);
  await new Promise((res, rej) => ff.on('close', c => (c === 0 ? res() : rej(new Error('ffmpeg ' + c)))));
  console.log('Esfera lista:', out, n, 'cuadros');
})();
