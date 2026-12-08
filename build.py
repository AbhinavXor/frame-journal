"""Generate the static FRAME publication and isolated Google Sites embeds."""
from html import escape
from pathlib import Path
from datetime import date
import json, re, shutil, tempfile, math

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'dist'
CATEGORIES = ('Architecture', 'Interiors', 'Design', 'Culture', 'Travel')

def load_stories():
    records = json.loads((ROOT / 'content/stories.json').read_text(encoding='utf-8'))
    seen = set()
    for story in records:
        slug = story['slug']
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug) or slug in seen:
            raise ValueError(f'Invalid or duplicate slug: {slug}')
        seen.add(slug)
        if story['category'] not in CATEGORIES or not re.fullmatch(r'[a-z0-9-]+\.jpg', story['image']) or not (ROOT/'assets'/story['image']).is_file():
            raise ValueError(f'Invalid category or image: {slug}')
        date.fromisoformat(story['date'])
        if not all(isinstance(story[k], str) and story[k].strip() for k in ('title','deck','alt')) or not isinstance(story['minutes'],int) or story['minutes']<1 or not story['body'] or not all(isinstance(p,str) and p.strip() for p in story['body']):
            raise ValueError(f'Invalid content: {slug}')
        story['minutes'] = max(1, math.ceil(sum(len(p.split()) for p in story['body']) / 200))
    if len(records)<3: raise ValueError('At least three stories required')
    return records

E = escape

def url(story, prefix=''):
    return f'{prefix}stories/{story["slug"]}.html'

def image(story, prefix='', hero=False):
    attrs = 'class="hero-image" fetchpriority="high"' if hero else 'loading="lazy" decoding="async"'
    height = 512
    return f'<img {attrs} src="{prefix}assets/{E(story["image"])}" alt="{E(story["alt"])}" width="512" height="{height}">'

def head(title, desc, prefix='', body_class=''):
    # No third-party scripts, inline script or tracking. Frame embedding intentionally allowed.
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)} | FRAME Journal</title><meta name="description" content="{E(desc)}">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'">
<link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{prefix}style.css"><script src="{prefix}grid.js" defer></script></head><body class="{body_class}"><a class="skip" href="#main">Skip to content</a>'''

def header(prefix='', active=''):
    nav = ''.join(f'<li><a href="{prefix}categories/{c.lower()}.html"'+(' aria-current="page"' if active==c else '')+f'>{c}</a></li>' for c in CATEGORIES)
    return f'''<header class="site-header wrap" id="top"><div class="topline"><span class="eyebrow">Independent publication / Edition 01</span><a class="small-link" href="{prefix}about.html">About ↗</a></div><div class="header-main"><a href="{prefix}index.html" class="masthead" aria-label="FRAME Journal home">FRAME.</a><button class="nav-toggle" type="button" aria-controls="primary-nav" aria-expanded="false"><span class="nav-toggle-label">Menu</span><span class="nav-toggle-icon" aria-hidden="true"></span></button><nav id="primary-nav" class="nav" aria-label="Main navigation"><ul>{nav}</ul><a class="small-link" href="{prefix}index.html#journal">Journal ↗</a></nav></div></header>'''

def footer(prefix='', embedded=False):
    external=' target="_blank" rel="noopener noreferrer"' if embedded else ''
    catlinks=''.join(f'<li><a href="{prefix}categories/{c.lower()}.html"{external}>{c}</a></li>' for c in CATEGORIES)
    return f'''<footer class="footer"><div class="wrap"><div class="footer-intro"><div><span class="eyebrow">A journal for the curious.</span><h2>See things differently.</h2></div><a class="small-link arrow" href="{prefix}index.html#journal"{external}>Explore the journal</a></div><div class="footer-grid"><div><h3>FRAME Journal</h3><p>Independent perspectives on spaces, objects and everyday life. An original editorial design study.</p></div><div><h3>Discover</h3><ul>{catlinks}</ul></div><div><h3>Information</h3><ul><li><a href="{prefix}about.html"{external}>Our story</a></li><li><a href="{prefix}editorial.html"{external}>Editorial policy</a></li><li><a href="{prefix}privacy.html"{external}>Privacy</a></li></ul></div></div><p class="footer-mark" aria-hidden="true">FRAME.</p><div class="footer-bottom"><span>© 2026 FRAME Journal · Independent portfolio concept</span><a href="#top">Back to top ↑</a></div></div></footer>'''

def card(story, i, prefix='', embedded=False):
    link=url(story,prefix); external=' target="_blank" rel="noopener noreferrer"' if embedded else ''
    return f'''<article class="story" data-story data-category="{E(story['category'])}" data-search-text="{E(story['title']+' '+story['deck']+' '+story['category'])}"><a class="image-link" href="{link}" aria-label="Read {E(story['title'])}"{external}>{image(story,prefix)}</a><div class="story-meta"><span class="eyebrow red">{i:02d} / {E(story['category'])}</span><span class="eyebrow muted">{story['minutes']} min read</span></div><h3><a href="{link}"{external}>{E(story['title'])}</a></h3><p>{E(story['deck'])}</p><a class="small-link arrow" href="{link}" aria-label="Read story: {E(story['title'])}"{external}>Read story</a></article>'''

def grid(stories, prefix='', embedded=False, title='The selection.', interactive=True):
    filters=''.join(f'<button type="button" class="filter" data-filter="{c}" aria-pressed="{str(c=="All").lower()}">{c}</button>' for c in ('All',*CATEGORIES))
    tools=f'''<div class="tools js-only"><div class="filters" role="group" aria-label="Filter by category">{filters}</div><form class="search" role="search"><label class="sr-only" for="story-search">Search stories</label><input id="story-search" data-search type="search" placeholder="Search stories" maxlength="100" autocomplete="off"></form></div><p class="sr-only" role="status" data-status></p><p class="empty" data-empty hidden>No matching stories. Try another search or category.</p>''' if interactive else ''
    return f'''<section class="section" id="journal" {'data-grid' if interactive else ''}><div class="section-head"><h2 class="section-title">{E(title)}</h2><span class="eyebrow red">Edition 01 / {len(stories):02d} stories</span></div>{tools}<div class="story-grid">{''.join(card(s,i,prefix,embedded) for i,s in enumerate(stories,1))}</div></section>'''

def home(stories):
    s=stories[0]
    return head('Independent editorial','Original perspectives on architecture, design, culture and travel.')+header()+f'''<main class="wrap" id="main"><section class="feature"><div class="feature-copy"><div class="section-label"><span class="eyebrow red">01 / The feature</span><span class="eyebrow muted">Winter 2026</span></div><h1 class="headline"><a href="{url(s)}">{E(s['title'])}</a></h1><p class="deck">{E(s['deck'])}</p><a class="small-link arrow feature-link" href="{url(s)}">Read the feature</a></div><a class="feature-visual" href="{url(s)}" aria-label="Read {E(s['title'])}"><img class="hero-image" fetchpriority="high" src="assets/feature.jpg" alt="A ceramic vessel and olive branches on a sunlit limestone ledge" width="1100" height="432"></a></section>{grid(stories[1:]+stories[:1])}</main>'''+footer()+'</body></html>'

def article(story, stories):
    p='../'; related=[s for s in stories if s!=story][:2]
    body=''.join(f'<p>{E(t)}</p>' for t in story['body'])
    return head(story['title'],story['deck'],p)+header(p)+f'''<main class="wrap article" id="main"><a class="small-link" href="{p}index.html#journal">← All stories</a><div class="eyebrow red">{E(story['category'])} / <time datetime="{E(story['date'])}">{E(story['date'])}</time> / {story['minutes']} min read</div><h1>{E(story['title'])}</h1><p class="deck">{E(story['deck'])}</p><figure>{image(story,p,True)}<figcaption>AI-generated editorial illustration of a fictional scene, created for FRAME.</figcaption></figure><div class="prose">{body}</div><div class="related">{grid(related,p,title='Continue reading.',interactive=False)}</div></main>'''+footer(p)+'</body></html>'

def category(c,stories):
    p='../'; return head(c,f'Explore FRAME stories about {c.lower()}.',p)+header(p,c)+f'<main class="wrap info" id="main"><h1>{c}.</h1>{grid([s for s in stories if s["category"]==c],p,title="Stories in this collection.",interactive=False)}</main>'+footer(p)+'</body></html>'

INFO = {'about':('About FRAME.',['FRAME is an independent editorial website concept exploring architecture, design, culture and travel through original short essays and AI-generated photorealistic editorial illustrations. It is a portfolio demonstration, not an established publication or commissioned client project.','The website is designed around restrained typography, generous space and a clear hierarchy of editorial material. Its blog grid and footer are reusable components, with a separate implementation guide for Google Sites.']), 'editorial':('Editorial policy.',['All sample articles are original illustrative content. The accompanying images are AI-generated illustrations of fictional scenes, not documentary photographs or depictions of verified real destinations.','No paid endorsements, external social accounts or client outcomes are represented. The content can be replaced with verified publication material before a real launch.']), 'privacy':('Privacy.',['The standalone website has no analytics, accounts, advertising trackers or contact form. Search and category selection happen in the browser without sending your query to a backend.','Your hosting provider may maintain routine request logs. Google Sites, if used to host or embed this content, operates under its own privacy and access policies.'])}

def write(root,name,text):
    f=root/name; f.parent.mkdir(parents=True,exist_ok=True); f.write_text(text,encoding='utf-8')

def build():
    stories=load_stories()
    with tempfile.TemporaryDirectory(prefix='frame-build-',dir=ROOT) as tmp:
        dest=Path(tmp)/'site';dest.mkdir();shutil.copytree(ROOT/'assets',dest/'assets');shutil.copy2(ROOT/'src/style.css',dest/'style.css');shutil.copy2(ROOT/'src/grid.js',dest/'grid.js')
        write(dest,'index.html',home(stories))
        for s in stories:write(dest,f'stories/{s["slug"]}.html',article(s,stories))
        for c in CATEGORIES:write(dest,f'categories/{c.lower()}.html',category(c,stories))
        for slug,(title,paragraphs) in INFO.items():write(dest,f'{slug}.html',head(title,paragraphs[0])+header()+f'<main class="wrap info" id="main"><h1>{E(title)}</h1><div class="prose">'+''.join(f'<p>{E(p)}</p>' for p in paragraphs)+'</div></main>'+footer()+'</body></html>')
        write(dest,'embeds/blog-grid.html',head('Blog grid','Embeddable FRAME story grid.','../','embed')+f'<main class="wrap" id="main"><h1 class="sr-only">FRAME story grid</h1>{grid(stories,"../",True)}</main></body></html>')
        write(dest,'embeds/footer.html',head('Footer','Embeddable FRAME footer.','../','embed')+'<main id="main"><div id="top"></div><h1 class="sr-only">FRAME footer</h1>'+footer('../',True)+'</main></body></html>')
        write(dest,'robots.txt','User-agent: *\nAllow: /\n');write(dest,'.nojekyll','')
        if OUT.exists():shutil.rmtree(OUT)
        shutil.move(str(dest),OUT)
    print(f'Built {len(list(OUT.rglob("*.html")))} HTML pages into dist/')

if __name__=='__main__':build()
