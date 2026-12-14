"""Verify a separately signed Solana Memo transaction. Never signs or sends funds."""
import engine
MEMO='MemoSq4gqABAXKb96qnH8TysNcWxMyWCqXgDLGmfcHr'
RPC={'devnet':'https://api.devnet.solana.com','mainnet':'https://api.mainnet-beta.solana.com'}
def memo(receipt):
    if not engine.verify(receipt): raise ValueError('Invalid receipt')
    return 'atlasproof:sha256:'+receipt['sha256']
def valid_signature(s):
    if not isinstance(s,str) or not 64<=len(s)<=88 or any(c not in engine.BASE58 for c in s): return False
    n=0
    for c in s: n=n*58+engine.BASE58.index(c)
    return len(n.to_bytes((n.bit_length()+7)//8,'big'))+len(s)-len(s.lstrip('1'))==64
def _matching_instruction(i,target):
    if not isinstance(i,dict) or i.get('programId')!=MEMO: return False
    if 'parsed' in i: return i['parsed']==target
    data=i.get('data')
    if not isinstance(data,str) or not data or len(data)>200: return False
    n=0
    for ch in data:
        if ch not in engine.BASE58: return False
        n=n*58+engine.BASE58.index(ch)
    raw=b'\0'*(len(data)-len(data.lstrip('1')))+n.to_bytes((n.bit_length()+7)//8,'big')
    return raw==target.encode('ascii')

def check(receipt,signature,network='devnet'):
    target=memo(receipt)
    if network not in RPC or not valid_signature(signature): raise ValueError('Invalid network or transaction signature')
    r={'verified':False,'network':network,'signature':signature,'memo':target,
       'limitation':'A verified result means the configured RPC reports a finalized transaction containing this digest. It does not establish report truth, authorship, or strategy safety.'}
    def finish(status,**details):
        return dict(r,status=status,verified=status=='verified',**details)
    try:
        res=engine.request_json(RPC[network],{'jsonrpc':'2.0','id':1,'method':'getTransaction','params':[signature,{'encoding':'jsonParsed','commitment':'finalized','maxSupportedTransactionVersion':0}]})
    except (OSError,ValueError):
        return finish('rpc_unavailable')
    if not isinstance(res,dict) or 'error' in res:
        return finish('rpc_error')
    if res.get('jsonrpc')!='2.0' or type(res.get('id')) is not int or res['id']!=1 or 'result' not in res:
        return finish('invalid_rpc_response')
    tx=res['result']
    if tx is None: return finish('finalized_transaction_unavailable')
    if not isinstance(tx,dict) or type(tx.get('slot')) is not int or tx['slot']<0:
        return finish('invalid_rpc_response')
    signed,meta=tx.get('transaction'),tx.get('meta')
    if not isinstance(signed,dict) or not isinstance(meta,dict) or 'err' not in meta:
        return finish('invalid_rpc_response')
    signatures,msg=signed.get('signatures'),signed.get('message')
    if not isinstance(signatures,list) or not signatures or not isinstance(msg,dict) or not isinstance(msg.get('instructions'),list):
        return finish('invalid_rpc_response')
    if signatures[0]!=signature: return finish('transaction_signature_mismatch')
    if meta['err'] is not None: return finish('transaction_failed',slot=tx['slot'])
    if not any(_matching_instruction(i,target) for i in msg['instructions']):
        return finish('memo_mismatch',slot=tx['slot'])
    return finish('verified',slot=tx['slot'],block_time=tx.get('blockTime'))
