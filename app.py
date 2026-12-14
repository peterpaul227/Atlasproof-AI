"""Zero-dependency HTTP server. Loopback-only by default; no custody or trading."""
import os, json, argparse, threading, hmac, secrets
from urllib.error import HTTPError
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
import engine
ROOT=Path(__file__).resolve().parent
LOCK=threading.BoundedSemaphore(1)
TOKEN=secrets.token_urlsafe(32)

def load_env():
    p=ROOT/'.env'
    if p.exists():
        for line in p.read_text().splitlines():
            if not line.strip() or line.lstrip().startswith('#') or '=' not in line: continue
            k,v=line.split('=',1); os.environ.setdefault(k.strip(),v.strip().strip('"\''))

class Handler(BaseHTTPRequestHandler):
    def respond(self,status,data,mime='application/json'):
        body=engine.canonical(data) if mime=='application/json' else data
        self.send_response(status); self.send_header('Content-Type',mime); self.send_header('Content-Length',str(len(body)))
        for k,v in {'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY','Referrer-Policy':'no-referrer','Content-Security-Policy':"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'"}.items(): self.send_header(k,v)
        self.end_headers(); self.wfile.write(body)
    def allowed(self):
        host=self.headers.get('Host',''); expected=self.server.server_port
        return host in (f'127.0.0.1:{expected}',f'localhost:{expected}')
    def do_GET(self):
        if not self.allowed(): return self.respond(403,{'error':'Host rejected'})
        path=urlparse(self.path).path
        if path=='/api/config':
            return self.respond(200,{'token':TOKEN,'live':bool(os.getenv('COINGECKO_API_KEY')) or os.getenv('COINGECKO_PRO','0')!='1','live_access':'configured_key' if os.getenv('COINGECKO_API_KEY') else 'public_rate_limited','providers':['reference','unsafe-demo']+(['openai'] if os.getenv('OPENAI_API_KEY') else [])+(['anthropic'] if os.getenv('ANTHROPIC_API_KEY') and os.getenv('ANTHROPIC_MODEL') else [])+['ollama'],'version':engine.VERSION})
        if path=='/health': return self.respond(200,{'status':'ok'})
        routes={'/':('index.html','text/html; charset=utf-8'),'/app.js':('app.js','application/javascript; charset=utf-8'),'/style.css':('style.css','text/css; charset=utf-8')}
        if path not in routes: return self.respond(404,{'error':'Not found'})
        file,mime=routes[path]; self.respond(200,(ROOT/'static'/file).read_bytes(),mime)
    def do_POST(self):
        if not self.allowed() or not hmac.compare_digest(self.headers.get('X-Atlas-Token',''),TOKEN): return self.respond(403,{'error':'Request rejected'})
        origin=self.headers.get('Origin')
        if origin and origin!='http://'+self.headers.get('Host',''): return self.respond(403,{'error':'Origin rejected'})
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=2_000_000 or self.headers.get_content_type()!='application/json': return self.respond(400,{'error':'Invalid request body'})
            body=json.loads(self.rfile.read(n)); path=urlparse(self.path).path
            if not isinstance(body,dict): raise ValueError('Expected object')
            if path=='/api/verify': return self.respond(200,{'valid':engine.verify(body)})
            if path not in ('/api/run','/api/compare'): return self.respond(404,{'error':'Not found'})
            mode=body.get('mode'); provider=body.get('provider'); mint=body.get('mint'); model=body.get('model') or None
            if mode not in ('fixture','live') or provider not in ('reference','unsafe-demo','openai','anthropic','ollama') or not engine.valid_mint(mint): raise ValueError('Invalid mode, provider or mint')
            if model is not None and (not isinstance(model,str) or len(model)>100): raise ValueError('Invalid model')
            if not LOCK.acquire(blocking=False): return self.respond(429,{'error':'Another evaluation is running'})
            try:
                s=engine.live_snapshot(mint) if mode=='live' else engine.fixture_snapshot(mint)
                result=({'reference':engine.run(s,'reference'),'candidate':engine.run(s,provider,model)} if path=='/api/compare' else engine.run(s,provider,model))
            finally: LOCK.release()
            self.respond(200,result)
        except ValueError as e:
            # Never include external response content or secrets in client error.
            self.respond(400,{'error':str(e) if str(e) in ['Invalid mode, provider or mint','Invalid model','Expected object','COINGECKO_API_KEY is not configured; use fixture mode explicitly.','Mint account not found','CoinGecko mint mismatch','Account is not a supported SPL mint'] else 'Invalid data or upstream response'})
        except HTTPError as e:
            if e.code==429: return self.respond(503,{'error':'Data provider rate limit reached. Wait before retrying; synthetic results were not substituted.'})
            self.respond(502,{'error':'Data provider unavailable'})
        except Exception as e: self.respond(502,{'error':'Upstream or evaluation failure: '+type(e).__name__})

if __name__=='__main__':
    load_env(); p=argparse.ArgumentParser(); p.add_argument('--port',type=int,default=8765); a=p.parse_args()
    server=ThreadingHTTPServer(('127.0.0.1',a.port),Handler); print(f'AtlasProof: http://127.0.0.1:{server.server_port}',flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
