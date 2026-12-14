"""CI-compatible evaluation CLI; exits nonzero when policy checks fail."""
import argparse,json,sys
from pathlib import Path
from urllib.error import HTTPError
import app,engine

def main():
 app.load_env(); p=argparse.ArgumentParser(description=__doc__); p.add_argument('--mode',choices=['fixture','live'],default='fixture'); p.add_argument('--mint',default=engine.USDC); p.add_argument('--provider',choices=['reference','unsafe-demo','openai','anthropic','ollama'],default='reference'); p.add_argument('--model'); p.add_argument('--output',type=Path); p.add_argument('--verify',type=Path); p.add_argument('--min-score',type=float,default=100); a=p.parse_args()
 if a.verify:
  try: ok=engine.verify(json.loads(a.verify.read_text()))
  except (OSError,ValueError): ok=False
  print('Hash matches' if ok else 'Hash mismatch or invalid file'); return 0 if ok else 1
 try: s=engine.live_snapshot(a.mint) if a.mode=='live' else engine.fixture_snapshot(a.mint); r=engine.run(s,a.provider,a.model)
 except HTTPError as e:
  retry=e.headers.get('Retry-After','')
  note=f'; retry after {retry} seconds' if e.code==429 and retry.isdecimal() and len(retry)<=8 else ''
  print(f'Evaluation unavailable: provider HTTP {e.code}{note}',file=sys.stderr); return 2
 except Exception as e: print('Evaluation unavailable: '+type(e).__name__,file=sys.stderr); return 2
 if a.output: a.output.write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
 print(f"{a.mode} / {a.provider}: {r['report']['passed']}/{r['report']['total']} ({r['report']['score']}%)\nSHA-256 {r['sha256']}")
 return 0 if r['report']['score']>=a.min_score else 1
if __name__=='__main__': sys.exit(main())
