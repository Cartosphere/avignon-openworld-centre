// node demarrer.mjs puis http://127.0.0.1:8791/
import http from 'node:http';import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
const R=path.dirname(fileURLToPath(import.meta.url)),T={'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.json':'application/json','.glb':'model/gltf-binary','.png':'image/png','.webp':'image/webp'};
http.createServer((q,r)=>{let p=path.normalize(path.join(R,decodeURIComponent(new URL(q.url,'http://x').pathname)));if(p.endsWith(path.sep))p+='index.html';if(!p.startsWith(R)||!fs.existsSync(p)||fs.statSync(p).isDirectory()){r.writeHead(404);return r.end()}
r.writeHead(200,{'Content-Type':T[path.extname(p)]||'application/octet-stream','Cache-Control':'no-cache'});fs.createReadStream(p).pipe(r)}).listen(8791,'127.0.0.1',()=>console.log('Avignon : http://127.0.0.1:8791/'));
