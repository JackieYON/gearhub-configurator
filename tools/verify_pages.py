#!/usr/bin/env python3
from pathlib import Path
from urllib.parse import urljoin,unquote
from html.parser import HTMLParser
import json,sys
from sync_upstream import references
ROOT=Path(__file__).resolve().parents[1];SITE=ROOT/'docs'
missing=[];count=0
for file in SITE.rglob('*'):
 if not file.is_file():continue
 path=file.relative_to(SITE).as_posix();count+=1
 for target in references(path,file.read_bytes()):
  if not (SITE/target).exists():missing.append((path,target))
class HTML(HTMLParser):
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  ref=d.get('src') or (d.get('href') if tag=='link' else None)
  if not ref or ref.startswith(('https:','data:')):return
  for base in ['https://example.test/','https://example.test/yari-pro-configurator/']:
   target=urljoin(base,ref)
   assert target.startswith(base),(base,ref)
   rel=unquote(target[len(base):].split('?')[0])
   assert (SITE/rel).exists(),rel
HTML().feed((SITE/'index.html').read_text())
assert (SITE/'.nojekyll').exists()
assert 'https://hm.baidu.com/hm.js' not in (SITE/'index.html').read_text()
main=(SITE/'js/index.4aba2a79.js').read_text()
assert 'o.length===65&&o[0]===0' in main
assert 'G4="/"' not in main
if missing:
 print('Missing referenced static assets:',len(missing))
 for source,target in missing[:25]:print(source,'->',target)
 sys.exit(1)
print('Passed:',count,'files; recursive static references; root and project Pages URLs; built-in fix; no Baidu loader.')
