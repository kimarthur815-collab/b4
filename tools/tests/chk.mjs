import fs from 'fs'; import vm from 'vm';
for(const f of process.argv.slice(2)) try{ new vm.SourceTextModule(fs.readFileSync(f,'utf8'),{identifier:f}); console.log('ok',f); }catch(e){ console.log(f,e.message); }
