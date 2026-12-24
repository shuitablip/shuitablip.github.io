"""Notify only verified changes. Keep an at-most-once ledger separate from Pages."""
from pathlib import Path
import xml.etree.ElementTree as ET
import hashlib, json, subprocess, time, urllib.request, urllib.error
from urllib.parse import urlsplit

ROOT = 'https://shuitablip.github.io/'
BRANCH = 'refs/heads/indexnow-state'
def git(*args,data=None):
    return subprocess.check_output(['git',*args],input=data,text=True).strip()

def changes(old,current):
    return sorted(u for u in set(old)|set(current) if old.get(u)!=current.get(u))

def save(state,parent):
    blob=git('hash-object','-w','--stdin',data=json.dumps(state,indent=2,sort_keys=True)+'\n')
    tree=git('mktree',data='100644 blob '+blob+'\tstate.json\n')
    parents=['-p',parent] if parent else []
    rev=git('-c','user.name=github-actions[bot]','-c','user.email=41898282+github-actions[bot]@users.noreply.github.com','commit-tree',tree,*parents,'-m','IndexNow '+state['status'])
    git('push','origin',rev+':'+BRANCH)
    return rev

def live(url,expected):
    if not url.startswith(ROOT) or '/' in url[len(ROOT):] or '?' in url or '#' in url:
        raise ValueError('Outside personal site')
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'Cache-Control':'no-cache'}),timeout=12) as r:
            return r.status==200 and r.url==url and expected is not None and hashlib.sha256(r.read()).hexdigest()==expected
    except urllib.error.HTTPError as e:
        return e.code in (404,410) and expected is None
    except (TimeoutError,urllib.error.URLError):
        return False

def main():
    sha=git('rev-parse','HEAD')
    if git('ls-remote','origin','refs/heads/main').split()[0]!=sha:
        print('Superseded by newer main. Skipped.')
        return
    current=json.loads(Path('manifest.json').read_text())
    parent=None
    old={}
    if git('ls-remote','origin',BRANCH):
        git('fetch','--no-tags','origin',BRANCH)
        parent=git('rev-parse','FETCH_HEAD')
        last=json.loads(git('show',parent+':state.json'))
        old=last['pages']
        if last['status']=='pending':
            print('::warning::Earlier receipt unknown. Reserved URLs will not be resent.')
    urls=changes(old,current)
    if not urls:
        print('No changed canonical URLs; IndexNow skipped.')
        return
    keyfile,=[p for p in Path('_site').glob('*.txt') if p.name!='robots.txt']
    key=keyfile.stem
    keyurl=ROOT+keyfile.name
    checks={u:current.get(u) for u in urls}
    for file in [keyfile,Path('_site/sitemap.xml')]:
        checks[ROOT+file.name]=hashlib.sha256(file.read_bytes()).hexdigest()
    for delay in (0,5,10,20,35,60):
        time.sleep(delay)
        checks={u:h for u,h in checks.items() if not live(u,h)}
        if not checks: break
        print('Waiting for Pages:',*checks,flush=True)
    if checks:
        print('::warning::Live files differ from deployment. No POST sent.')
        return
    payload=dict(host=urlsplit(ROOT).hostname,key=key,keyLocation=keyurl,urlList=urls)
    request=urllib.request.Request('https://api.indexnow.org/indexnow',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json; charset=utf-8'},method='POST')
    dates={node[0].text:node[1].text for node in ET.parse('_site/sitemap.xml').getroot()}
    state=dict(pages=current,dates=dates,commit=sha,urls=urls,status='pending')
    parent=save(state,parent)
    print('IndexNow changes:',*urls,flush=True)
    try:
        with urllib.request.urlopen(request,timeout=30) as r:
            status=r.status
    except urllib.error.HTTPError as e:
        status=e.code
    except (TimeoutError,urllib.error.URLError,OSError) as e:
        print('::warning::IndexNow receipt unknown. No automatic resend.',e)
        return
    print('IndexNow HTTP',status,'URLs:',len(urls),flush=True)
    state['status']='HTTP '+str(status)
    if status not in (200,202):
        print('::warning::Check IndexNow response before any retry. Pages remains deployed.')
    save(state,parent)

if __name__=='__main__':
    main()
