# Historia "modo cámara": clips con ángulos unidos por un obturador de lente, más datos del overlay.
import json, subprocess, os, shutil
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
SC = '/tmp/claude-0/s/182985886749/scratchpad/cam'
HD = "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
TD, NF = 0.7, 21
def V(n, ext='mov'): return f"../entrada/cam-{n}.{ext}"
H = dict(hdr=True, npl=100, tonemap="hable")
# {T} = tiempo del clip (así los cuadros del obturador calzan con el movimiento)
PAN_A = "scale=1300:2311,crop=1080:1920:x='40+22*{T}':y='330-12*{T}'"
PAN_B = "hflip,scale=1340:2382,crop=1080:1920:x='200-20*{T}':y='440+4*{T}'"
TILT_L = "scale=1260:2240,rotate=-0.05:ow=1080:oh=1920"
PUNCH = "scale=1300:2311,crop=1080:1920:x=110:y=150"
POLERA = "crop=iw*0.76:ih*0.76:0:ih*0.24,scale=1260:2240,rotate=0.05:ow=1080:oh=1920"

def cuadros(c, t_clip, dst):
    shutil.rmtree(dst, ignore_errors=True); os.makedirs(dst)
    vel = c.get('velocidad', 1); t0 = c['inicio'] + t_clip * vel
    f = c['fxT'].replace('{T}', f'(t+{t_clip:.3f})')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, t0):.3f}', '-i', c['video'][3:], '-vf',
        f"setpts=(PTS-STARTPTS)/{vel}," + (HD if c.get('hdr') else '') +
        f"scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,{f},fps=30",
        '-frames:v', str(NF), f'{dst}/%03d.png'], check=True)

def obturador(nombre, A, B):
    a, b = f'{SC}/{nombre}_a', f'{SC}/{nombre}_b'
    cuadros(A, A['dur'], a); cuadros(B, -TD, b)
    out = f'entrada/{nombre}.mp4'
    subprocess.run(['node', 'tools/obturador.js', a, b, out], check=True)
    return {"video": "../" + out, "inicio": 0, "dur": TD}

def clip(video, inicio, dur, fxT, vel=1, hdr=True):
    c = dict(video=video, inicio=inicio, dur=dur, fxT=fxT, fx=fxT.replace('{T}', 't'))
    if vel != 1: c['velocidad'] = vel
    if hdr: c.update(H)
    return c

os.makedirs(SC, exist_ok=True)
c1 = clip(V(1384), 0.5, 4.4, PAN_A, vel=0.8)                    # shorts, paneo
c2 = clip(V(1385, 'mp4'), 0.6, 4.6, TILT_L, hdr=False)          # polerones, inclinado
c3 = clip(V(1385, 'mp4'), 9.0, 4.4, PUNCH, hdr=False)           # pantalones, de cerca
c4 = clip(V(1386), 1.1, 3.6, POLERA, vel=0.75)                  # poleras
c5 = clip(V(1384), 4.6, 4.6, PAN_B, vel=0.6)                    # jeans en espejo, cámara lenta
main = [c1, c2, c3, c4, c5]
clips = [c1]
for i in range(1, len(main)):
    clips += [obturador(f'cam-obturador{i}', main[i - 1], main[i]), main[i]]
for c in clips: c.pop('fxT', None)
tr = {"tipo": "fade", "dur": 0.034}; t = 0; ini = []
for i, c in enumerate(clips):
    if i: t -= tr['dur']
    ini.append(round(t, 3)); t += c['dur']
print('inicios', ini, 'total', round(t, 2))
cortes = [ini[k] + TD / 2 for k in (1, 3, 5, 7)]  # momento del disparo (iris cerrado)
D = {"slug": "modo-camara-navidena", "transicion": tr, "clips": clips, "segmentos": [],
  "nieve": {"desde": 0, "n": 26},
  "visor13": {"izq": "ISO 800 · 1/60 · ƒ1.8", "der": "NAVIDEÑA CERRO NAVIA"},
  "foco13": [{"t": 0.4, "x": 540, "y": 900}, {"t": cortes[0] + 0.3, "x": 560, "y": 860}, {"t": cortes[1] + 0.3, "x": 520, "y": 960},
             {"t": cortes[2] + 0.3, "x": 560, "y": 1000}, {"t": cortes[3] + 0.3, "x": 520, "y": 940}],
  "modos13": {"items": ["SHORTS", "POLERONES", "PANTALONES", "POLERAS", "JEANS"], "cambios": cortes},
  "fin13": {"desde": round(t - 2.6, 2), "texto": "Te esperamos en la Navideña", "sub": "CERRO NAVIA ✦ ROPA NEW.Z"}}
json.dump(D, open('productos/modo-camara-navidena.json', 'w'), ensure_ascii=False, indent=2)
