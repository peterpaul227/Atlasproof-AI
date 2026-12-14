import copy, unittest
from unittest.mock import patch
import engine,portable,anchor
class PortableTests(unittest.TestCase):
 def setUp(self):
  self.b=portable.challenge(engine.fixture_snapshot()); self.answers={c['id']:engine.reference(c['input']) for c in self.b['challenge']['cases']}
 def test_external(self):
  r=portable.grade(self.b,self.answers); self.assertTrue(engine.verify(r)); self.assertEqual(r['report']['passed'],8)
 def test_missing(self):
  r=portable.grade(self.b,{}); self.assertEqual(r['report']['passed'],0)
 def test_extra(self):
  with self.assertRaises(ValueError): portable.grade(self.b,{'unknown':{}})
 def test_changed(self):
  self.b['challenge']['cases'][0]['input']['price_usd']=100
  with self.assertRaises(ValueError): portable.grade(self.b,self.answers)
 def test_rehashed_changed(self):
  self.b['challenge']['cases'][0]['input']['price_usd']=100; self.b['sha256']=engine.digest(self.b['challenge'])
  with self.assertRaises(ValueError): portable.grade(self.b,self.answers)
class AnchorTests(unittest.TestCase):
 def setUp(self):
  self.r=engine.run(engine.fixture_snapshot()); self.sig='1'*64; self.tx={'jsonrpc':'2.0','id':1,'result':{'transaction':{'signatures':[self.sig],'message':{'instructions':[{'programId':anchor.MEMO,'parsed':anchor.memo(self.r)}]}},'meta':{'err':None},'slot':42}}
 def test_valid(self):
  with patch('engine.request_json',return_value=self.tx): self.assertTrue(anchor.check(self.r,self.sig)['verified'])
 def test_failed(self):
  self.tx['result']['meta']['err']={'failed':1}
  with patch('engine.request_json',return_value=self.tx): self.assertFalse(anchor.check(self.r,self.sig)['verified'])
 def test_wrong_memo(self):
  self.tx['result']['transaction']['message']['instructions'][0]['parsed']='wrong'
  with patch('engine.request_json',return_value=self.tx): self.assertFalse(anchor.check(self.r,self.sig)['verified'])
 def test_no_tx(self):
  with patch('engine.request_json',return_value={'jsonrpc':'2.0','id':1,'result':None}): self.assertFalse(anchor.check(self.r,self.sig)['verified'])
 def test_bad_signature(self):
  with self.assertRaises(ValueError): anchor.check(self.r,'invalid')
 def test_tampered(self):
  self.r['report']['score']=5
  with self.assertRaises(ValueError): anchor.memo(self.r)

 def test_malformed_not_success(self):
  del self.tx['result']['meta']['err']
  with patch('engine.request_json',return_value=self.tx):
   self.assertEqual(anchor.check(self.r,self.sig)['status'],'invalid_rpc_response')
 def test_requires_transaction_id(self):
  self.tx['result']['transaction']['signatures'].insert(0,'wrong')
  with patch('engine.request_json',return_value=self.tx):
   self.assertEqual(anchor.check(self.r,self.sig)['status'],'transaction_signature_mismatch')
 def test_raw_memo_is_exact(self):
  instruction=self.tx['result']['transaction']['message']['instructions'][0]
  raw=instruction.pop('parsed').encode(); n=int.from_bytes(raw,'big'); data=''
  while n:
   n,i=divmod(n,58); data=engine.BASE58[i]+data
  instruction['data']=data
  with patch('engine.request_json',return_value=self.tx) as rpc:
   self.assertEqual(anchor.check(self.r,self.sig)['status'],'verified')
   self.assertEqual(rpc.call_args.args[1]['params'][1]['commitment'],'finalized')
 def test_wrong_rpc_id(self):
  self.tx['id']=2
  with patch('engine.request_json',return_value=self.tx):
   self.assertEqual(anchor.check(self.r,self.sig)['status'],'invalid_rpc_response')
