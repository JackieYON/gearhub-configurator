#!/usr/bin/env python3
"""Download same-origin static assets referenced by the public GearHub entry point."""
import argparse, concurrent.futures, hashlib, json, re, time, urllib.request, urllib.parse, threading
import requests
LOCAL=threading.local()
from pathlib import Path, PurePosixPath
BASE='https://qmk.top/v4/'
ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/'docs'
EXT=r'(?:js|css|json|png|jpe?g|webp|gif|svg|ico|woff2?|ttf|otf|wasm|mp3|wav|ogg)'
QUOTED=re.compile(r'''["']([^"'\n<>]+?\.'''+EXT+r''')(?:\?[^"'\n]*)?["']''',re.I)
CSS=re.compile(r'url\(\s*["\']?([^\s)"\']+)["\']?\s*\)',re.I)
def references(path,data):
 if Path(path).suffix not in ('.js','.css','.html','.json'):return set()
 text=data.decode('utf-8',errors='replace');refs=set()
 for ref in [*QUOTED.findall(text),*CSS.findall(text)]:
  ref=ref.replace('\\','/')
  ref=re.sub('/+','/',ref) if '://' not in ref else ref
  if ref.startswith(('data:','http:','https:','//')) or any(c in ref for c in '${}*`'):continue
  if not re.search(r'\.'+EXT+r'$',ref,re.I):continue
  # Bare library names and desktop-only config files aren't web assets.
  if '/' not in ref and not re.fullmatch(r'[a-f0-9]{8}\.js',ref):continue
  url=urllib.parse.urljoin(BASE+path,ref)
  if not url.startswith(BASE):continue
  target=urllib.parse.unquote(url[len(BASE):].split('?')[0])
  if '..' in PurePosixPath(target).parts:continue
  refs.add(target)
 return refs

def fetch(path):
 dest=SITE/path
 if dest.exists():return path,dest.read_bytes(),None
 url=urllib.parse.urljoin(BASE,urllib.parse.quote(path,safe='/@'))
 for attempt in range(3):
  try:
   if not hasattr(LOCAL,'session'):
    LOCAL.session=requests.Session()
    LOCAL.session.headers['User-Agent']='Mozilla/5.0 (static configurator backup)'
   response=LOCAL.session.get(url,timeout=(10,20))
   response.raise_for_status()
   data=response.content
   if len(data)>40_000_000:raise ValueError('Asset exceeds 40MB limit')
   content=response.headers.get('Content-Type','')
   if path.endswith(('.js','.css','.json')) and 'text/html' in content:raise ValueError('HTML response instead of asset')
   dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
   return path,data,None
  except Exception as e:
   if attempt==2:return path,None,str(e)
   time.sleep(.5*(attempt+1))

def main():
 todo={'index.html','js/index.4aba2a79.js'};seen=set();manifest=[];failed={};size=0
 with concurrent.futures.ThreadPoolExecutor(max_workers=24) as pool:
  while todo:
   batch=sorted(todo-seen);todo=set()
   if not batch:break
   seen.update(batch)
   print('Downloading batch',len(batch),'known assets',len(seen),flush=True)
   for future in concurrent.futures.as_completed([pool.submit(fetch,p) for p in batch]):
    path,data,error=future.result()
    if error:failed[path]=error;continue
    size+=len(data)
    if size>750_000_000:raise RuntimeError('Snapshot exceeds 750MB limit')
    manifest.append({'path':path,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)})
    todo.update(references(path,data)-seen)
    if len(manifest)%100==0:print('Saved',len(manifest),'assets;',round(size/1e6,1),'MB',flush=True)
 (ROOT/'upstream-manifest.json').write_text(json.dumps({'origin':BASE,'assets':sorted(manifest,key=lambda x:x['path']),'failed':failed},indent=2)+'\n')
 print('Done:',len(manifest),'assets;',round(size/1e6,1),'MB;',len(failed),'failures',flush=True)
 for path,error in list(failed.items())[:20]:print(path,error,flush=True)
if __name__=='__main__':main()
