# Arma la historia "aesthetic" de la Navideña: clips con ángulos, franjas, tríptico y datos del overlay.
import json, subprocess, os, shutil
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
SC = '/tmp/claude-0/s/182985886749/scratchpad/aes'
HD = "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
LOOK = "colorbalance=rs=.04:gs=.01:bs=-.04:rh=.05:bh=-.04,curves=all='0/0.035 0.5/0.5 1/0.97',vignette=PI/4.5"
H = dict(hdr=True, npl=100, tonemap="hable", saturacion=0.94)
def fx(*a): return ','.join([x for x in a if x] + [LOOK])
TILT_L = "scale=1260:2240,rotate=-0.055:ow=1080:oh=1920"
TILT_R = "scale=1260:2240,rotate=0.05:ow=1080:oh=1920"
PUNCH = "scale=1300:2311,crop=1080:1920:x=110:y=196"
SLOW = "scale=1240:2204,crop=1080:1920:x='80+26*t':y='142-22*t'"
def V(n): return f"../entrada/nav2-{n}.mov"

def cuadros(video, t0, vel, f, dst):
    shutil.rmtree(dst, ignore_errors=True); os.makedirs(dst)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, t0):.3f}', '-i', video[3:], '-vf',
        f"setpts=(PTS-STARTPTS)/{vel},{HD}scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,{f},fps=30",
        '-frames:v', str(NF), f'{dst}/%03d.png'], check=True)

def franjas(nombre, A, B):
    a, b = f'{SC}/{nombre}_a', f'{SC}/{nombre}_b'
    cuadros(A['video'], A['inicio'] + A['dur'] * A.get('velocidad', 1), A.get('velocidad', 1), A['fx'], a)
    cuadros(B['video'], B['inicio'] - TD * B.get('velocidad', 1), B.get('velocidad', 1), B['fx'], b)
    out = f'entrada/{nombre}.mp4'
    subprocess.run(['node', 'tools/franjas.js', a, b, out], check=True)
    return {"video": "../" + out, "inicio": 0, "dur": TD, "saturacion": 0.94}

# Tríptico: tres ángulos de los buzos lado a lado, cada panel con su propio movimiento.
def triptico(out, t0, dur):
    base = f"[0:v]trim={t0}:{t0+dur},setpts=PTS-STARTPTS,{HD}scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,split=3[a][b][c]"
    g = "pad=364:1920:6:0:color=0x15110e"
    f = ';'.join([base,
        f"[a]scale=1200:2133,crop=352:1920:x=424:y='60+40*t',{g}[p1]",
        f"[b]scale=1700:3022,crop=352:1920:x=680:y='640-50*t',{g}[p2]",
        f"[c]hflip,scale=1420:2524,crop=352:1920:x=534:y='200+45*t',{g}[p3]",
        "[p1][p2][p3]hstack=3,crop=1080:1920:6:0," + LOOK + ",format=yuv420p[v]"])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', V('1356')[3:], '-filter_complex', f, '-map', '[v]', '-r', '30',
        '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', out], check=True)

os.makedirs(SC, exist_ok=True)
TD, NF = 1.2, 36  # franjas más largas y suaves
c1 = dict(video=V('1354'), inicio=6.5, dur=4.0, velocidad=0.5, fx=fx(SLOW), **H)                       # tops en cámara lenta
c2 = dict(video=V("1353"), inicio=4.0, dur=3.0, velocidad=0.75, fx=fx("crop=iw*0.74:ih*0.74:0:ih*0.26," + TILT_L), trans={"tipo": "fade", "dur": 0.8}, **H)  # shorts, inclinado
c4 = dict(video=V('1354'), inicio=0.9, dur=3.2, velocidad=0.75, fx=fx(PUNCH), **H)                                       # jeans, acercamiento
c5 = dict(video=V('1354'), inicio=3.4, dur=2.8, velocidad=0.75, fx=fx("hflip"), trans={"tipo": "zoomin", "dur": 0.5}, **H)  # carteras, espejo
c7 = dict(video=V('1356'), inicio=0.9, dur=2.4, velocidad=0.75, fx=fx(TILT_R), **H)                                      # chaquetas
triptico('entrada/nav3-triptico.mp4', 3.4, 4.3)
c8 = dict(video="../entrada/nav3-triptico.mp4", inicio=0, dur=4.3, saturacion=0.94, trans={"tipo": "wipeleft", "dur": 0.6})
c9 = dict(video=V('1353'), inicio=6.0, dur=3.6, velocidad=0.5, fx=fx(SLOW), trans={"tipo": "fade", "dur": 0.8}, **H)
s3 = franjas('nav3-franjas1', c2, c4)
s6 = franjas('nav3-franjas2', c5, c7)
clips = [c1, c2, s3, c4, c5, s6, c7, c8, c9]
# inicio de cada clip en la línea de tiempo
tr = {"tipo": "fade", "dur": 0.034}; t = 0; ini = []
for i, c in enumerate(clips):
    if i: t -= (c.get('trans') or tr)['dur']
    ini.append(round(t, 3)); t += c['dur']
TOTAL = round(t, 2); print('inicios', ini, 'total', TOTAL)
D = {"slug": "aesthetic-navidena-cerro-navia", "transicion": tr, "clips": clips, "segmentos": [],
  "cine12": {"desde": 0.0},
  "polvo12": {"n": 34},
  "titulo12": {"desde": 0.35, "hasta": ini[1] + 0.2, "pre": "noches de", "titulo": "NAVIDEÑA", "sub": "cerro navia · diciembre 2026"},
  "leak12": [ini[1] + 0.25, ini[8] + 0.25],
  "cap12": [
    {"desde": ini[1] + 0.45, "hasta": ini[2] + 0.1, "n": "i.", "t": "shorts"},
    {"desde": ini[3] + 0.15, "hasta": ini[4] + 0.05, "n": "ii.", "t": "denim"},
    {"desde": ini[4] + 0.3, "hasta": ini[5] + 0.1, "n": "iii.", "t": "carteras"},
    {"desde": ini[6] + 0.15, "hasta": ini[7] + 0.2, "n": "iv.", "t": "abrigos"},
    {"desde": ini[7] + 0.45, "hasta": ini[8] + 0.2, "n": "v.", "t": "buzos"}],
  "fin12": {"desde": ini[8] + 0.9, "marca": "Ropa New.Z", "texto": "te esperamos en la navideña", "sub": "cerro navia"}}
json.dump(D, open('productos/aesthetic-navidena-cerro-navia.json', 'w'), ensure_ascii=False, indent=2)
