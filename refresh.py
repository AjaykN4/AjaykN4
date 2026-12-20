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
<radialGradient id="bg" cx="82%" cy="-15%" r="100%"><stop stop-color="#57595b"/><stop offset=".6" stop-color="#202124"/><stop offset="1" stop-color="#101113"/></radialGradient>
<linearGradient id="glass" x2=".8" y2="1"><stop stop-color="white" stop-opacity=".11"/><stop offset="1" stop-color="white" stop-opacity=".025"/></linearGradient>
</defs>
<rect width="1000" height="456" rx="24" fill="url(#bg)"/>
<g font-family="Helvetica Neue,Arial,sans-serif" fill="#fafafa">''']
def label(x,y,t,size=19,c='#fafafa',anchor='start',weight=400):
    svg.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{t}</text>')
gray='#c3c4c6'
label(44,49,'@AjaykN4',19,gray)
label(956,49,date.today().strftime('%b %Y').upper(),16,gray,'end')
label(42,110,'Ajaya Kumar Naik',51,weight=600)
label(44,152,'Machine learning   /   Software engineering',24,gray)
for i,(title,names,values) in enumerate([('Source files',['TypeScript','Python','C++'],counts),('Repository commits',['AuditIQ','Elevate','Quiz System'],commits)]):
    x=32+i*478
    svg.append(f'<rect x="{x}" y="190" width="458" height="234" rx="19" fill="url(#glass)" stroke="white" stroke-opacity=".23"/>')
    label(x+26,234,title,23,weight=600)
    label(x+430,234,str(sum(values))+' total',17,gray,'end')
    for j,(name,v) in enumerate(zip(names,values)):
        y=282+j*49
        label(x+26,y,name)
        label(x+430,y,v,19,anchor='end')
        w=210*v/max(1,max(values))
        a=x+166
        svg.append(f'<path d="M{a} {y-7}h210" stroke="#ffffff" stroke-opacity=".13" stroke-width="2"/>')
        if i==0: svg.append(f'<rect x="{a}" y="{y-12}" width="{w}" height="10" rx="3" fill="#e2e2e3"/>')
        else: svg.append(f'<path d="M{a} {y-7}h{w}" stroke="#ddd" stroke-width="2"/><circle cx="{a+w}" cy="{y-7}" r="6" fill="white"/>')
svg.append('</g></svg>')
Path(__file__).with_name('dashboard.svg').write_text('\n'.join(svg))
