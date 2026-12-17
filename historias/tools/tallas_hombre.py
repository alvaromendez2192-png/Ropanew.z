# Historia "Tallas hombre S-M-L-XL" Navideña: entre tallas, papel de regalo escocés que se rompe.
import json, subprocess, os, shutil
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
SC = '/tmp/claude-0/s/182985886749/scratchpad/hom'
HD = "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
TD, NF = 1.6, 48
H = dict(hdr=True, npl=100, tonemap="hable")

def V(n): return f"../entrada/hombre-{n}.mov"
def clip(n, inicio, dur, fxT, vel=1, cropT=None, trans=None):
    c = dict(video=V(n), inicio=inicio, dur=dur, fxT=fxT, fx=fxT.replace('{T}', 't'), **H)
    if vel != 1: c['velocidad'] = vel
    if cropT: c['cropT'] = cropT; c['crop'] = cropT.replace('{T}', 't')
    if trans: c['trans'] = trans
    return c

def cuadros(c, t_clip, dst):
    shutil.rmtree(dst, ignore_errors=True); os.makedirs(dst)
    vel = c.get('velocidad', 1); t0 = c['inicio'] + t_clip * vel
    T = f'(t+{t_clip:.3f})'
    pre = f"crop={c['cropT'].replace('{T}', T)}," if c.get('cropT') else ''
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, t0):.3f}', '-i', c['video'][3:], '-vf',
        f"setpts=(PTS-STARTPTS)/{vel},{HD}{pre}scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,{c['fxT'].replace('{T}', T)},fps=30",
        '-frames:v', str(NF), f'{dst}/%03d.png'], check=True)

def papel(nombre, A, B, talla):
    a, b = f'{SC}/{nombre}_a', f'{SC}/{nombre}_b'
    cuadros(A, A['dur'], a); cuadros(B, -TD, b)
    out = f'entrada/{nombre}.mp4'
    subprocess.run(['node', 'tools/papel.js', a, b, out, talla], check=True)
    return {"video": "../" + out, "inicio": 0, "dur": TD}

os.makedirs(SC, exist_ok=True)
F = {"tipo": "fade", "dur": 0.35}
PUSH = "scale=1188:2112,crop=1080:1920:x='54-8*{T}':y='96-14*{T}'"
PAN = "scale=1240:2204,crop=1080:1920:x='40+22*{T}':y='150-18*{T}'"
TILT = "scale=1260:2240,rotate=-0.04:ow=1080:oh=1920"
NADA = "null"
intro = dict(video=V(1416), inicio=1.0, dur=3.0, fx="gblur=sigma=24,eq=brightness=-0.2", **H)
grupos = [
  ("S",  [clip(1416, 1.5, 3.2, PUSH, vel=0.8, trans={"tipo": "fade", "dur": 0.6}), clip(1416, 8.5, 3.0, PAN, vel=0.8, trans=F)]),
  ("M",  [clip(1418, 0.3, 3.0, PAN, vel=0.8), clip(1418, 7.0, 3.0, TILT, vel=0.8, trans=F)]),
  ("L",  [clip(1420, 0.3, 2.8, PUSH, vel=0.8), clip(1420, 5.3, 3.4, PAN, vel=0.8, trans=F)]),
  # XL viene horizontal (dos shorts lado a lado): paneo de un short al otro
  ("XL", [clip(1421, 0.3, 5.6, NADA, vel=0.7, cropT="608:1080:'max(0,min(1312,60+215*{T}))':0")]),
]
clips = [intro]; tallas = []
for gi, (nom, cs) in enumerate(grupos):
    if gi: clips.append(papel(f'hombre-papel{gi}', grupos[gi - 1][1][-1], cs[0], nom))
    tallas.append((nom, len(clips))); clips += cs
for c in clips: c.pop('fxT', None); c.pop('cropT', None)
tr = {"tipo": "fade", "dur": 0.034}; t = 0; ini = []
for i, c in enumerate(clips):
    if i: t -= c.get('trans', tr)['dur']
    ini.append(round(t, 3)); t += c['dur']
TOTAL = round(t, 2); print('inicios', ini, 'total', TOTAL)
D = {"slug": "tallas-hombre-navidena", "transicion": tr, "clips": clips, "segmentos": [],
  "nieve": {"desde": 0, "n": 32}, "luces": {"desde": 0},
  "kraft16": {"desde": 0.15, "hasta": ini[1] + 0.3, "para": "Para él", "titulo": "Un adelanto",
              "sub": "de lo que encontrarás en nuestro puesto", "lugar": "NAVIDEÑA DE CERRO NAVIA", "tallas": "HOMBRE · S · M · L · XL"},
  "etq16": {"items": [n for n, _ in tallas], "cambios": [ini[k] - (0 if k == 1 else TD * 0.4) for _, k in tallas], "desde": ini[1] + 0.3},
  "fin16": {"desde": round(TOTAL - 3.0, 2), "texto": "Te esperamos esta Navidad", "sub": "NAVIDEÑA DE CERRO NAVIA · FELICES FIESTAS"}}
json.dump(D, open('productos/tallas-hombre-navidena.json', 'w'), ensure_ascii=False, indent=2)
