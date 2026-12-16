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
TILT_R = "scale=1260:2240,rotate=0.05:ow=1080:oh=1920"
SUBE = "scale=1300:2311,crop=1080:1920:x=110:y='380-48*{T}'"           # la cámara sube por la prenda
BAJA = "scale=1300:2311,crop=1080:1920:x=110:y='40+60*{T}'"            # la cámara baja por la prenda
CUERO = "hflip,scale=1340:2382,crop=1080:1920:x=130:y=160"
PAN_X = "scale=1300:2311,crop=1080:1920:x='30+40*{T}':y=200"
c1 = clip(V(1384), 0.5, 4.4, PAN_A, vel=0.8)                    # shorts, paneo
c2 = clip(V(1385, 'mp4'), 0.6, 4.0, TILT_L, hdr=False)          # polerones, inclinado
c3 = clip(V(1385, 'mp4'), 9.0, 3.8, PUNCH, hdr=False)           # pantalones, de cerca
c4 = clip(V(1389, 'mp4'), 1.2, 3.8, SUBE, vel=0.9, hdr=False)   # jeans colgados, la cámara sube
c5 = clip(V(1391, 'mp4'), 4.0, 3.4, CUERO, hdr=False)           # chaqueta de cuero, espejo
c6 = clip(V(1391, 'mp4'), 8.6, 2.8, TILT_R, hdr=False)          # chaqueta denim militar
c6['trans'] = {"tipo": "zoomin", "dur": 0.4}
c7 = clip(V(1389, 'mp4'), 16.5, 3.6, PAN_X, hdr=False)          # conjunto Paris
c8 = clip(V(1389, 'mp4'), 28.8, 4.4, BAJA, vel=0.85, hdr=False) # faldas, la cámara baja
c9 = clip(V(1384), 4.6, 4.6, PAN_B, vel=0.6)                    # jeans en espejo, cámara lenta (cierre)
main = [c1, c2, c3, c4, c5, c6, c7, c8, c9]
modos = ["SHORTS", "POLERONES", "PANTALONES", "JEANS", "CHAQUETAS", None, "CONJUNTOS", "FALDAS", "Y MUCHO MÁS ✦"]
clips = [c1]
for i in range(1, len(main)):
    if 'trans' in main[i]: clips.append(main[i])
    else: clips += [obturador(f'cam-obturador{i}', main[i - 1], main[i]), main[i]]
for c in clips: c.pop('fxT', None)
tr = {"tipo": "fade", "dur": 0.034}; t = 0; ini = []
for i, c in enumerate(clips):
    if i: t -= c.get('trans', tr)['dur']
    ini.append(round(t, 3)); t += c['dur']
print('inicios', ini, 'total', round(t, 2))
cortes = [ini[k] + TD / 2 for k, c in enumerate(clips) if 'obturador' in c['video']]
fpos = [(540, 900), (560, 860), (520, 960), (540, 820), (560, 900), (520, 940), (540, 1000), (520, 940)]
D = {"slug": "modo-camara-navidena", "transicion": tr, "clips": clips, "segmentos": [],
  "nieve": {"desde": 0, "n": 26},
  "visor13": {"izq": "ISO 800 · 1/60 · ƒ1.8", "der": "NAVIDEÑA CERRO NAVIA"},
  "foco13": [{"t": tt, "x": x, "y": y} for tt, (x, y) in zip([0.4] + [c + 0.3 for c in cortes], fpos)],
  "modos13": {"items": [m for m in modos if m], "cambios": cortes},
  "fin13": {"desde": round(t - 2.6, 2), "texto": "Te esperamos en la Navideña", "sub": "CERRO NAVIA ✦ ROPA NEW.Z"}}
json.dump(D, open('productos/modo-camara-navidena.json', 'w'), ensure_ascii=False, indent=2)
