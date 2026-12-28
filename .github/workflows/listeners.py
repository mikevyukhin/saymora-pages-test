"""Apply after existing patches. Keep the archive sources intact."""
from pathlib import Path
from xml.etree import ElementTree
from urllib.parse import urlsplit
import re
root=Path('_site')
ep='https://music.yandex.ru/album/45138603'
channel='https://www.youtube.com/@saymoramusic'
tracks={'ya-na-polchasa':158746936,'ya-perezvonyu':158746938,'iskry-po-kozhe':158746940,
        'naoborot':158746942,'tantsuy-so-mnoy':158746944,'uzhe-svetlo':158746946}
def once(s,a,b):
    assert s.count(a)==1,(path,a)
    return s.replace(a,b)
loader="""// Keep each static fallback visible until its own shader has drawn.
const objects=[...flows,hero], frames=new Map(), started=new Set()
let pending=0
function draw(){pending=0;frames.forEach(render=>render())}
function tick(){if(!pending)pending=requestAnimationFrame(draw)}
function activate(e){
 const imgs=[...e.querySelectorAll('img[data-src]')]
 for(const m of imgs)if(!m.hidden||!safe.matches){m.src=m.dataset.src;delete m.dataset.src}
 if(safe.matches||started.has(e))return
 started.add(e)
 prepare(e,objects.indexOf(e)).then(render=>{frames.set(e,render);render()})
 .catch(error=>{started.delete(e);console.warn(error.message)})
}
const nearby=new Set([hero])
if('IntersectionObserver' in window){
 const observer=new IntersectionObserver(entries=>{
  for(const item of entries){
   if(item.isIntersecting){nearby.add(item.target);activate(item.target)}
   else nearby.delete(item.target)
  }
 },{rootMargin:'65% 0px'})
 flows.forEach(e=>observer.observe(e))
}else flows.forEach(e=>nearby.add(e))
nearby.forEach(activate)
addEventListener('scroll',tick,{passive:true})
addEventListener('resize',tick)
safe.addEventListener('change',()=>{nearby.forEach(activate);tick()})
"""
analytics="""
  // Fixed catalog values only. No outbound query strings or visitor identifiers.
  const services={'music.yandex.ru':'yandex_music','music.youtube.com':'youtube_music',
    'www.youtube.com':'youtube','vk.ru':'vk','zvuk.com':'zvuk','www.deezer.com':'deezer',
    'music.amazon.com.au':'amazon_music','music.mts.ru':'kion','play.anghami.com':'anghami',
    't.me':'telegram','www.tiktok.com':'tiktok'};
  function platformClick(event){
    if(event.type==='auxclick' && event.button!==1)return;
    const link=event.target.closest('a[href]');
    if(!link || !Object.hasOwn(services,link.hostname))return;
    const path=link.pathname;
    const kind=path.startsWith('/shorts/')?'short':path.startsWith('/@')?'channel':
      path.includes('/track/')?'track':path.includes('/album/')?'album':
      path.startsWith('/artist/')?'artist':path.includes('playlist')?'playlist':'profile';
    gtag('event','platform_click',{music_service:services[link.hostname],destination_type:kind,
      page_type:'PAGE_KIND',track_slug:'TRACK_NAME',site_language:'LANGUAGE'});
  }
  document.addEventListener('click',platformClick,true);
  document.addEventListener('auxclick',platformClick,true);
"""
css='''<style>.links a.listen-direct{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:0 16px;border-radius:32px;background:#f6e6ce;color:#251411;text-decoration:none;font-size:15px;font-weight:600}.links a.listen-direct:focus-visible{outline:2px solid white;outline-offset:4px}</style>'''
pages=ElementTree.parse(root/'sitemap.xml').findall('.//{*}loc')
assert len(pages)==18
for loc in pages:
    path=urlsplit(loc.text).path
    f=root/(path[1:]+('index.html' if path.endswith('/') else ''))
    s=f.read_text()
    lang='en' if path.startswith('/en') else 'ru'
    key=path.strip('/').split('/')[-1]
    slug=key if key in tracks else 'none'
    if path in ['/','/en.html']:
        kind='home'
        s=once(s,'class="hero-cta" href="#music"',f'class="hero-cta" href="{ep}"')
        s=once(s,'На музыкальных площадках' if lang=='ru' else 'On streaming platforms','В Яндекс Музыке' if lang=='ru' else 'On Yandex Music')
        s=once(s,'M12 5v13m-5-5 5 5 5-5','M6 18 18 6M6 6h12v12')
    elif key=='about':
        kind='about'
        s=once(s,'Promise.all([...flows,hero].map(prepare))'+s.split('Promise.all([...flows,hero].map(prepare))')[1].split('</script>')[0],loader)
        def defer(m):
            tag=m[0]
            if 'bird.png' in tag:return tag
            lazy=tag.replace(' src=', ' data-src=')
            return lazy if 'hidden' in tag else lazy+'<noscript>'+tag+'</noscript>'
        s=re.sub(r'<img [^>]*src="/about/flow-v1/[^>]+>',defer,s)
        assert s.count('data-src="/about/flow-v1/')==9
    elif slug!='none':
        song=path.startswith('/tracks/')
        kind='track' if song else 'clip'
        url=ep+'/track/'+str(tracks[key]) if song else channel
        label='Слушать в Яндекс Музыке ↗' if song else 'Канал SAYMORA на YouTube ↗'
        s=once(s,'</head>',css+'</head>')
        mark='<div class="links">'
        assert mark in s
        s=s.replace(mark,mark+f'<a class="listen-direct" href="{url}">{label}</a>',1)
    else:kind='album' if key=='ne-po-planu' else 'videos'
    s=once(s,'document.head.appendChild(loader);','document.head.appendChild(loader);'+analytics.replace('PAGE_KIND',kind).replace('TRACK_NAME',slug).replace('LANGUAGE',lang))
    f.write_text(s)
