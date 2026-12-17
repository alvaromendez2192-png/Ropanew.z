# Historia "Tallas XS-S-M-XL" Navideña: cada talla se une a la siguiente con una esfera de árbol.
import json, subprocess, os, shutil
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
SC = '/tmp/claude-0/s/182985886749/scratchpad/tal'
HD = "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
TD, NF = 1.4, 42
H = dict(hdr=True, npl=100, tonemap="hable")
ROT = "iw:ih:0:0,transpose=2"                       # el video XS viene horizontal: se gira (ropa sobre la mesa)
SINPIES = "crop=iw*0.88:ih*0.88:iw*0.06:0,scale=1080:1920"

def V(n): return f"../entrada/tallas-{n}.mov"
def clip(n, inicio, dur, fxT, vel=1, crop=None, trans=None):
    c = dict(video=V(n), inicio=inicio, dur=dur, fxT=fxT, fx=fxT.replace('{T}', 't'), **H)
    if vel != 1: c['velocidad'] = vel
    if crop: c['crop'] = crop
    if trans: c['trans'] = trans
    return c

def cuadros(c, t_clip, dst):
    shutil.rmtree(dst, ignore_errors=True); os.makedirs(dst)
    vel = c.get('velocidad', 1); t0 = c['inicio'] + t_clip * vel
    f = c['fxT'].replace('{T}', f'(t+{t_clip:.3f})')
    pre = f"crop={c['crop']}," if c.get('crop') else ''
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, t0):.3f}', '-i', c['video'][3:], '-vf',
        f"setpts=(PTS-STARTPTS)/{vel},{HD}{pre}scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,{f},fps=30",
        '-frames:v', str(NF), f'{dst}/%03d.png'], check=True)

def esfera(nombre, A, B):
    a, b = f'{SC}/{nombre}_a', f'{SC}/{nombre}_b'
    cuadros(A, A['dur'], a); cuadros(B, -TD, b)
    out = f'entrada/{nombre}.mp4'
    subprocess.run(['node', 'tools/esfera.js', a, b, out], check=True)
    return {"video": "../" + out, "inicio": 0, "dur": TD}

os.makedirs(SC, exist_ok=True)
F = {"tipo": "fade", "dur": 0.35}
PUSH = "scale=1188:2112,crop=1080:1920:x='54-8*{T}':y='96-14*{T}'"
PAN = "scale=1240:2204,crop=1080:1920:x='40+22*{T}':y='150-18*{T}'"
TILT = "scale=1260:2240,rotate=0.04:ow=1080:oh=1920"
intro = dict(video=V(1412), inicio=7.6, dur=3.0, fx="gblur=sigma=24,eq=brightness=-0.2", **H)  # lentejuelas desenfocadas
grupos = [
  ("XS", [clip(1411, 1.0, 2.6, SINPIES + "," + PUSH, vel=0.65, crop=ROT, trans={"tipo": "fade", "dur": 0.6}),
          clip(1411, 3.3, 2.6, SINPIES + "," + TILT, vel=0.65, crop=ROT, trans=F)]),
  ("S",  [clip(1412, 2.4, 2.9, PAN, vel=0.8), clip(1412, 7.6, 2.9, PUSH, vel=0.8, trans=F)]),
  ("M",  [clip(1413, 0.5, 2.9, PUSH, vel=0.8), clip(1413, 6.2, 2.9, PAN, vel=0.8, trans=F)]),
  ("XL", [clip(1414, 0.6, 5.6, PUSH, vel=0.75)]),
]
clips = [intro]; tallas = []
for gi, (nom, cs) in enumerate(grupos):
    if gi: clips.append(esfera(f'tallas-esfera{gi}', grupos[gi - 1][1][-1], cs[0]))
    tallas.append((nom, len(clips))); clips += cs
for c in clips: c.pop('fxT', None)
tr = {"tipo": "fade", "dur": 0.034}; t = 0; ini = []
for i, c in enumerate(clips):
    if i: t -= c.get('trans', tr)['dur']
    ini.append(round(t, 3)); t += c['dur']
TOTAL = round(t, 2); print('inicios', ini, 'total', TOTAL)
D = {"slug": "tallas-navidena", "transicion": tr, "clips": clips, "segmentos": [],
  "nieve": {"desde": 0, "n": 30}, 
  "guirnalda15": {"desde": 0.0},
  "invita15": {"desde": 0.2, "hasta": ini[1] + 0.3, "marca": "ROPA NEW.Z", "titulo": "Un adelanto", "sub": "de lo que encontrarás en nuestro puesto",
               "lugar": "Navideña de Cerro Navia", "tallas": "XS · S · M · XL"},
  "tallas15": {"items": [n for n, _ in tallas], "cambios": [ini[k] + (0 if k == 1 else TD * 0.6) for _, k in tallas],
               "desde": ini[1] + 0.4, "pre": "Talla", "sub": "MUJER"},
  "fin15": {"desde": round(TOTAL - 3.0, 2), "texto": "Te esperamos esta Navidad", "sub": "NAVIDEÑA DE CERRO NAVIA · FELICES FIESTAS"}}
json.dump(D, open('productos/tallas-navidena.json', 'w'), ensure_ascii=False, indent=2)
