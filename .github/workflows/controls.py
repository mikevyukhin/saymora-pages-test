from pathlib import Path
import re,shutil
from xml.etree import ElementTree
from urllib.parse import urlsplit
root=Path('_site')
for ext in ['css','js']:
    name='controls.'+ext
    shutil.copyfile(Path(__file__).with_name(name),root/'assets'/name)
def svg(path,cls=''):
    return f'<svg class="{cls}" aria-hidden="true" viewBox="0 0 24 24"><path d="{path}"/></svg>'
def arrow(url):
    return svg('M6 18 18 6M7 6h11v11' if url.startswith('https://') else 'M12 5v14m-6-6 6 6 6-6' if url.startswith('#') else 'M5 12h14m-6-6 6 6-6 6','sm-arrow')
album=svg('M4.5 7h15v12h-15zM8 4h8M8 11h8M8 15h5')
movie=svg('M4.5 6.5h15v11h-15zM10 9l5 3-5 3z')
note=svg('M9 17V6l10-2v11M9 17a3 2.5 0 1 1-6 0 3 2.5 0 1 1 6 0M19 15a3 2.5 0 1 1-6 0 3 2.5 0 1 1 6 0')
logo='<img alt="" src="/assets/platforms/yandex.svg">'
def controls(m):
    native,links=m.groups()
    items=re.findall(r'<a [^>]*href="([^"]+)">([^<]+?) [↗↓→]</a>',links)
    assert len(items)==links.count('<a ')>=2
    url,text=items[0]
    player=''
    icon=svg('M3 5h18v14H3z M10 9l5 3-5 3z','sm-video')
    if native:
        icon=logo
        n=int(re.search(r'0:(\d+)',native)[1])
        player=f'''<div class="sm-player" hidden><button type="button" aria-label="Воспроизвести фрагмент">{svg('M8 5l11 7-11 7z')}</button>
<div class="sm-player-text"><div class="sm-player-heading"><span>Фрагмент песни</span><strong>0:00 / 0:{n}</strong></div>
<div class="sm-player-track"><input type="range" min="0" max="{n}" step="any" value="0" aria-label="Позиция воспроизведения"></div></div></div>'''
    rows=''
    for u,t in items[1:]:
        symbol=album if u.startswith('#') else note if '/tracks/' in u else movie
        rows+=f'<a class="sm-control-row" href="{u}">{symbol}<span>{t}</span>{arrow(u)}</a>'
    return f'<div class="sm-listen-module">{native or ""}{player}<a class="sm-platform-link" href="{url}">{icon}<span>{text}</span>{arrow(url)}</a><div class="sm-control-rows">{rows}</div></div>'
def links(m):
    tag,url,body=m.groups()
    if 'sm-arrow' in body:return m[0]
    if 'release-link sr-cta' in tag:
        if 'music.yandex.ru' in url and '<img' not in body:
            tag=tag.replace('sr-cta','sr-cta sm-platform-link')
            body=logo+'<span>'+body+'</span>'
        body+=arrow(url)
    elif 'class="release-link"' in tag: body+=arrow(url)
    else: body=re.sub(r'\s*[↗↓→]',lambda _:arrow(url),body)
    return tag+body+'</a>'
for loc in ElementTree.parse(root/'sitemap.xml').findall('.//{*}loc'):
    path=urlsplit(loc.text).path
    f=root/(path[1:]+('index.html' if path.endswith('/') else ''))
    s=f.read_text()
    if re.fullmatch('/(tracks|video)/[^/]+/',path):
        s,count=re.subn(r'(<p class="tag">Фрагмент песни · 0:\d+</p><audio controls [^>]*></audio>)?<div class="links">(<a class="listen-direct".*?)</div>',controls,s)
        assert count==1 and ('sm-player-track' in s)==path.startswith('/tracks/'),path
        s=re.sub(r'<style>\.links a\.listen-direct[^<]+</style>','',s)
    s=re.sub(r'(<a [^>]*?href="([^"]+)"[^>]*>)(.*?)</a>',links,s,flags=re.S)
    extra='<script defer src="/assets/controls.js"></script>' if path.startswith('/tracks/') else ''
    s=s.replace('</head>','<link rel="stylesheet" href="/assets/controls.css">'+extra+'</head>')
    f.write_text(s)
