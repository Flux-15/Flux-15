import json,os,re,html,datetime as dt,urllib.request
U='Flux-15'
def api(p):
    h={'Accept':'application/vnd.github+json'};t=os.getenv('GITHUB_TOKEN')
    if t: h['Authorization']='Bearer '+t
    return json.load(urllib.request.urlopen(urllib.request.Request('https://api.github.com/'+p,headers=h)))
def T(x,y,s,z,f='#f2efe8',fam='M',a='start'): return f'<text x="{x}" y="{y}" font-family="{fam},serif" font-size="{z}" fill="{f}" text-anchor="{a}">{html.escape(s)}</text>'
style=re.search(r'<style>(.*?)</style>',open('lab.svg').read(),re.S).group(1)
body=T(40,58,'Live telemetry',34,fam='S')
try:
    repos=[r for r in api(f'users/{U}/repos?per_page=100') if not r['fork'] and r['name']!=U]
    lang={}
    for r in repos:
        for k,v in api(f"repos/{U}/{r['name']}/languages").items():
            if k!='Jupyter Notebook': lang[k]=lang.get(k,0)+v
    body+=T(960,55,'synced '+dt.date.today().strftime('%d %b %Y'),11,'#76736c',a='end')
    total=sum(lang.values()) or 1
    for i,(k,v) in enumerate(sorted(lang.items(),key=lambda x:-x[1])[:5]):
        y=105+i*36;w=max(4,int(260*v/total))
        body+=T(40,y,k,13)+f'<rect x="170" y="{y-10}" width="{w}" height="10" fill="#ff4d1f"><animate attributeName="width" values="0;{w}" dur="1.5s"/></rect>'+T(180+w,y,f'{100*v/total:.0f}%',11,'#76736c')
    for i,r in enumerate(sorted(repos,key=lambda r:r['pushed_at'],reverse=True)[:5]):
        y=105+i*36
        body+=T(560,y,r['name'][:30],13)+T(960,y,dt.datetime.strptime(r['pushed_at'][:10],'%Y-%m-%d').strftime('%d %b %Y'),12,'#76736c',a='end')
except Exception as e:
    print(e)
    if os.path.exists('telemetry.svg'): raise SystemExit(0)
    body+=T(40,140,'Waiting for the first sync from GitHub Actions.',14,'#76736c')
open('telemetry.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="290" viewBox="0 0 1000 290"><style>{style}</style><rect width="1000" height="290" fill="#0a0a0a"/>{body}</svg>')
