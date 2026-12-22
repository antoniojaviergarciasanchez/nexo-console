const files=__FILES__;
const origin='http://labitid2.upct.es:5163';
const live=new Set(['/sick/network','/sick/boards']);
const allowed=new Set([...live,'/data/api/measurements','/data/api/series?range=1h&measurement=upct-it2-engine','/data/api/series?range=1h&measurement=cartagena-engine']);
const json=(body,status=200)=>new Response(JSON.stringify(body),{status,headers:{'content-type':'application/json; charset=utf-8','cache-control':'no-store'}});
export default {async fetch(request,env){
 const url=new URL(request.url);
 if(url.pathname==='/api/ingest'){
  if(request.method!=='POST')return json({error:'Método no permitido'},405);
  if(!env.NEXO_INGEST_TOKEN||request.headers.get('X-Nexo-Ingest-Key')!==env.NEXO_INGEST_TOKEN)return json({error:'No autorizado'},401);
  if(Number(request.headers.get('content-length'))>2000000)return json({error:'Payload excesivo'},413);
  let body;try{const text=await request.text();if(text.length>2000000)return json({error:'Payload excesivo'},413);body=JSON.parse(text);}catch{return json({error:'JSON no válido'},400);}
  if(!Array.isArray(body.entries)||body.entries.length>5||body.entries.some(e=>!e||!allowed.has(e.path)||(!e.error&&(!e.data||typeof e.data!=='object'))))return json({error:'Rutas o datos no válidos'},400);
  const now=Date.now();const statements=body.entries.map(e=>e.error?env.DB.prepare('DELETE FROM relay_snapshot WHERE path=?').bind(e.path):env.DB.prepare('INSERT INTO relay_snapshot(path,payload,received_at) VALUES (?,?,?) ON CONFLICT(path) DO UPDATE SET payload=excluded.payload,received_at=excluded.received_at').bind(e.path,JSON.stringify(e.data),now));
  if(statements.length)await env.DB.batch(statements);return json({ok:true,received_at:now});
 }
 if(!['GET','HEAD'].includes(request.method))return json({error:'Solo lectura'},405);
 if(url.pathname==='/api/connection')return json({upstream:origin,read_only:true,transport:'Puente HTTPS'});
 if(url.pathname==='/api/relay-status'){
  const row=await env.DB.prepare('SELECT received_at FROM relay_snapshot WHERE path=?').bind('/sick/network').first();const age=row?Date.now()-row.received_at:null;return json({connected:age!==null&&age<20000,last_received_at:row?.received_at??null,age_ms:age});
 }
 if(url.pathname.startsWith('/api/')){
  const path=url.pathname.slice(4);const query=new URLSearchParams();for(const key of ['range','measurement']){const value=url.searchParams.get(key);if(value)query.set(key,value);}
  const key=path+(query.size?'?'+query:'');if(!allowed.has(key))return json({error:'Este histórico o periodo no está incluido en el puente público.'},404);
  const row=await env.DB.prepare('SELECT payload,received_at FROM relay_snapshot WHERE path=?').bind(key).first();
  if(!row||Date.now()-row.received_at>(live.has(key)?20000:90000))return json({error:'Puente sin datos recientes. Comprueba que el equipo esté encendido y conectado.'},503);
  return new Response(row.payload,{headers:{'content-type':'application/json','cache-control':'no-store','X-Nexo-Received-At':String(row.received_at)}});
 }
 const file=files[url.pathname==='/'?'/index.html':url.pathname];if(!file)return new Response('No encontrado',{status:404});
 const body=Uint8Array.from(atob(file.body),c=>c.charCodeAt(0));return new Response(request.method==='HEAD'?null:body,{headers:{'content-type':file.type,'cache-control':url.pathname.startsWith('/assets/')?'public, max-age=86400':'no-cache','x-content-type-options':'nosniff'}});
}};
