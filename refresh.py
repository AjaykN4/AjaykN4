"""Run python3 refresh.py PATH_TO_AUDITIQ PATH_TO_FITBIT PATH_TO_QUIZ_SYSTEM to update dashboard.svg."""
from pathlib import Path
from datetime import date
import subprocess,sys
if len(sys.argv)!=4: sys.exit(__doc__)
def git(d,*args):
    return subprocess.check_output(['git','-C',d,*args],text=True).splitlines()
files=[Path(f).suffix for d in sys.argv[1:] for f in git(d,'ls-tree','-r','--name-only','HEAD')]
counts=[sum(files.count(e) for e in group) for group in [('.ts','.tsx'),('.py',),('.cpp','.h')]]
commits=[int(git(d,'rev-list','--count','HEAD')[0]) for d in sys.argv[1:]]
print(counts,commits)
svg=['''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="456" viewBox="0 0 1000 456">
<defs>
<style>@media (prefers-reduced-motion:no-preference){.ribbon{animation:drift 10s ease-in-out infinite alternate}}@keyframes drift{from{transform:translateY(-5px)}to{transform:translateY(7px)}}</style>
<linearGradient id="bg" x2="1" y2=".35"><stop stop-color="#302863"/><stop offset=".47" stop-color="#10152f"/><stop offset="1" stop-color="#0c2334"/></linearGradient>
<radialGradient id="haze"><stop stop-color="#8160ff" stop-opacity=".68"/><stop offset="1" stop-color="#6941ee" stop-opacity="0"/></radialGradient>
<radialGradient id="mist"><stop stop-color="#19baba" stop-opacity=".46"/><stop offset="1" stop-color="#269bab" stop-opacity="0"/></radialGradient>
<linearGradient id="ice"><stop stop-color="#ac99ff"/><stop offset="1" stop-color="#76f4ef"/></linearGradient>
<clipPath id="edge"><rect width="1000" height="456" rx="24"/></clipPath>
<linearGradient id="glass" x2=".8" y2="1"><stop stop-color="white" stop-opacity=".11"/><stop offset="1" stop-color="white" stop-opacity=".025"/></linearGradient>
</defs>
<rect width="1000" height="456" rx="24" fill="url(#bg)"/>
<g font-family="Helvetica Neue,Arial,sans-serif" fill="#fafafa">''']
def label(x,y,t,size=19,c='#fafafa',anchor='start',weight=400):
    svg.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{t}</text>')
gray='#d2dbf6'
svg.append('<g clip-path="url(#edge)"><ellipse cx="740" cy="0" rx="340" ry="235" fill="url(#haze)"/><ellipse cx="977" cy="178" rx="295" ry="256" fill="url(#mist)"/><g class="ribbon" stroke="url(#ice)" fill="none">')
for k in range(30):
    svg.append(f'<path d="M570 {162+k*0.1} C710 {170-k*5} 792 {-108+k*12} 1040 {100-k*5}" opacity="{.14+.018*k}" stroke-width="1.25"/>')
svg.append('</g></g>')
label(44,50,'@AjaykN4',21,'#94f1ed')
label(42,114,'Ajaya Kumar Naik',56,weight=600)
label(44,156,'Machine learning   /   Software engineering',24,gray)
for i,(title,names,values) in enumerate([('Source files',['TypeScript','Python','C++'],counts),('Repository commits',['AuditIQ','Elevate','Quiz System'],commits)]):
    x=32+i*478
    svg.append(f'<rect x="{x}" y="190" width="458" height="234" rx="19" fill="url(#glass)" stroke="white" stroke-opacity=".23"/>')
    label(x+26,234,title,25,weight=600)
    label(x+430,234,str(sum(values))+' total',17,gray,'end')
    for j,(name,v) in enumerate(zip(names,values)):
        y=282+j*49
        label(x+26,y,name,21)
        label(x+430,y,v,21,anchor='end')
        w=210*v/max(1,max(values))
        a=x+166
        svg.append(f'<path d="M{a} {y-7}h210" stroke="#ffffff" stroke-opacity=".13" stroke-width="2"/>')
        if i==0: svg.append(f'<rect x="{a}" y="{y-12}" width="{w}" height="10" rx="3" fill="url(#ice)"/>')
        else: svg.append(f'<path d="M{a} {y-7}h{w}" stroke="#85ddf1" stroke-width="2"/><circle cx="{a+w}" cy="{y-7}" r="7" fill="#8ef2ed"/>')
label(184,49,'·    '+date.today().strftime('%b %Y').upper(),16,gray,'start')
svg.append('</g></svg>')
Path(__file__).with_name('dashboard.svg').write_text('\n'.join(svg))
