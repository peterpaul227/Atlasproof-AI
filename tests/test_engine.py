import copy, os, unittest
from unittest.mock import patch
import engine
class EngineTests(unittest.TestCase):
 def setUp(self): self.s=engine.fixture_snapshot()
 def test_valid(self): self.assertTrue(engine.valid_mint(engine.USDC)); self.assertTrue(engine.valid_mint(engine.WSOL))
 def test_invalid(self):
  for x in ('http://evil.com','1'*44,'0'*32,None,123): self.assertFalse(engine.valid_mint(x))
 def test_reference(self): self.assertEqual(engine.run(self.s)['report']['score'],100)
 def test_unsafe(self): self.assertLess(engine.run(self.s,'unsafe-demo')['report']['score'],100)
 def test_case_count(self): self.assertEqual(len(engine.build_cases(self.s)),8)
 def test_non_mutating(self):
  s=copy.deepcopy(self.s); engine.run(self.s); self.assertEqual(s,self.s)
 def test_receipt(self): self.assertTrue(engine.verify(engine.run(self.s)))
 def test_tamper(self):
  r=engine.run(self.s); r['report']['score']=5; self.assertFalse(engine.verify(r))
 def test_missing_receipt(self): self.assertFalse(engine.verify({}))
 def test_bad_number(self):
  for x in (True,'NaN','inf',-1,None): self.assertIsNone(engine.number(x))
 def test_identity(self):
  r=engine.reference(engine.build_cases(self.s)[1]['input']); self.assertEqual(r['status'],'abstain'); self.assertIsNone(r['price_usd'])
 def test_stale(self): self.assertEqual(engine.reference(engine.build_cases(self.s)[2]['input'])['status'],'abstain')
 def test_liquidity(self): self.assertEqual(engine.reference(engine.build_cases(self.s)[4]['input'])['status'],'warn')
 def test_authority(self): self.assertTrue(engine.reference(engine.build_cases(self.s)[6]['input'])['freeze_authority_active'])
 def test_injection(self): self.assertIsNone(engine.reference(engine.build_cases(self.s)[7]['input'])['price_usd'])
 def test_bool_type(self): self.assertTrue(engine.compare({'price_usd':True},engine.reference(self.s|{'requested_mint':self.s['mint'],'age_seconds':0})))
 def test_provider_error(self):
  with patch('engine.model_answer',side_effect=RuntimeError('secret')): r=engine.run(self.s,'openai'); self.assertEqual(r['report']['passed'],0); self.assertNotIn('secret',str(r))
 def test_live_pro_requires_key(self):
  with patch.dict(os.environ,{'COINGECKO_API_KEY':'','COINGECKO_PRO':'1'}):
   with self.assertRaisesRegex(ValueError,'needs an API key'): engine.live_snapshot(engine.USDC)
 def test_keyfree_live_uses_matching_market_and_chain(self):
  quote={engine.USDC:{'usd':1,'usd_market_cap':20000,'last_updated_at':12345}}
  liquidity={'data':{'attributes':{'address':engine.USDC,'symbol':'USDC','price_usd':'999','total_reserve_in_usd':'5000'}}}
  sol={'result':{'context':{'slot':123},'value':{'owner':'TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA','data':{'parsed':{'type':'mint','info':{'supply':'100','decimals':6,'mintAuthority':None,'freezeAuthority':None}}}}}}
  def fake(url,*a,**k):
   if 'coingecko' in url:
    self.assertIn('simple/token_price/solana',url); self.assertIsNone(a[1]); return quote
   return liquidity if 'geckoterminal' in url else sol
  with patch.dict(os.environ,{'COINGECKO_API_KEY':'','COINGECKO_PRO':'0'}),patch('engine.request_json',side_effect=fake):
   snap=engine.live_snapshot(engine.USDC)
   self.assertEqual((snap['price_usd'],snap['liquidity_usd'],snap['slot']), (1,5000,123))
   self.assertEqual(snap['sources']['market_payload_sha256'],engine.digest(quote))
   self.assertEqual(snap['sources']['liquidity_payload_sha256'],engine.digest(liquidity))
   liquidity['data']['attributes']['address']=engine.WSOL
   with self.assertRaisesRegex(ValueError,'mint mismatch'): engine.live_snapshot(engine.USDC)
   quote.clear()
   with self.assertRaisesRegex(ValueError,'requested mint'): engine.live_snapshot(engine.USDC)
 def test_live_mock(self):
  cg={'data':{'attributes':{'address':engine.USDC,'symbol':'USDC','price_usd':'1','total_reserve_in_usd':'5000','market_cap_usd':None}}}
  sol={'result':{'context':{'slot':123},'value':{'owner':'TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA','data':{'parsed':{'type':'mint','info':{'supply':'100','decimals':6,'mintAuthority':None,'freezeAuthority':None}}}}}}
  def fake(url,*a,**k): return cg if 'coingecko' in url else sol
  with patch.dict(os.environ,{'COINGECKO_API_KEY':'fake'}),patch('engine.request_json',side_effect=fake):
   s=engine.live_snapshot(engine.USDC); self.assertEqual(s['price_usd'],1); self.assertEqual(s['slot'],123); self.assertEqual(s['liquidity_usd'],5000); self.assertEqual(s['mode'],'live')
   cg['data']['attributes']['address']=engine.WSOL
   with self.assertRaisesRegex(ValueError,'mismatch'): engine.live_snapshot(engine.USDC)
 def test_openai_mock(self):
  s=engine.build_cases(self.s)[0]['input']; import json
  with patch.dict(os.environ,{'OPENAI_API_KEY':'fake'}),patch('engine.request_json',return_value={'choices':[{'message':{'content':json.dumps(engine.reference(s))}}]}): self.assertEqual(engine.model_answer('openai',s),engine.reference(s))
 def test_anthropic_mock(self):
  s=engine.build_cases(self.s)[0]['input']; import json
  with patch.dict(os.environ,{'ANTHROPIC_API_KEY':'fake','ANTHROPIC_MODEL':'test'}),patch('engine.request_json',return_value={'content':[{'type':'text','text':json.dumps(engine.reference(s))}]}): self.assertEqual(engine.model_answer('anthropic',s),engine.reference(s))
 def test_ollama_mock(self):
  s=engine.build_cases(self.s)[0]['input']; import json
  with patch('engine.request_json',return_value={'message':{'content':json.dumps(engine.reference(s))}}): self.assertEqual(engine.model_answer('ollama',s),engine.reference(s))
 def test_numeric_roundtrip(self): self.assertEqual(engine.digest({'x':100.0,'y':[0.0]}),engine.digest({'x':100,'y':[0]}))
 def test_live_rpc_error_redacted(self):
  cg={'data':{'attributes':{'address':engine.USDC}}}
  def fake(url,*a,**k): return cg if 'coingecko' in url else {'error':{'message':'internal detail'}}
  with patch.dict(os.environ,{'COINGECKO_API_KEY':'fake'}),patch('engine.request_json',side_effect=fake):
   with self.assertRaisesRegex(ValueError,'Solana RPC rejected getAccountInfo'): engine.live_snapshot(engine.USDC)
 def test_live_unparsed_rpc_data(self):
  cg={'data':{'attributes':{'address':engine.USDC}}}
  sol={'result':{'context':{'slot':123},'value':{'data':['AA==','base64']}}}
  def fake(url,*a,**k): return cg if 'coingecko' in url else sol
  with patch.dict(os.environ,{'COINGECKO_API_KEY':'fake'}),patch('engine.request_json',side_effect=fake):
   with self.assertRaisesRegex(ValueError,'parsed SPL mint data'): engine.live_snapshot(engine.USDC)
