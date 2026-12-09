"""Validate built routes, fragments, metadata and resource boundaries."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit,unquote
import json,os,re,sys,xml.etree.ElementTree as ET
generic_variant=os.environ.get('PUBLIC_SITE_VARIANT','generic').strip().lower()=='generic'
generic_ip_re=re.compile(r'(?<![0-9.])(?:10\.(?:\d{1,3}\.){2}\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})(?![0-9.])')
def _load_leak_patterns():
 out=['.internal']
 raw=os.environ.get('RELAYHALL_WEBSITE_LEAK_PATTERNS','').strip()
 if raw:
  data=json.loads(raw)
  if isinstance(data,list):out.extend(str(x) for x in data if x)
 elif Path('.website-leak-patterns.local.json').is_file():
  data=json.loads(Path('.website-leak-patterns.local.json').read_text())
  if isinstance(data,list):out.extend(str(x) for x in data if x)
 return out
leak_patterns=_load_leak_patterns()

root=Path(sys.argv[1] if len(sys.argv)>1 else 'dist').resolve()
class Page(HTMLParser):
 def __init__(self):
  super().__init__(); self.ids=set(); self.links=[]; self.assets=[]; self.meta={}; self.h1=0; self.lang=None; self.images=[]; self.canonical=None
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if a.get('id'): self.ids.add(a['id'])
  if tag=='html': self.lang=a.get('lang')
  if tag=='h1': self.h1+=1
  if tag=='a' and 'href' in a:self.links.append(a['href'])
  if tag=='meta':self.meta[a.get('name',a.get('property',''))]=a.get('content','')
  if tag=='img':self.images.append(a)
  if tag in ['img','script','iframe','source','audio','video'] and a.get('src'):self.assets.append(a['src'])
  if tag=='link':
   if a.get('rel')=='canonical': self.canonical=a.get('href')
   if a.get('rel') in ['stylesheet','preload','icon']:self.assets.append(a.get('href',''))
pages={}; errors=[]; count=0
for p in root.rglob('*.html'):
 if not p.is_file():continue
 page=Page(); page.feed(p.read_text());pages[p]=page
def resolve(url,current):
 u=urlsplit(url)
 if u.scheme or u.netloc:
  if u.netloc not in ['relayhall.com','www.relayhall.com']:return None
 path=unquote(u.path)
 target=root/path.lstrip('/') if path.startswith('/') else current.parent/path if path else current
 if target.is_dir():target=target/'index.html'
 return target.resolve(),unquote(u.fragment)
for p,a in pages.items():
 name=str(p.relative_to(root))
 if a.h1!=1:errors.append(f'{name}: expected one h1, found {a.h1}')
 if a.lang!='en':errors.append(f'{name}: missing language')
 for key in ['description','og:title','og:description','og:image','og:image:alt','twitter:card']:
  if not a.meta.get(key):errors.append(f'{name}: missing {key}')
 if generic_variant and (not a.canonical or not a.canonical.startswith('https://relayhall.com/')):errors.append(f'{name}: wrong canonical')
 if not generic_variant and (not a.canonical or not a.canonical.startswith('https://')):errors.append(f'{name}: wrong canonical')
 if 'main-content' not in a.ids or '#main-content' not in a.links:errors.append(f'{name}: skip link missing')
 for im in a.images:
  if 'alt' not in im:errors.append(f'{name}: image has no alt attribute')
 for url in a.links+a.assets+[a.meta.get('og:image','')]:
  count+=1; result=resolve(url,p)
  if result:
   target,fragment=result
   if not target.is_relative_to(root):errors.append(f'{name}: escaping local path {url}')
   elif not target.exists():
    if not (url.startswith('/video/') and url.endswith('.mp4')):errors.append(f'{name}: missing {url}')
   elif fragment and target in pages and fragment not in pages[target].ids:errors.append(f'{name}: missing fragment {url}')
 for url in a.assets:
  u=urlsplit(url)
  if u.netloc and u.netloc not in ['relayhall.com','stats.relayhall.com']:errors.append(f'{name}: external resource {url}')
 if p.name!='404.html' and '/news/2026-09-0' not in '/'+name:
  text=p.read_text()
  for stale in ['Docs — coming soon','holds only its licence','screenshots coming soon','the repository fills','the owner-facing capture features are in progress','No beta tag or GitHub Release','no published version tag','no published tag or stable release','Compose v2.20','release notes once the doors open']:
   if stale in text:errors.append(f'{name}: stale copy {stale}')
 text_all=p.read_text()
 if generic_variant:
  for m in generic_ip_re.finditer(text_all):errors.append(f'{name}: private IPv4 {m.group(0)}')
  for leak in leak_patterns:
   if leak in text_all:errors.append(f'{name}: internal reference {leak}')
rss=ET.parse(root/'rss.xml').getroot();items=rss.findall('./channel/item')
expected_posts=sorted((r.name for r in Path('src/content/news').glob('*.md')),reverse=True)
if len(items)!=len(expected_posts):errors.append('RSS post count differs from news collection')
if not items or not items[0].findtext('link','').endswith('/news/'+Path(expected_posts[0]).stem+'/'):errors.append('RSS newest post missing')
if errors:
 print('\n'.join(errors));raise SystemExit(1)
print(f'PASS: {len(pages)} HTML pages, {count} link/resource references, metadata, basic accessibility structure, resource boundaries and {len(items)} RSS entries')
