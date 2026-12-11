import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const html=fs.readFileSync(new URL('../docs/index.html',import.meta.url),'utf8');
const mapping=JSON.parse(html.match(/<script type="importmap"[^>]*>(.*?)<\/script>/s)[1]);
const entry=html.match(/<script type="module"[^>]*src="([^"]+)"/)[1];
assert.ok(html.indexOf('type="importmap"')<html.indexOf('type="module"'));
assert.ok(html.indexOf('src="./startup-status.js')<html.indexOf('type="module"'));
for(const base of ['https://example.test/','https://example.test/gearhub-configurator/']) {
 const entryUrl=new URL(entry,base).href;
 const imports=new Map(Object.entries(mapping.imports).map(([k,v])=>[new URL(k,base).href,new URL(v,base).href]));
 const chunk=new URL('./js/61d66149.js',base);
 const backref=new URL('./index.4aba2a79.js',chunk).href;
 assert.notEqual(entryUrl,backref,'Unmapped URLs would evaluate the app twice');
 assert.equal(imports.get(backref),entryUrl,'Lazy chunks and HTML must share one app module');
}
const listeners={},nodes=new Map(),timers=new Map();let timerId=0;
function element(tag) {
 return {tagName:tag,style:{},textContent:'',children:[],setAttribute(){},
  append(...children){this.children.push(...children);for(const c of children)if(c.id)nodes.set(c.id,c);},
  remove(){nodes.delete(this.id);}};
}
const document={body:element('body'),getElementById:id=>nodes.get(id),createElement:element};
const window={addEventListener:(name,handler)=>listeners[name]=handler};
const ctx=vm.createContext({window,document,location:{reload(){}},Error,
 setTimeout:fn=>{timers.set(++timerId,fn);return timerId;},clearTimeout:id=>timers.delete(id)});
vm.runInContext(fs.readFileSync(new URL('../docs/startup-status.js',import.meta.url),'utf8'),ctx);
listeners.unhandledrejection({reason:new Error('Failed to import module')});
assert.match(nodes.get('gearhub-startup-details').textContent,/Failed to import module/);
assert.ok(nodes.has('gearhub-startup-error'));
window.__gearhubStartupComplete();
assert.ok(!nodes.has('gearhub-startup-error'));assert.equal(timers.size,0);
console.log('Passed: canonical app module at root/project URLs; diagnostics before startup; real error visibility; completion cleanup.');
