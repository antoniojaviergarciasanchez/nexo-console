#!/usr/bin/env python3
"""Read gateway data and publish it to the fixed, authenticated NEXO ingestion URL."""
import concurrent.futures, json, os, time, urllib.request, urllib.error
UPSTREAM=os.environ.get('NEXO_UPSTREAM','http://212.128.44.207:5163').rstrip('/')
SITE=os.environ.get('NEXO_SITE','https://qartia-nexo-monitor.antoniojavier-56366.chatgpt.site').rstrip('/')
TOKEN=os.environ.get('NEXO_INGEST_TOKEN','')
LIVE=['/sick/network','/sick/boards']
SERIES=['/data/api/measurements','/data/api/series?range=1h&measurement=upct-it2-engine','/data/api/series?range=1h&measurement=cartagena-engine']
def fetch(path):
 try:
  with urllib.request.urlopen(UPSTREAM+path,timeout=8) as response:data=json.load(response)
  return {'path':path,'data':data}
 except Exception:
  return {'path':path,'error':'Gateway no disponible'}
def run():
 if not TOKEN:raise SystemExit('Falta NEXO_INGEST_TOKEN; configura el archivo .env privado.')
 if not SITE.startswith('https://'):raise SystemExit('NEXO_SITE debe usar HTTPS.')
 next_series=0
 while True:
  start=time.monotonic();paths=list(LIVE)
  if start>=next_series:paths+=SERIES;next_series=start+30
  with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:entries=list(pool.map(fetch,paths))
  body=json.dumps({'entries':entries}).encode()
  request=urllib.request.Request(SITE+'/api/ingest',data=body,headers={'Content-Type':'application/json','X-Nexo-Ingest-Key':TOKEN},method='POST')
  try:
   with urllib.request.urlopen(request,timeout=12) as response:response.read()
   print(time.strftime('%Y-%m-%d %H:%M:%S'), 'Publicadas',sum('data' in e for e in entries),'lecturas de',len(entries),flush=True)
  except Exception as exc:print(time.strftime('%Y-%m-%d %H:%M:%S'),'No se pudo enviar:',type(exc).__name__,flush=True)
  time.sleep(max(1,5-(time.monotonic()-start)))
if __name__=='__main__':run()
