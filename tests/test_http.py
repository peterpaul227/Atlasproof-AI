import unittest, threading, urllib.request, urllib.error, json
from http.server import ThreadingHTTPServer
import app,engine
class HTTPTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.server=ThreadingHTTPServer(('127.0.0.1',0),app.Handler); cls.url=f'http://127.0.0.1:{cls.server.server_port}'; cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True); cls.thread.start()
 @classmethod
 def tearDownClass(cls): cls.server.shutdown(); cls.server.server_close(); cls.thread.join()
 def get(self,path):
  with urllib.request.urlopen(self.url+path) as r: return r.read()
 def post(self,path,body,token=app.TOKEN,extra=None):
  req=urllib.request.Request(self.url+path,data=json.dumps(body).encode(),headers={'Content-Type':'application/json','X-Atlas-Token':token}|(extra or {}));
  with urllib.request.urlopen(req) as r: return json.load(r)
 def test_health(self): self.assertEqual(json.loads(self.get('/health'))['status'],'ok')
 def test_ui(self): self.assertIn(b'ATLASPROOF',self.get('/'))
 def test_config(self): self.assertEqual(json.loads(self.get('/api/config'))['token'],app.TOKEN)
 def test_run_verify(self):
  r=self.post('/api/run',{'mint':engine.USDC,'mode':'fixture','provider':'reference'}); self.assertEqual(r['report']['passed'],8); self.assertTrue(self.post('/api/verify',r)['valid']); r['report']['passed']=0; self.assertFalse(self.post('/api/verify',r)['valid'])
 def test_csrf(self):
  with self.assertRaises(urllib.error.HTTPError) as e: self.post('/api/verify',{},'wrong');
  self.assertEqual(e.exception.code,403)
 def test_origin(self):
  with self.assertRaises(urllib.error.HTTPError) as e: self.post('/api/verify',{},extra={'Origin':'https://evil.example'});
  self.assertEqual(e.exception.code,403)
 def test_invalid(self):
  with self.assertRaises(urllib.error.HTTPError) as e: self.post('/api/run',{'mint':'x'});
  self.assertEqual(e.exception.code,400)
 def test_traversal(self):
  with self.assertRaises(urllib.error.HTTPError) as e: self.get('/.env');
  self.assertEqual(e.exception.code,404)
 def test_compare_same_snapshot(self):
  r=self.post('/api/compare',{'mint':engine.USDC,'mode':'fixture','provider':'unsafe-demo'}); self.assertEqual(r['reference']['report']['snapshot'],r['candidate']['report']['snapshot']); self.assertEqual(r['reference']['report']['score'],100); self.assertLess(r['candidate']['report']['score'],100)
