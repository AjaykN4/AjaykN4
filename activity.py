import datetime as dt,json,os,urllib.request
from pathlib import Path
today=dt.datetime.now(dt.timezone.utc).date()
start=today-dt.timedelta(days=364)
query='''query($start:DateTime!){user(login:"AjaykN4"){contributionsCollection(from:$start){contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'''
req=urllib.request.Request('https://api.github.com/graphql',json.dumps(dict(query=query,variables=dict(start=str(start)+'T00:00:00Z'))).encode(),{'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'})
with urllib.request.urlopen(req,timeout=30) as response: data=json.load(response)
if data.get('errors'): raise RuntimeError(data['errors'])
weeks=data['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
if not weeks: raise ValueError('Missing calendar')
def panel(w,h):
 return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs><linearGradient id="b" x2=".85" y2="1"><stop stop-color="#1b2051"/><stop offset="1" stop-color="#080c20"/></linearGradient>
<radialGradient id="v"><stop stop-color="#7656ee" stop-opacity=".68"/><stop offset="1" stop-color="#7656ee" stop-opacity="0"/></radialGradient>
<radialGradient id="a"><stop stop-color="#48daed" stop-opacity=".48"/><stop offset="1" stop-color="#48daed" stop-opacity="0"/></radialGradient>
<radialGradient id="l"><stop stop-color="#dafa57" stop-opacity=".55"/><stop offset="1" stop-color="#dafa57" stop-opacity="0"/></radialGradient>
<pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1" fill="#fff" opacity=".12"/></pattern>
<clipPath id="clip"><rect width="{w}" height="{h}" rx="24"/></clipPath></defs>
<g clip-path="url(#clip)" font-family="Arial, sans-serif" fill="#fafbff"><rect width="100%" height="100%" fill="url(#b)"/>'''
lime='#ddff64';blue='#80edff';gray='#ccd5ee'
def t(x,y,s,z=24,c='#fff',b=400,f='Arial',a='start'):
 return f'<text x="{x}" y="{y}" font-size="{z}" fill="{c}" font-weight="{b}" font-family="{f}" text-anchor="{a}">{s}</text>'
def box(x,y,w,h,r=16,c='white',o=.06):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" fill-opacity="{o}" stroke="white" stroke-opacity=".15"/>'
def dot(x,y,r,c):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
def tag(y,name):return t(40,y,'~/'+name,21,lime,700,'monospace')
def save(n,s): Path(n+'.svg').write_text(s+'</g></svg>')
days={d['date']:d['contributionCount'] for w in weeks for d in w['contributionDays']}
values=[days.get(str(start+dt.timedelta(days=i)),0) for i in range(365)]
s=panel(1200,650)+tag(52,'year-in-code')+dot(1040,580,330,'url(#v)')+t(40,131,sum(values),64,'white',700)+t(42,170,'contributions over 365 days',24,gray)
best=max(values)
run=longest=0
for v in values:
    run=run+1 if v else 0
    longest=max(run,longest)
for j,(name,value) in enumerate([('Active days',sum(v>0 for v in values)),('Best day',best),('Longest streak',str(longest)+' days'),('Last 30 days',sum(values[-30:]))]):
    y=85+j*116
    s+=box(864,y,295,102)+t(889,y+34,name,21,gray)+t(889,y+79,value,33,lime if not j else 'white',700)
for i,v in sorted(enumerate(values),key=lambda p:sum(divmod(p[0],7))):
    week,d=divmod(i,7)
    x=151+week*12.6-d*14
    y=316+week*4.1+d*7
    h=135*(v/max(best,1))**.65
    c=['#dafa67','#90eb98','#58e5ea','#86acff','#ae93ff'][week//11] if v else '#364169'
    s+=f'<g fill="{c}"><path d="M{x} {y-h}l12 4 -13 7 -12 -4Z"/><path opacity=".8" d="M{x-13} {y-h+7}l12 4v{h}l-12 -4Z"/><path opacity=".48" d="M{x-1} {y-h+11}l13 -7v{h}l-13 7Z"/></g>'
s+=t(40,613,f'{start:%d %b %Y}   —   {today:%d %b %Y}',21,gray)+t(1158,613,'One tile per day   /   Height shows contributions',21,gray,400,'Arial','end')
save('activity',s)
