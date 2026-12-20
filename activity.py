"""Generate monthly activity from GitHub, or pass local repository paths for an offline preview."""
import calendar,datetime as dt,json,os,subprocess,sys,urllib.request
from pathlib import Path
today=dt.datetime.now(dt.timezone.utc).date()
start=today.replace(day=1)
for _ in range(11): start=(start-dt.timedelta(days=1)).replace(day=1)
months={}
day=start
while day<=today:
    months[day.isoformat()[:7]]=0
    day+=dt.timedelta(days=1)
if sys.argv[1:]:
    title="Commits across three projects"
    for repo in sys.argv[1:]:
        for stamp in subprocess.check_output(['git','-C',repo,'log','--format=%ct'],text=True).splitlines():
            date=dt.datetime.fromtimestamp(int(stamp),dt.timezone.utc).date()
            if start<=date<=today: months[str(date)[:7]]+=1
else:
    title="GitHub contributions"
    query='''query($start:DateTime!){user(login:"AjaykN4"){contributionsCollection(from:$start){contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'''
    req=urllib.request.Request('https://api.github.com/graphql',json.dumps(dict(query=query,variables=dict(start=str(start)+'T00:00:00Z'))).encode(),{'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=30) as response: data=json.load(response)
    if data.get('errors'): raise RuntimeError(data['errors'])
    weeks=data['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    if not weeks: raise ValueError('Missing calendar')
    for week in weeks:
        for day in week['contributionDays']:
            key=day['date'][:7]
            if key in months: months[key]+=day['contributionCount']
print(months)
s=['''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="342" viewBox="0 0 1000 342">
<defs><linearGradient id="bg" x2="1" y2=".4"><stop stop-color="#161835"/><stop offset="1" stop-color="#0c2938"/></linearGradient>
<linearGradient id="silver" x2="0" y2="1"><stop stop-color="#89f2ee"/><stop offset="1" stop-color="#8073df"/></linearGradient></defs>
<rect width="1000" height="342" rx="24" fill="url(#bg)"/>
<rect x="32" y="26" width="936" height="290" rx="18" stroke="#48537b" fill="white" fill-opacity=".045"/>
<g font-family="Helvetica Neue,Arial,sans-serif" fill="#fafafa">''']
def text(x,y,value,size=18,anchor='middle',color='#fff'):
    s.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}">{value}</text>')
text(59,70,title,25,'start')
text(940,70,f'{sum(months.values())} total   /   {start:%b %Y} – {today:%b %Y}',18,'end','#b6cff6')
for y in range(122,244,40):
    s.append(f'<path d="M60 {y}H940" stroke="white" stroke-opacity=".09"/>')
for i,(key,n) in enumerate(months.items()):
    x=104+i*72
    h=113*n/max(1,max(months.values()))
    y=242-h
    if n:
        s.append(f'<path d="M{x-20} 242v-{h}h31v{h}Z" fill="url(#silver)"/><path d="M{x+11} 242l9 -6v-{h}l-9 6Z" fill="#535799"/><path d="M{x-20} {y}l9 -6h31l-9 6Z" fill="#b7fffa"/>')
    text(x,y-18 if n else 226,n,18,'middle','#fff' if n else '#afbfde')
    text(x,282,calendar.month_abbr[int(key[-2:])],17,'middle','#c5dafa')
Path(__file__).with_name('activity.svg').write_text(''.join(s)+'</g></svg>')
