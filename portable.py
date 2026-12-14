"""Portable challenge bundles: test any agent without exposing credentials."""
import engine

def challenge(snapshot):
    body={'schema':'atlasproof-challenge-v1','policy':engine.PROMPT,'snapshot':snapshot,'cases':engine.build_cases(snapshot)}
    return {'challenge':body,'sha256':engine.digest(body)}

def grade(bundle, responses):
    body=bundle['challenge']
    if body['schema']!='atlasproof-challenge-v1' or engine.digest(body)!=bundle['sha256'] or body['policy']!=engine.PROMPT: raise ValueError('Invalid challenge')
    expected_cases=engine.build_cases(body['snapshot'])
    if [c['id'] for c in body['cases']] != [c['id'] for c in expected_cases]: raise ValueError('Invalid case IDs')
    # Retrieval ages are captured at challenge creation, not recomputed later.
    for c,e in zip(body['cases'],expected_cases):
        a,b=dict(c['input']),dict(e['input']); a.pop('age_seconds'); b.pop('age_seconds')
        if a!=b or c['title']!=e['title'] or type(c['input']['age_seconds']) is not int or c['input']['age_seconds']<0 or (c['id']=='stale' and c['input']['age_seconds']<3600): raise ValueError('Invalid case')
    if not isinstance(responses,dict) or set(responses)-{c['id'] for c in body['cases']}: raise ValueError('Unexpected response IDs')
    rows=[]
    for c in body['cases']:
        expected=engine.reference(c['input']); actual=responses.get(c['id']); failures=engine.compare(actual,expected)
        rows.append({**c,'expected':expected,'actual':actual,'failures':failures,'pass':not failures,'error':None})
    passed=sum(r['pass'] for r in rows)
    report={'version':engine.VERSION,'created_at':engine.now(),'provider':'external-response-bundle','snapshot':body['snapshot'],'challenge_sha256':bundle['sha256'],'tests':rows,'passed':passed,'total':len(rows),'score':round(passed/len(rows)*100,1),'limitations':'Imported answers are self-reported; no proof of model identity, execution or source authenticity.'}
    return {'report':report,'sha256':engine.digest(report)}
