"""Portable evaluation and optional external Solana anchor verification."""
import argparse,json,sys
from pathlib import Path
import app,engine,portable,anchor

def read(p): return json.loads(Path(p).read_text())
def write(p,v): Path(p).write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
def main():
    app.load_env(); p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='cmd',required=True)
    c=sub.add_parser('challenge'); c.add_argument('--mode',choices=['fixture','live'],default='fixture'); c.add_argument('--mint',default=engine.USDC); c.add_argument('output')
    g=sub.add_parser('grade'); g.add_argument('challenge'); g.add_argument('responses'); g.add_argument('output')
    m=sub.add_parser('memo'); m.add_argument('receipt')
    a=sub.add_parser('verify-anchor'); a.add_argument('receipt'); a.add_argument('signature'); a.add_argument('--network',choices=list(anchor.RPC),default='devnet')
    x=p.parse_args()
    try:
        if x.cmd=='challenge': write(x.output,portable.challenge(engine.live_snapshot(x.mint) if x.mode=='live' else engine.fixture_snapshot(x.mint)))
        elif x.cmd=='grade':
            r=portable.grade(read(x.challenge),read(x.responses)); write(x.output,r); print(f"{r['report']['passed']}/{r['report']['total']} passed"); return 0 if r['report']['score']==100 else 1
        elif x.cmd=='memo': print(anchor.memo(read(x.receipt)))
        else:
            r=anchor.check(read(x.receipt),x.signature,x.network); print(json.dumps(r,indent=2)); return 0 if r['verified'] else 1
        return 0
    except Exception as e: print('Operation failed: '+type(e).__name__,file=sys.stderr); return 2
if __name__=='__main__': sys.exit(main())
