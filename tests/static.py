"""Check generated pages, local assets, anchor targets and accessible basics."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import sys
ROOT=Path(__file__).resolve().parents[1]/'dist'
class Page(HTMLParser):
    def __init__(self,text):
        super().__init__();self.ids=set();self.links=[];self.h1=0;self.errors=[];self.feed(text)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            if a['id'] in self.ids:self.errors.append(f'duplicate id {a["id"]}')
            self.ids.add(a['id'])
        if tag=='h1':self.h1+=1
        if tag=='img' and not a.get('alt'):self.errors.append('Missing alt')
        if tag=='a' and a.get('target')=='_blank' and 'noopener' not in a.get('rel',''):self.errors.append('Unsafe new tab')
        for key in ('href','src'):
            if key in a:self.links.append(a[key])
pages={p:Page(p.read_text()) for p in ROOT.rglob('*.html')};errors=[];count=0
assert len(pages)>=17, 'Missing generated pages'
for p,page in pages.items():
    if page.h1!=1:errors.append(f'{p.name}: expected one h1')
    errors.extend(f'{p.name}: {e}' for e in page.errors)
    for link in page.links:
        u=urlsplit(link)
        if u.scheme or u.netloc:errors.append(f'Unexpected external dependency: {link}');continue
        target=(p.parent/unquote(u.path)).resolve() if u.path else p
        count+=1
        if not target.is_relative_to(ROOT) or not target.is_file():errors.append(f'{p.name}: broken {link}')
        elif u.fragment and target in pages and unquote(u.fragment) not in pages[target].ids:errors.append(f'{p.name}: missing anchor {link}')
if errors:sys.exit('\n'.join(errors))
print(f'PASS: {len(pages)} pages, {count} local references, unique IDs, headings, image alt and link safety.')
