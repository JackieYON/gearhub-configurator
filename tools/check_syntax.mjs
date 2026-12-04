import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
const root=new URL('../docs/',import.meta.url);
let count=0;
function visit(dir) {
 for(const entry of fs.readdirSync(dir,{withFileTypes:true})) {
  const file=path.join(dir,entry.name);
  if(entry.isDirectory())visit(file);
  else if(file.endsWith('.js')) {
   new vm.SourceTextModule(fs.readFileSync(file,'utf8'),{identifier:file});count++;
  }
 }
}
visit(root.pathname);
console.log('Parsed',count,'JavaScript modules without executing the editor.');
