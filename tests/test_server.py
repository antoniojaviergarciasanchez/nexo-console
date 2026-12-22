import importlib.util, json, socket, tempfile, threading, unittest, urllib.request, urllib.error
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
spec=importlib.util.spec_from_file_location('nexo_server',Path(__file__).parents[1]/'server.py')
server=importlib.util.module_from_spec(spec);spec.loader.exec_module(server)
class Origin(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def do_GET(self):
        self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers()
        self.wfile.write(json.dumps({'ok':True,'gateway_id':123,'path':self.path}).encode())
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory();server.CONFIG=Path(cls.temp.name)/'connection.json'
        cls.origin=ThreadingHTTPServer(('127.0.0.1',0),Origin)
        cls.app=ThreadingHTTPServer(('127.0.0.1',0),server.Handler)
        for s in [cls.origin,cls.app]:threading.Thread(target=s.serve_forever,daemon=True).start()
        cls.url='http://127.0.0.1:'+str(cls.app.server_port)
        cls.upstream='http://127.0.0.1:'+str(cls.origin.server_port)
        server.CONFIG.write_text(json.dumps({'upstream':cls.upstream}))
    @classmethod
    def tearDownClass(cls):
        for s in [cls.origin,cls.app]:s.shutdown();s.server_close()
        cls.temp.cleanup()
    def request(self,path,payload=None,origin=None):
        headers={}
        if payload is not None:headers['Content-Type']='application/json'
        if origin:headers['Origin']=origin
        req=urllib.request.Request(self.url+path,data=json.dumps(payload).encode() if payload is not None else None,headers=headers)
        try:
            with urllib.request.urlopen(req,timeout=3) as r:return r.status,r.read()
        except urllib.error.HTTPError as e:return e.code,e.read()
    def test_proxy_reads_real_response_and_query(self):
        code,raw=self.request('/api/data/api/series?measurement=pump-a&range=1h')
        self.assertEqual(code,200);self.assertEqual(json.loads(raw)['path'],'/data/api/series?measurement=pump-a&range=1h')
    def test_unknown_routes_denied(self):
        self.assertEqual(self.request('/api/admin')[0],404)
        self.assertEqual(self.request('/connection.json')[0],404)
    def test_same_origin_configuration(self):
        code,raw=self.request('/api/connection',{'upstream':self.upstream},self.url)
        self.assertEqual(code,200);self.assertEqual(json.loads(raw)['upstream'],self.upstream)
    def test_external_page_cannot_change_gateway(self):
        self.assertEqual(self.request('/api/connection',{'upstream':self.upstream},'https://example.com')[0],403)
    def test_invalid_destination_rejected(self):
        self.assertEqual(self.request('/api/connection',{'upstream':'file:///etc/hosts'},self.url)[0],400)
        self.assertEqual(self.request('/api/connection',{'upstream':'http://user:pass@example.com'},self.url)[0],400)
    def test_failure_messages(self):
        self.assertEqual(server.classify(urllib.error.URLError(socket.timeout()))[0],'timeout')
        self.assertEqual(server.classify(urllib.error.URLError(ConnectionRefusedError()))[0],'refused')
        self.assertEqual(server.classify(ValueError())[0],'invalid_json')
    def test_connection_status(self):
        code,raw=self.request('/api/connection');self.assertEqual(code,200)
        self.assertEqual(json.loads(raw)['upstream'],self.upstream)
if __name__=='__main__':unittest.main()
