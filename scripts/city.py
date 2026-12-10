"""Generate theme-aware SVGs from GitHub's contribution calendar."""
import os, json, urllib.request, pathlib, datetime, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
QUERY = '''query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'''
def fetch():
    req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':QUERY,'variables':{'login':os.environ['GITHUB_LOGIN']}}).encode(),headers={'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'],'Content-Type':'application/json','User-Agent':'monolith-profile'})
    with urllib.request.urlopen(req,timeout=30) as response: data=json.load(response)
    if data.get('errors'): raise RuntimeError('GitHub GraphQL returned errors')
    return data['data']['user']['contributionsCollection']['contributionCalendar']
def render(calendar,dark):
    bg,fg,muted,base,side,top = ('#101112','#f1f1f1','#a0a0a0','#26282a','#55595d','#c3c7ca') if dark else ('#f4f3f0','#202124','#62666a','#d9d9d5','#777c80','#a6aaad')
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 330" role="img"><title>GitHub contribution city</title><rect width="1000" height="330" rx="12" fill="{bg}"/>',f'<g font-family="Arial,sans-serif" fill="{fg}"><text x="32" y="38" font-size="12" letter-spacing="3">THE BUILD LOG / 365 DAYS</text>']
    if calendar is None:
        parts.append(f'<text x="500" y="170" text-anchor="middle" font-size="18">Awaiting first contribution sync</text>')
    else:
        weeks=calendar['weeks']; maximum=max((d['contributionCount'] for w in weeks for d in w['contributionDays']),default=1) or 1
        import math
        cells=[]
        for i,w in enumerate(weeks):
            for d in w['contributionDays']:
                j=(datetime.date.fromisoformat(d['date']).weekday()+1)%7
                cells.append((i,j,d))
        for i,j,d in sorted(cells,key=lambda c:c[0]+c[1]):
            x=85+i*15-j*8; y=125+i*1.7+j*8; n=d['contributionCount']; h=0 if not n else 5+70*math.log1p(n)/math.log1p(maximum)
            a=f'{x},{y-h}'; b=f'{x+12},{y-h+3}'; c=f'{x+5},{y-h+9}'; e=f'{x-7},{y-h+6}'
            parts.append(f'<g><title>{d["date"]}: {n} contributions</title><path d="M{b} L{x+12},{y+3} L{x+5},{y+9} L{c}Z" fill="{side}"/><path d="M{e} L{c} L{x+5},{y+9} L{x-7},{y+6}Z" fill="{muted}"/><polygon points="{a} {b} {c} {e}" fill="{top if n else base}" stroke="{bg}" stroke-width=".6"/></g>')
        parts.append(f'<text x="32" y="305" font-size="13">{calendar["totalContributions"]:,} contributions</text><text x="968" y="305" text-anchor="end" font-size="11" fill="{muted}">Height = daily activity · logarithmic scale</text>')
    return ''.join(parts)+'</g></svg>'
if __name__=='__main__':
    calendar=None if '--placeholder' in sys.argv else fetch()
    for theme in ('dark','light'):
        (ROOT/'assets'/f'city-{theme}.svg').write_text(render(calendar,theme=='dark'))
