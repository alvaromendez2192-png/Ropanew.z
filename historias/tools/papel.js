// Transición "papel de regalo": dos hojas de papel escocés envuelven la imagen A, aparece la cinta dorada
// con una etiqueta kraft de la talla, la cinta sale y el papel se rompe al medio dejando ver la imagen B.
// Uso: node tools/papel.js dirA dirB salida.mp4 TALLA   (dirA/dirB con cuadros 001.png… de 1080x1920)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const [dirA, dirB, out] = process.argv.slice(2, 5).map(p => path.resolve(p));
const talla = process.argv[5] || '';
const frames = fs.readdirSync(dirA).filter(f => f.endsWith('.png')).sort();
const n = frames.length;
const html = `<html><head><link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@900&family=Poppins:wght@600&display=block" rel="stylesheet"></head><body style="margin:0;background:#000"><canvas id="c" width="1080" height="1920"></canvas><img id="a"><img id="b"></body></html>`;

(async () => {
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'png', '-i', '-',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  const tmp = path.join(path.dirname(out), '.papel_tmp.html');
  fs.writeFileSync(tmp, html);
  await page.goto('file://' + tmp);
  await page.evaluate(() => Promise.all([document.fonts.load('900 130px "Playfair Display"'), document.fonts.load('600 26px Poppins')]));
  for (let i = 0; i < n; i++) {
    const p = i / (n - 1);
    await page.evaluate(async ({ a, b, p, talla }) => {
      const load = (id, src) => new Promise(r => { const im = document.getElementById(id); im.onload = r; im.onerror = r; im.src = 'file://' + src; });
      await Promise.all([load('a', a), load('b', b)]);
      const A = document.getElementById('a'), B = document.getElementById('b');
      const W = 1080, H = 1920, ctx = document.getElementById('c').getContext('2d');
      const cl = x => Math.max(0, Math.min(1, x)), io = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, eo = x => 1 - Math.pow(1 - x, 3);
      // papel escocés (tartán rojo y verde con hilo dorado)
      if (!window.TART) {
        const t = document.createElement('canvas'); t.width = t.height = 240; const g = t.getContext('2d');
        g.fillStyle = '#8f1d1f'; g.fillRect(0, 0, 240, 240);
        const banda = (pos, w, col, al) => { g.globalAlpha = al; g.fillStyle = col; g.fillRect(pos, 0, w, 240); g.fillRect(0, pos, 240, w); };
        banda(20, 70, '#173d27', .75); banda(150, 26, '#173d27', .6); banda(46, 10, '#0b1a10', .6); banda(118, 6, '#e9c46a', .8);
        banda(205, 4, '#f3e3c0', .55); banda(170, 4, '#0b1a10', .5);
        g.globalAlpha = .08; for (let i = 0; i < 240; i += 4) { g.fillStyle = i % 8 ? '#000' : '#fff'; g.fillRect(i, 0, 2, 240); }
        window.TART = ctx.createPattern(t, 'repeat');
      }
      const cubre = io(cl(p / .28)), cinta = cl((p - .2) / .12), sube = io(cl((p - .56) / .1)), rompe = io(cl((p - .6) / .4));
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.drawImage(p < .6 ? A : B, 0, 0, W, H);
      const zig = []; for (let y = -20, k = 0; y <= H + 40; y += 22, k++) zig.push([540 + (((k * 7919) % 41) - 20) * 1.5 + Math.sin(y * .008) * 45, y]);
      const pieza = (lado) => {
        ctx.save();
        const dx = lado * (rompe * 760), rot = lado * rompe * .1;
        ctx.translate(540 + dx, 960); ctx.rotate(rot); ctx.translate(-540, -960);
        const off = (1 - cubre) * 560 * lado;           // al entrar, cada mitad llega desde su lado
        ctx.translate(off, 0);
        ctx.beginPath();
        if (lado < 0) { ctx.moveTo(-60, -40); zig.forEach(([x, y]) => ctx.lineTo(x, y)); ctx.lineTo(-60, H + 40); }
        else { ctx.moveTo(W + 60, -40); zig.forEach(([x, y]) => ctx.lineTo(x, y)); ctx.lineTo(W + 60, H + 40); }
        ctx.closePath();
        ctx.shadowColor = 'rgba(0,0,0,.55)'; ctx.shadowBlur = 40; ctx.fillStyle = window.TART; ctx.fill(); ctx.shadowBlur = 0;
        const sh = ctx.createLinearGradient(0, 0, W, H); sh.addColorStop(0, 'rgba(255,255,255,.10)'); sh.addColorStop(.5, 'rgba(0,0,0,0)'); sh.addColorStop(1, 'rgba(0,0,0,.25)');
        ctx.fillStyle = sh; ctx.fill();
        if (rompe > 0) { // borde rasgado: fibra blanca del papel
          ctx.beginPath(); zig.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y));
          ctx.strokeStyle = '#f4efe6'; ctx.lineWidth = 16; ctx.lineJoin = 'round'; ctx.stroke();
          ctx.strokeStyle = 'rgba(0,0,0,.15)'; ctx.lineWidth = 3; ctx.stroke();
        }
        ctx.restore();
      };
      if (cubre > 0 && rompe < 1) { pieza(-1); pieza(1); }
      // cinta dorada cruzada y etiqueta kraft con la talla
      if (cinta > 0 && sube < 1) {
        ctx.save(); ctx.globalAlpha = cinta; ctx.translate(0, -sube * 1400);
        const gv = ctx.createLinearGradient(505, 0, 575, 0); gv.addColorStop(0, '#9a6d1d'); gv.addColorStop(.5, '#ffe08a'); gv.addColorStop(1, '#a8771f');
        ctx.fillStyle = gv; ctx.fillRect(505, 0, 70, H);
        const gh = ctx.createLinearGradient(0, 925, 0, 995); gh.addColorStop(0, '#9a6d1d'); gh.addColorStop(.5, '#ffe08a'); gh.addColorStop(1, '#a8771f');
        ctx.fillStyle = gh; ctx.fillRect(0, 925, W, 70);
        // moño
        ctx.fillStyle = '#d9a83c'; ctx.strokeStyle = '#8a5d14'; ctx.lineWidth = 4;
        ctx.save(); ctx.translate(540, 960); ctx.scale(1.6, 1.6); ctx.translate(-540, -960);
        [[-1], [1]].forEach(([s]) => { ctx.beginPath(); ctx.moveTo(540, 960); ctx.bezierCurveTo(540 + s * 60, 840, 540 + s * 190, 860, 540 + s * 150, 950); ctx.bezierCurveTo(540 + s * 130, 1000, 560, 990, 540, 960); ctx.fill(); ctx.stroke(); });
        ctx.beginPath(); ctx.arc(540, 960, 30, 0, 7); ctx.fill(); ctx.stroke(); ctx.restore(); ctx.save(); ctx.globalAlpha = cinta; ctx.translate(0, -sube * 1400);
        // etiqueta
        const sw = Math.sin(p * 18) * .08 * (1 - cl((p - .2) / .3));
        ctx.translate(540, 990); ctx.rotate(.12 + sw);
        ctx.strokeStyle = '#7a5a3a'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(60, 140); ctx.stroke();
        ctx.translate(60, 140);
        ctx.fillStyle = '#c9a477'; ctx.shadowColor = 'rgba(0,0,0,.45)'; ctx.shadowBlur = 24;
        ctx.beginPath(); ctx.moveTo(-40, 0); ctx.lineTo(40, 0); ctx.lineTo(130, 60); ctx.lineTo(130, 360); ctx.lineTo(-130, 360); ctx.lineTo(-130, 60); ctx.closePath(); ctx.fill(); ctx.shadowBlur = 0;
        ctx.fillStyle = '#f4efe6'; ctx.beginPath(); ctx.arc(0, 34, 13, 0, 7); ctx.fill();
        ctx.fillStyle = '#3b2412'; ctx.textAlign = 'center';
        ctx.font = '600 26px Poppins'; ctx.fillText('T A L L A', 0, 120);
        ctx.font = '900 ' + (talla.length > 1 ? 130 : 160) + 'px "Playfair Display"'; ctx.fillText(talla, 0, 270);
        ctx.font = '600 22px Poppins'; ctx.fillText('H O M B R E', 0, 330);
        ctx.restore();
      }
    }, { a: path.join(dirA, frames[i]), b: path.join(dirB, frames[i]), p, talla });
    const png = await page.locator('#c').screenshot({ type: 'png' });
    if (!ff.stdin.write(png)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await browser.close();
  fs.unlinkSync(tmp);
  await new Promise((res, rej) => ff.on('close', c => (c === 0 ? res() : rej(new Error('ffmpeg ' + c)))));
  console.log('Papel listo:', out, n, 'cuadros');
})();
