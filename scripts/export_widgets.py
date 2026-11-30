#!/usr/bin/env python3
"""Export the interactive widgets of the white HTML deck as static vector figures.

Opens PhD_Committee_Presentation/committee_deck30.html in headless Chromium with an extra script
that sets each widget to a chosen state and serialises its SVG (or canvas). SVGs are converted to
PDF with Inkscape into widgets/<name>.pdf; canvases are saved as PNG. The GA toy is also exported
as a frame sequence in anim/ga/ for \\animategraphics.
"""
import base64, json, os, re, subprocess

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(os.path.dirname(B), 'PhD_Committee_Presentation')

EXPORT = r"""
const EXP=[];
const STY='<style>text{font-family:"Red Hat Text","DejaVu Sans",sans-serif;paint-order:stroke;stroke:#fff;stroke-width:4px}</style>';
const ser=(id,name,w,h)=>{const s=$(id);s.style.width=w+'px';s.style.height=h+'px';s.setAttribute('width',w);s.setAttribute('height',h);return ()=>{const c=s.cloneNode(true);c.querySelectorAll('foreignObject').forEach(f=>f.remove());c.setAttribute('xmlns','http://www.w3.org/2000/svg');c.setAttribute('viewBox',`0 0 ${w} ${h}`);c.removeAttribute('style');c.insertAdjacentHTML('afterbegin',STY);EXP.push([name,'svg',c.outerHTML])}};
const go=id=>show(slides.findIndex(s=>s.id===id));
const shot=(slide,id,name,w,h,setup)=>{go(slide);const f=ser(id,name,w,h);setup();f()};
shot('sl-cern','cernSvg','cern',820,540,()=>{cernH='all';cernT=0.5;drawCERN()});
shot('sl-sig','chSvg1','ch_hnl',620,300,()=>drawCh('hnl','chSvg1'));
shot('sl-sig','chSvg2','ch_dp',620,300,()=>drawCh('dp','chSvg2'));
shot('sl-sel','selSvg','sel',560,420,drawSel);
for(const [r,nm] of [[100,'try_100'],[200,'try_200'],[300,'try_300']])shot('sl-try','trySvg',nm,700,330,()=>{$('tryW').value=r;$('tryP').value=100;drawTRY()});
shot('sl-loss','lossSvg','loss',640,300,()=>{$('lM').value=90;lossRead()});
for(const [t,nm] of [['he','force_he'],['ms7','force_ms7']])shot('sl-chain','forceSvg',nm,760,300,()=>{fT=t;$('forceE').value=10;forceDraw()});
for(const [p,nm] of [[15,'v0_15'],[5,'v0_5']])shot('sl-kl','v0Svg',nm,820,320,()=>{$('v0P').value=p;$('v0Z').value=50;v0Draw()});
shot('sl-tag','twSvg','tw',760,300,()=>{$('twP').value=10;$('twZ').value=20;twDraw()});
// GA: one frame per generation
go('sl-ga');gaC.style.width='900px';gaC.style.height='460px';gaReset();
for(let g=0;g<=20;g++){if(g)gaStep();else gaDraw();EXP.push(['ga/f'+g,'png',gaC.toDataURL('image/png')])}
document.body.insertAdjacentHTML('beforeend','<pre id="expout">'+JSON.stringify(EXP).replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</pre>');
"""


def main():
    s = open(os.path.join(P, 'committee_deck30.html')).read()
    k = s.rindex('}\n</script>')
    s = s[:k] + EXPORT + s[k:]
    f = os.path.join(P, '_export_widgets.html')
    open(f, 'w').write(s)
    tmp = os.environ.get('TMPDIR', '/tmp')
    r = subprocess.run(['chromium', '--headless=new', '--no-sandbox', '--disable-gpu', f'--user-data-dir={tmp}/prof_w',
                        '--window-size=1600,900', '--virtual-time-budget=8000', '--dump-dom', 'file://' + f],
                       capture_output=True, text=True, timeout=300)
    os.remove(f)
    ms = re.findall(r'<pre id="expout">(\[.*?)</pre>', r.stdout, re.S)
    if not ms:
        print('FAILED', r.stderr[-800:]); return
    txt = ms[-1].replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"').replace('&amp;', '&')
    os.makedirs(os.path.join(B, 'widgets'), exist_ok=True); os.makedirs(os.path.join(B, 'anim', 'ga'), exist_ok=True)
    for name, kind, data in json.loads(txt):
        if kind == 'png':
            open(os.path.join(B, 'anim', name.split('/')[0], name.split('/')[1] + '.png'), 'wb').write(base64.b64decode(data.split(',', 1)[1]))
            continue
        sv = os.path.join(B, 'widgets', name + '.svg')
        # Inkscape does not read rgba() colours: split them into colour + opacity
        data = re.sub(r'(fill|stroke)="rgba\(([^,]+),([^,]+),([^,]+),([^)]+)\)"', r'\1="rgb(\2,\3,\4)" \1-opacity="\5"', data)
        open(sv, 'w').write(data)
        subprocess.run(['inkscape', sv, '--export-type=pdf', '--export-filename=' + sv[:-4] + '.pdf'], capture_output=True)
        print(name, os.path.exists(sv[:-4] + '.pdf'))
    print('GA frames', len(os.listdir(os.path.join(B, 'anim', 'ga'))))


if __name__ == '__main__':
    main()
