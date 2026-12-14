import os, json, urllib.request
from pathlib import Path

def render(user=None):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="316" viewBox="0 0 1000 316"><rect width="1000" height="316" rx="16" fill="#042545"/>']
    title = 'EiThadar    /    Explore my repositories ↗'
    points = []
    if user:
        cal = user['contributionsCollection']['contributionCalendar']
        title = f"{cal['totalContributions']} contributions in the last year    ·    {user['repositories']['totalCount']} public repositories    ·    {user['followers']['totalCount']} followers"
        weeks = cal['weeks']
        for i,week in enumerate(weeks):
            for day in week['contributionDays']:
                x,y = 32+(53-len(weeks)+i)*18, 74+18*day['weekday']
                n = day['contributionCount']
                color = ['#103b60','#136996','#249ecc','#46cfd9','#a2fff5'][min(4,n.bit_length())]
                svg.append(f'<rect x="{x-7}" y="{y-7}" width="14" height="14" rx="4" fill="{color}"/>')
                if n:
                    points.append(f'{x} {y}')
    svg.append(f'<text x="500" y="41" font-family="sans-serif" font-size="23" fill="#d6faff" text-anchor="middle">{title}</text>')
    path = 'M10 128 L'+' L'.join(points+['990 128']) if points else 'M0 128 Q125 25 250 128 T500 128 T750 128 T1000 128'
    for i in range(12,-1,-1):
        color = '#fff4de' if i==0 else '#80efff'
        svg.append(f'<circle cx="0" cy="0" r="{8-i*.4}" opacity="{1-i*.065}" fill="{color}"><animateMotion path="{path}" begin="{-40+i*.085}s" dur="{max(14,len(points)*.25)}s" repeatCount="indefinite"/></circle>')
    if user:
        from collections import Counter
        from xml.sax.saxutils import escape
        days = [d['contributionCount'] for w in weeks for d in w['contributionDays']]
        run = best = 0
        for count in days:
            run = run + 1 if count else 0
            best = max(best,run)
        languages = Counter()
        stars = 0
        for repo in user['repositories'].get('nodes',[]):
            if repo['isFork']:
                continue
            stars += repo['stargazerCount']
            for edge in repo['languages']['edges']:
                languages[edge['node']['name']] += edge['size']
        total = sum(languages.values())
        labels = '  ·  '.join(f'{escape(name)} {100*size/total:.0f}%' for name,size in languages.most_common(3))
        stats = f'{sum(bool(d) for d in days)} active days   ·   Best streak {best} days   ·   {stars} stars'
        for y,label,color in [(240,stats,'#bcecff'),(284,labels,'#a8fae2')]:
            svg.append(f'<text x="500" y="{y}" text-anchor="middle" fill="{color}" font-size="24" font-family="sans-serif">{label}</text>')
    return ''.join(svg)+'</svg>'

if __name__ == '__main__':
    query = '{user(login:"EiThadar"){followers{totalCount} repositories(first:100,privacy:PUBLIC,ownerAffiliations:[OWNER]){totalCount nodes{isFork stargazerCount languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}} contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{weekday contributionCount}}}}}}'
    req = urllib.request.Request('https://api.github.com/graphql',json.dumps({'query':query}).encode(),{'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=30) as response:
        result=json.load(response)
    if result.get('errors') or not result['data']['user']:
        raise RuntimeError('GitHub activity unavailable')
    Path('activity.svg').write_text(render(result['data']['user']))
