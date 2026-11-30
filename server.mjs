import http from 'node:http';
import {readFile,stat} from 'node:fs/promises';
import {resolve,extname,sep} from 'node:path';
import {fileURLToPath} from 'node:url';
const root=fileURLToPath(new URL('./public/',import.meta.url));
const port=Number(process.env.PORT||8080);const key=process.env.WISPR_API_KEY?.trim();
const types={'.html':'text/html; charset=utf-8','.js':'application/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.svg':'image/svg+xml','.glb':'model/gltf-binary','.png':'image/png','.jpg':'image/jpeg','.ico':'image/x-icon'};
const json=(res,status,data)=>{res.writeHead(status,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store'});res.end(JSON.stringify(data))};
async function exists(path){try{return (await stat(path)).isFile()}catch{return false}}
const server=http.createServer(async(req,res)=>{try{const url=new URL(req.url,'http://localhost');res.setHeader('X-Content-Type-Options','nosniff');res.setHeader('Referrer-Policy','no-referrer');
 if(url.pathname==='/api/config'&&req.method==='GET')return json(res,200,{wisprConfigured:!!key,hasModel:await exists(resolve(root,'assets/farmer.glb'))});
 if(url.pathname==='/health'&&req.method==='GET')return json(res,200,{ok:true});
 if(url.pathname==='/api/transcribe'&&req.method==='POST'){
 if(!key)return json(res,503,{error:'Wispr API key is not configured. Use installed Flow or browser dictation.'});
 if(req.headers.origin){let origin;try{origin=new URL(req.headers.origin)}catch{return json(res,403,{error:'Invalid origin'})}if(origin.host!==req.headers.host)return json(res,403,{error:'Cross-origin request blocked'})}
 let size=0,chunks=[];for await(const chunk of req){size+=chunk.length;if(size>3_000_000){return json(res,413,{error:'Audio too large'})}chunks.push(chunk)}let data;try{data=JSON.parse(Buffer.concat(chunks).toString())}catch{return json(res,400,{error:'Invalid JSON'})}const {audio,language}=data;if(typeof audio!=='string'||audio.length<60||!/^UklGR[a-zA-Z0-9+/=]+$/.test(audio)||!['te','hi','en'].includes(language))return json(res,400,{error:'Invalid WAV or language'});
 try{const upstream=await fetch('https://platform-api.wisprflow.ai/api/v1/dash/api',{method:'POST',headers:{Authorization:`Bearer ${key}`,'Content-Type':'application/json'},body:JSON.stringify({audio,language:[language],context:{dictionary_context:['Kisan Saathi','quintal','paddy','maize','procurement']}}),signal:AbortSignal.timeout(30000)});if(!upstream.ok)return json(res,502,{error:`Wispr API returned ${upstream.status}`});const out=await upstream.json();return json(res,200,{text:String(out.text||''),source:'wispr'})}catch{return json(res,502,{error:'Wispr connection unavailable'})}}
 if(req.method!=='GET'&&req.method!=='HEAD')return json(res,405,{error:'Method not allowed'});let pathname=decodeURIComponent(url.pathname);if(pathname==='/')pathname='/index.html';const file=resolve(root,'.'+pathname);if(!file.startsWith(resolve(root)+sep))return json(res,403,{error:'Forbidden'});if(!await exists(file))return json(res,404,{error:'Not found'});const bytes=await readFile(file);res.writeHead(200,{'Content-Type':types[extname(file)]||'application/octet-stream','Cache-Control':'no-cache'});res.end(req.method==='HEAD'?undefined:bytes);
 }catch{return json(res,500,{error:'Server error'})}});
server.listen(port,'0.0.0.0',()=>console.log(`Kisan Saathi listening on http://localhost:${port}`));
