/* Modelo de datos compartido por la vista y las comprobaciones funcionales. */
(function(root){
 'use strict';
 const statusNames=['Correcto','Mantenimiento necesario','Fuera de especificación','Comprobación funcional','Fallo'];
 function validMapping(m){return !!m&&typeof m.boardId==='string'&&m.boardId.length>0&&Number.isInteger(m.port)&&m.port>=1&&m.port<=8;}
 function locateSensor(boards,m){if(!validMapping(m))return null;const board=(boards||[]).find(b=>String(b.board_id)===m.boardId);if(!board)return null;const sensor=(board.ports||[]).find(p=>Number(p.port)===m.port&&p.sensor);return sensor?{...sensor,board}:null;}
 function diagnostic(boards,m,connected){if(!validMapping(m))return {label:'Sin asignar',color:'#7792a7',kind:'unassigned'};if(!connected)return {label:'Sin conexión',color:'#7792a7',kind:'offline'};const p=locateSensor(boards,m);if(!p)return {label:'Puerto no detectado',color:'#7792a7',kind:'unknown'};if(!p.board.online)return {label:'Concentrador sin enlace',color:'#7792a7',kind:'offline'};if(!Number.isInteger(p.status)||p.status<0||p.status>4)return {label:'Sin diagnóstico',color:'#7792a7',kind:'unknown'};return {label:statusNames[p.status],color:p.status===0?'#43d9ac':p.status===4?'#f47575':'#f0bd68',kind:p.status===0?'ok':p.status===4?'fault':'warning'};}
 function sample(series,m){if(!validMapping(m)||!m.measurement||!series||series.measurement!==m.measurement)return null;return (series.sensors||[]).find(s=>Number(s.port)===m.port&&(s.board_id===undefined||String(s.board_id)===m.boardId))||null;}
 function axisReading(metric,axis,now=Date.now()){const a=(metric?.axes||[]).find(a=>String(a.axis||'').toUpperCase()===axis);const value=typeof a?.last==='number'&&Number.isFinite(a.last)?a.last:null;const time=typeof a?.last_time==='number'&&Number.isFinite(a.last_time)?a.last_time:null;return {value,time,fresh:value!==null&&time!==null&&now-time>=-5000&&now-time<=120000};}
 function triad(sensor,key,now=Date.now()){const m=(sensor?.metrics||[]).find(m=>m.key===key);return {unit:m?.unit||'',axes:Object.fromEntries(['X','Y','Z'].map(a=>[a,axisReading(m,a,now)])),available:!!m};}
 function duplicates(mappings){const keys=mappings.filter(validMapping).map(m=>m.boardId+':'+m.port);return keys.length!==new Set(keys).size;}
 const api={validMapping,locateSensor,diagnostic,sample,axisReading,triad,duplicates};
 if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SensorModel=api;
})(typeof window!=='undefined'?window:globalThis);
