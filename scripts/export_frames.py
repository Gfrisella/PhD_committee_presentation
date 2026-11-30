#!/usr/bin/env python3
"""Export animation frames for the beamer deck.

Builds a small HTML page with the event-display engine of
PhD_Committee_Presentation/ship_explorer.html (light colours, as in the white HTML deck),
runs one animation with a fixed time step in headless Chromium and stores every frame
as JPEG in anim/<name>/f<i>.jpg. Usage: python3 export_frames.py [name ...]  (default: all)
"""
import base64, io, json, os, re, subprocess, sys
from PIL import Image

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(os.path.dirname(B), 'PhD_Committee_Presentation')
W, H, FPS = 1200, 460, 6   # render size and frame rate
OUT_W, COLORS = 1600, 96   # saved frames: 1600 px palette PNG (sharp lines, light files)
SCALE = 2                  # render at 2x device pixels, then downscale

# name: (view z0,z1,xh, seconds, javascript that starts the animation)
ANIMS = {
    'protons':  ('-12,108,8.5', 3.0, "protons(0)"),
    'production': ('-12,108,8.5', 5.0, "protons(0);fan(0.35);for(let i=0;i<10;i++)neutrino(0.3+0.04*i)"),
    'sweep':    ('-12,108,8.5', 4.5, "fan(0)"),
    'low':      ('-2,100,6.5', 3.6, "classFire([10,18,26,34,40])"),
    'mid':      ('-2,100,6.5', 3.6, "classFire([50,80,110,140,180])"),
    'high':     ('-2,100,6.5', 3.6, "classFire([220,260,300,350,400])"),
    'signal':   ('-12,108,8.5', 6.5, "evHNL(0)"),
    'mu_he':    ('-12,108,8.5', 4.5, "evMuDIS(0)"),
    'nu_he':    ('-12,108,8.5', 5.0, "evNuDIS(0)"),
    'kl':       ('-12,108,8.5', 5.5, "evKL(0)"),
    'mu_cav':   ('-12,108,8.5', 5.0, "evRockDIS(0,false)"),
    'comb':     ('-12,108,8.5', 4.5, "evComb(0)"),
    'dismu':    ('-12,108,8.5', 5.0, "evDISxMu(0)"),
    'cavmu':    ('-12,108,8.5', 5.5, "evRockDIS(0)"),
    'bounce':   ('-12,108,8.5', 5.0, "evBounce(0)"),
    'geo':      ('-1.5,31.5,3.2', 3.0, "fan(0)"),
    'cuda_mean': ('-1,40,4.5', 3.0, "cudaFire(false)"),
    'cuda_mcs': ('-1,40,4.5', 3.0, "cudaFire(true)"),
}


def engine():
    s = open(os.path.join(P, 'ship_explorer.html')).read()
    eng = s[s.index('/* ---------- geometry'):s.index('/* ---------- UI ----------')]
    eng = eng.replace("if(iron(z,x)){p-=(1.34+2.6e-3*p)*ds;if(p<0.3){end='stopped';break}}",
                      "if(iron(z,x)){const dE=(1.34+2.6e-3*p)*ds;p-=opt.mcs?dE*(1+0.3*gauss()):dE;if(opt.mcs&&p>0.3)th+=gauss()*0.0136/p*Math.sqrt(ds/0.01757)*(1+0.038*Math.log(ds/0.01757));if(p<0.3){end='stopped';break}}")
    # same light colours as the white HTML deck
    b = open(os.path.join(P, 'build_deck30.py')).read()
    C = eval(re.search(r'C=(\{.*?\})\n', b, re.S).group(1))
    for a, c in C.items():
        eng = eng.replace(a, c)
    # keep every track for the whole clip (the live page fades them after a few seconds)
    eng = eng.replace("age:-1,delay:0,keep:1.6},o)", "age:-1,delay:0,keep:1.6},o,{keep:30})")
    return eng


def page(name):
    view, sec, start = ANIMS[name]
    n = int(round(sec * FPS))
    js = """
const VETO={Z1:{rings:[0,2,6,7,8,9]},R2:{rings:[0,1,2,3,4,5,6,7,8,9]}};
let state={shield:'try',veto:'Z1',paused:false,slow:false};let curKey='exp';
function gauss(){let u=0;while(!u)u=rnd();return Math.sqrt(-2*Math.log(u))*Math.cos(6.2832*rnd())}
""" + engine() + """
function classFire(ps){for(const p of ps)for(const q of [1,-1]){const f=p/400,col=q>0?`hsl(4,80%,${32+f*30}%)`:`hsl(214,80%,${32+f*30}%)`;const T=transport(0,0,0,q,p,105);addTrack(T.pts,{col,w:2,alpha:.95,ev:T.ev,keep:9})}}
function cudaFire(m){for(let i=0;i<30;i++){const q=i%2?1:-1,T=transport(0,0,0,q,80,105,{mcs:m});addTrack(T.pts,{col:q>0?'#d7261c':'#1f66d1',w:1.4,alpha:.85,ev:T.ev,keep:9})}}
SC.exp=[[0,()=>{%START%}],[999,null]];
resize();
{const [z0,z1,xh]='%VIEW%'.split(',').map(Number);camT.z0=z0;camT.z1=z1;camT.xh=xh;Object.assign(cam,camT)}
startScenario();
const out=[];const dt=1/%FPS%;
for(let i=0;i<%N%;i++){
  ctx.fillStyle='#fafbfc';ctx.fillRect(0,0,W,H);drawStatic();
  const sc=SC[curKey];scT+=dt;while(scI<sc.length&&sc[scI][0]<=scT){const fn=sc[scI][1];if(fn)fn();scI++}
  drawTracks(dt,true);drawFx(dt,true);
  out.push(cv.toDataURL('image/png'));
}
document.getElementById('out').textContent=JSON.stringify(out);
""".replace('%START%', start).replace('%VIEW%', view).replace('%FPS%', str(FPS)).replace('%N%', str(n))
    # tracks fade after keep+1.2 s; keep them for the whole clip
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>body{{margin:0}}#stage{{position:relative;width:{W}px;height:{H}px}}#stage canvas{{position:absolute;inset:0;width:100%;height:100%}}</style></head>
<body><div id="stage"><canvas id="cv"></canvas><div id="cap"></div><div id="gt"></div></div><pre id="out"></pre>
<script>{{{js}}}</script></body></html>"""


def run(name):
    tmp = os.environ.get('TMPDIR', '/tmp')
    f = os.path.join(tmp, f'exp_{name}.html')
    open(f, 'w').write(page(name))
    r = subprocess.run(['chromium', '--headless=new', '--no-sandbox', '--disable-gpu', f'--user-data-dir={tmp}/prof_exp',
                        '--window-size=1300,600', f'--force-device-scale-factor={SCALE}', '--virtual-time-budget=60000', '--dump-dom', 'file://' + f],
                       capture_output=True, text=True, timeout=600)
    m = re.search(r'<pre id="out">(.*?)</pre>', r.stdout, re.S)
    if not m or not m.group(1).strip():
        print(name, 'FAILED', r.stderr[-500:]); return
    frames = json.loads(m.group(1).replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"'))
    d = os.path.join(B, 'anim', name); os.makedirs(d, exist_ok=True)
    for old in os.listdir(d): os.remove(os.path.join(d, old))
    for i, u in enumerate(frames):
        im = Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGB')
        im = im.resize((OUT_W, round(OUT_W * H / W)), Image.LANCZOS)
        im = im.quantize(colors=COLORS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        im.save(os.path.join(d, f'f{i}.png'), optimize=True)
    print(name, len(frames), 'frames', sum(os.path.getsize(os.path.join(d, x)) for x in os.listdir(d)) // 1024, 'KB')


if __name__ == '__main__':
    for n in (sys.argv[1:] or ANIMS):
        run(n)
