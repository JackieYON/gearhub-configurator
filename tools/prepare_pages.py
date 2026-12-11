#!/usr/bin/env python3
"""Apply the tested Yari compatibility correction to a pinned static snapshot."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/'docs'
p=SITE/'js/index.4aba2a79.js'
s=p.read_text()
old='let o=new Uint8Array(r.buffer);n.reportId!==0&&(o=o.slice(1)),i(o)'
new=('let o=new Uint8Array(r.buffer,r.byteOffset,r.byteLength);'
     'n.reportId!==0&&(o=o.slice(1)),'
     'n.reportId===0&&this.device.vendorId===12625&&this.device.productId===20541&&'
     'o.length===65&&o[0]===0&&(o=o.slice(1)),i(o)')
if new not in s:
 assert s.count(old)==1,'Upstream feature-report code changed; inspect before patching'
 s=s.replace(old,new)
# Keep the separate V5 upgrade path on the vendor site rather than at a Pages root.
# The captured V4 editor and its built-in device definitions work independently.
s=s.replace('G4="/"','G4="https://qmk.top/"')
s=s.replace('function Yh(){return Dt?Promise.resolve(void 0):mee??=cee()}',
            'function Yh(){return Promise.resolve(void 0)}')
old_company='else{let t="";return window?.location?.href?.includes("v4")?t="/company/company_"+e:t="company/company_"+e,t}'
new_company='else{return e==="Fantech"?new URL("../company/company_Fantech",import.meta.url).href:"https://qmk.top/company/company_"+e}'
if new_company not in s:
 assert s.count(old_company)==1,'Company asset path code changed'
 s=s.replace(old_company,new_company)
s=s.replace('if(bl)return;const g=window.__skin2PreloadSetToDone',
            'if(bl)return;window.__gearhubStartupComplete?.();const g=window.__skin2PreloadSetToDone')
p.write_text(s)
p=SITE/'index.html'  ;s=p.read_text()
s=s.replace('<title>GearHub</title>',"<title>Jackie's Yari Pro Configurator</title>")
s=re.sub(r'<script>\s*var _hmt.*?</script>','',s,flags=re.S)
revision='startup-fix-2'
# All chunks import this entry to share React and connection state. Map those
# imports to the same versioned URL used by the HTML, so it evaluates once.
s=re.sub(r'(<script type="module" crossorigin src="\./js/index\.4aba2a79\.js)(?:\?[^"\n]*)?("[^>]*></script>)',
         lambda m: m[1]+'?v='+revision+m[2],s)
if 'id="gearhub-module-map"' not in s:
 mapping='<script type="importmap" id="gearhub-module-map">{"imports":{"./js/index.4aba2a79.js":"./js/index.4aba2a79.js?v='+revision+'"}}</script>\n      '
 s=s.replace('<script type="module" crossorigin',mapping+'<script src="./startup-status.js?v='+revision+'"></script>\n      <script type="module" crossorigin',1)
p.write_text(s)
(SITE/'.nojekyll').touch()
print('Prepared static Pages files with built-in Yari report correction.')
