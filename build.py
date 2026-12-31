"""Run from repository root. Only publish files explicitly built here."""
from pathlib import Path
import hashlib, html, json, re, shutil, subprocess
import xml.etree.ElementTree as ET
from datetime import datetime
from zoneinfo import ZoneInfo
import markdown
from markdown.extensions.toc import slugify_unicode

base = 'https://shuitablip.github.io/'
invite = 'https://lanlan.shulangyun.com/?aff=GitHub#/register?code=HA2iAOlR'

def invite_button(label):
    return (f'<a class="invite" href="{html.escape(invite)}" target="_blank" '
            f'rel="sponsored noopener noreferrer" aria-label="{label}（推广邀请，在新标签页打开）">'
            f'{label}<span aria-hidden="true">↗</span></a>')

out = Path('_site')
out.mkdir(exist_ok=True)
escape = html.escape
def date_of(*files):
    t = subprocess.check_output(['git','log','-1','--format=%ct','--',*files],text=True).strip()
    return datetime.fromtimestamp(int(t),ZoneInfo('Asia/Shanghai')).date().isoformat()

previous = {}
state = subprocess.run(['git','show','refs/remotes/origin/indexnow-state:state.json'],capture_output=True,text=True)
if state.returncode == 0:
    previous = json.loads(state.stdout)

key, = [p for p in Path('.').glob('*.txt') if re.fullmatch('[a-zA-Z0-9]{16,32}', p.stem)]
assert key.read_bytes()==key.stem.encode()
for f in [key,Path('little.svg'),Path('big.svg'),Path('style.css'),*Path('.').glob('google*.html'),*Path('.').glob('CNAME')]:
    shutil.copy(f,out)
(out/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n')
pages = {}
def render(path,title,summary,body,modified):
    url = base+path
    nav_invite = '' if path else invite_button('直达树懒云')
    header_attr = '' if path else ' class="home-header"'
    code=f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · 树懒小站</title>
<meta name="description" content="{escape(summary)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/little.svg"><link rel="stylesheet" href="/style.css">
</head><body id="top"><header{header_attr}><a class="brand" href="/"><img src="/little.svg" width="50" height="50" alt="">树懒小站</a>
<nav><a href="/#guides">教程目录</a><a href="/subscription-guide.html#plans">套餐对比</a>{nav_invite}</nav></header>
<main>{body}</main>
<footer><span>树懒小站 &nbsp;·&nbsp; shuitablip</span><a href="#top">回到顶部 ↑</a></footer></body></html>'''
    assert not re.search(r'noindex|nofollow',code,re.I)
    data=code.encode()
    (out/(path or 'index.html')).write_bytes(data)
    digest=hashlib.sha256(data).hexdigest()
    if previous.get('pages',{}).get(url)==digest:
        modified=previous.get('dates',{}).get(url,modified)
    else:
        modified=max(modified,date_of('build.py'))
    pages[url]={'hash':digest,'date':modified}

entries = []
for p in sorted(Path('.').glob('*.md')):
    if p.name in ('README.md','LICENSE.md'): continue
    assert re.fullmatch('[a-z0-9-]+',p.stem) and p.stem not in ['index','404']
    meta,article=p.read_text().strip().split('\n\n',1)
    label,summary,first=map(str.strip,meta.split('|'))
    datetime.strptime(first,'%Y-%m-%d')
    heading,body=article.split('\n',1)
    assert heading.startswith('# ') and not re.search('^# ',body,re.M)
    title=heading[2:].strip()
    path=p.stem+'.html'
    art='little' if label=='选购指南' else 'big'
    modified=date_of(p.name)
    entries.append((first,path,art,escape(label),escape(title),escape(summary),modified))
    md=markdown.Markdown(extensions=['tables','toc'],extension_configs={'toc':{'slugify':slugify_unicode}})
    content=md.convert(body)
    illustration=p.with_suffix('.png')
    if f'src="./{illustration.name}"' in content:
        shutil.copyfile(illustration,out/illustration.name)
    if p.stem == 'clash-verge-mac-download':
        content=content.replace('树懒云</a>', '树懒云</a> <small>（推广链接，购买后我可能获得佣金）</small>', 1)
    content=re.sub(r'<a href="(https://lanlan\.shulangyun\.com/[^"]+)"',r'<a rel="sponsored" href="\1"',content)
    # Replace the repeated plan table with the same values laid out as two illustrated rows.
    def plans(table):
        cells=re.findall('<td[^>]*>(.*?)</td>',table.group(),re.S)
        if len(cells)!=8 or '小树芽' not in cells[0] or '大树芽' not in cells[4]: return table.group()
        return '<div id="plans">'+''.join(f'<div class="plan"><img src="/{pic}.svg" width="100" height="98" alt=""><div><strong>{cells[i].split()[-1]}</strong><b>{cells[i+1]} / 月</b><span>{cells[i+2]} / 月 · {cells[i+3]}设备</span></div></div>' for pic,i in [('little',0),('big',4)])+'</div>'
    content=re.sub('<table>.*?</table>',plans,content,flags=re.S)
    content=content.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
    toc=''.join(f'<a href="#{row["id"]}">{escape(row["name"])}</a>' for row in md.toc_tokens)
    render(path,title,summary,f'''<div class="layout"><article>
    <div class="meta"><a href="/#guides">← 教程目录</a>　/　{escape(label)}　·　{first}</div>
    <h1>{escape(title)}</h1>{content}
    <a class="back" href="/#guides">← 看其他教程</a></article>
    <aside><img src="/{art}.svg" alt="" width="130" height="126"><strong>本篇目录</strong>{toc}</aside></div>''',modified)

assert {'subscription-guide.html','clash-verge-connection-troubleshooting.html'} <= {x[1] for x in entries}
cards=''.join(f'''<a class="card {art}" href="/{path}"><span class="tag">{label}</span>
<img alt="" src="/{art}.svg" width="110" height="107">
<h3>{title}</h3><p>{summary}</p><div class="read">阅读教程 <span>→</span></div></a>''' for first,path,art,label,title,summary,modified in sorted(entries,reverse=True))
render('','节点订阅与 Clash Verge 教程','从每月流量估算到 Clash Verge 连接排查，按自己的情况找到合适的教程。',f'''
<section class="hero"><div><div class="kicker">✦　树懒的网络小手册</div>
<h1>订阅怎么选？<br>连不上怎么<span>办？</span></h1>
<p>和小树懒一起，算清每月流量，<br>一步步找出连接问题。</p>
<div class="hero-actions"><a class="button" href="#guides">挑一篇教程　↓</a>{invite_button('直达树懒云')}</div></div>
<div class="scene"><img src="/big.svg" alt="抱着大叶枝的大树懒"><img src="/little.svg" alt="捧着幼苗的小树懒"></div></section>
<section id="guides"><h2><i></i>教程目录</h2><div class="cards">{cards}
<section class="invite-panel">
<img src="/little.svg" width="96" height="93" alt="">
<div><h2>选好小树芽还是大树芽了？</h2>
<p>通过本站邀请链接注册并付费，我可能获得佣金。</p></div>
{invite_button('去树懒云注册')}</section></div></section>''',date_of('*.md','build.py'))

ns='http://www.sitemaps.org/schemas/sitemap/0.9'
root=ET.Element('urlset',xmlns=ns)
for url,entry in sorted(pages.items()):
    item=ET.SubElement(root,'url')
    ET.SubElement(item,'loc').text=url
    ET.SubElement(item,'lastmod').text=entry['date']
ET.indent(root)
ET.ElementTree(root).write(out/'sitemap.xml',encoding='utf-8',xml_declaration=True)
Path('manifest.json').write_text(json.dumps({url:v['hash'] for url,v in pages.items()},sort_keys=True))
print('Built:',*sorted(pages),sep='\n')
