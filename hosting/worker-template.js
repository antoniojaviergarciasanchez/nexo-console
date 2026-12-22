const files=__FILES__;
const origin='http://labitid2.upct.es:5163';
const allowed=new Set(['/sick/network','/sick/boards','/data/api/measurements','/data/api/series','/data/api/spectrum']);
const cache=new Map();
const json=(body,status=200)=>new Response(JSON.stringify(body),{status,headers:{'content-type':'application/json; charset=utf-8','cache-control':'no-store'}});
export default {async fetch(request){
 const url=new URL(request.url);
 if(!['GET','HEAD'].includes(request.method))return json({error:'Solo lectura'},405);
 if(url.pathname==='/api/connection')return json({upstream:origin,read_only:true});
 if(url.pathname.startsWith('/api/')){
  const path=url.pathname.slice(4);if(!allowed.has(path))return json({error:'Ruta no disponible'},404);
  const query=new URLSearchParams();for(const key of ['range','measurement']){const value=url.searchParams.get(key);if(value){if(value.length>100)return json({error:'Parámetro no válido'},400);query.set(key,value);}}
  const key=path+(query.size?'?'+query:'');const existing=cache.get(key);if(existing&&existing.until>Date.now())return new Response(existing.body,{headers:{'content-type':'application/json','cache-control':'no-store'}});
  try{const response=await fetch(origin+key,{headers:{Accept:'application/json'},redirect:'error',signal:AbortSignal.timeout(10000)});if(!response.ok)throw Error('Origen HTTP '+response.status);const body=await response.text();JSON.parse(body);if(cache.size>100)cache.clear();cache.set(key,{body,until:Date.now()+5000});return new Response(body,{headers:{'content-type':'application/json','cache-control':'no-store'}});}catch(e){return json({error:'Gateway no disponible: '+e.message},502);}
 }
 const file=files[url.pathname==='/'?'/index.html':url.pathname];if(!file)return new Response('No encontrado',{status:404});
 const body=Uint8Array.from(atob(file.body),c=>c.charCodeAt(0));return new Response(request.method==='HEAD'?null:body,{headers:{'content-type':file.type,'cache-control':url.pathname.startsWith('/assets/')?'public, max-age=86400':'no-cache','x-content-type-options':'nosniff'}});
}};
