#!/usr/bin/env python3
"""NEXO Console: frontend local y proxy de lectura con diagnóstico de origen."""
import json, os, socket, threading, time, urllib.request, urllib.error
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlsplit
ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / 'connection.json'
DEFAULT_UPSTREAM = 'http://212.128.44.207:5163'
ALLOWED = {'/sick/network', '/sick/boards', '/sick/ui', '/data/api/series', '/data/api/spectrum', '/data/api/measurements'}
STATIC = {'/', '/index.html', '/style.css', '/app.js', '/plant.js', '/connection.js', '/sensor-model.js', '/assets/gateway.png', '/assets/qartia-logo.png', '/assets/ficha-nexo.pdf', '/assets/pump-pro.png', '/assets/router-pro.png', '/assets/sick-sig300.avif', '/assets/sick-mpb10.avif'}
lock = threading.Lock()
health = {}
def validate_origin(value):
    p = urlsplit(value.strip())
    if p.scheme not in ('http', 'https') or not p.hostname or p.username or p.password or p.query or p.fragment:
        raise ValueError('Usa una dirección HTTP o HTTPS sin credenciales, parámetros ni fragmentos.')
    _ = p.port
    return value.strip().rstrip('/')
def read_origin():
    try:
        return validate_origin(json.loads(CONFIG.read_text())['upstream'])
    except (OSError, ValueError, KeyError, TypeError):
        return validate_origin(os.environ.get('NEXO_UPSTREAM', DEFAULT_UPSTREAM))
def classify(exc):
    reason = getattr(exc, 'reason', exc)
    if isinstance(exc, urllib.error.HTTPError):
        return 'http_error', f'El origen responde HTTP {exc.code}. Comprueba que sea la aplicación SICK.'
    if isinstance(reason, (TimeoutError, socket.timeout)):
        return 'timeout', 'El gateway no responde a tiempo. Comprueba su dirección, alimentación y acceso de red.'
    if isinstance(reason, ConnectionRefusedError):
        return 'refused', 'La conexión fue rechazada. Comprueba que el servicio SICK esté arrancado en ese puerto.'
    if isinstance(reason, socket.gaierror):
        return 'dns', 'No se ha podido resolver el nombre del gateway.'
    if isinstance(exc, (ValueError, UnicodeDecodeError)):
        return 'invalid_json', 'El origen no devuelve JSON válido. Comprueba la URL del servicio SICK.'
    return 'unreachable', 'No se puede acceder al gateway desde este equipo.'
def fetch_json(origin, path):
    req = urllib.request.Request(origin + path, headers={'Accept': 'application/json'})
    with urllib.request.urlopen(req, timeout=7) as response:
        body = response.read(8 * 1024 * 1024 + 1)
    if len(body) > 8 * 1024 * 1024:
        raise ValueError('Respuesta excesiva')
    json.loads(body)
    return body
class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)
    def log_message(self, fmt, *args):
        if '502' in str(args) or 'POST' in str(args):
            super().log_message(fmt, *args)
    def send_json(self, status, payload):
        body = payload if isinstance(payload, bytes) else json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass
    def do_GET(self):
        path = urlsplit(self.path).path
        if path == '/api/connection':
            with lock:
                current = read_origin()
                details = dict(health) if health.get('upstream') == current else {}
            self.send_json(200, {'upstream': current, 'health': details}); return
        if self.path.startswith('/api/'):
            upstream_path = self.path[4:]
            if urlsplit(upstream_path).path not in ALLOWED:
                self.send_json(404, {'error': 'Ruta de lectura no permitida.'}); return
            origin = read_origin()
            try:
                body = fetch_json(origin, upstream_path)
                report = {'ok': True, 'upstream': origin, 'checked_at': time.time(), 'path': urlsplit(upstream_path).path}
                with lock:
                    health.update(report)
                    health.pop('error', None); health.pop('code', None)
                self.send_json(200, body)
            except Exception as exc:
                code, message = classify(exc)
                report = {'ok': False, 'upstream': origin, 'checked_at': time.time(), 'path': urlsplit(upstream_path).path, 'code': code, 'error': message}
                with lock:
                    health.update(report)
                self.send_json(502, report)
            return
        if path in STATIC:
            super().do_GET()
        else:
            self.send_error(404)
    def do_POST(self):
        if self.path != '/api/connection':
            self.send_error(404); return
        # Las páginas externas no pueden cambiar el destino del proxy local.
        expected = 'http://' + self.headers.get('Host', '')
        if self.headers.get('Origin') not in (None, expected) or urlsplit(expected).hostname not in ('127.0.0.1', 'localhost', '::1'):
            self.send_json(403, {'error': 'Cambio permitido únicamente desde la aplicación local.'}); return
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 < size < 4096:
                raise ValueError('Petición no válida.')
            payload = json.loads(self.rfile.read(size))
            origin = validate_origin(payload['upstream'])
            with lock:
                temp = CONFIG.with_suffix('.tmp')
                temp.write_text(json.dumps({'upstream': origin}, indent=2))
                temp.replace(CONFIG)
                health.clear()
            self.send_json(200, {'upstream': origin})
        except (ValueError, KeyError, TypeError):
            self.send_json(400, {'error': 'Introduce una URL HTTP/HTTPS válida sin credenciales ni parámetros.'})
        except OSError:
            self.send_json(500, {'error': 'No se pudo guardar la configuración local.'})
if __name__ == '__main__':
    port = int(os.environ.get('PORT', '5164'))
    print(f'NEXO Console: http://127.0.0.1:{port}', flush=True)
    ThreadingHTTPServer(('127.0.0.1', port), Handler).serve_forever()
