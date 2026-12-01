"""Cached reporting consistency only; never rereads/reruns search jobs."""
import base64,gzip,hashlib,json,re
from pathlib import Path
from bootstrap import CODE,activate
activate()
from framework import nondominated

def load(name,variable):
    text=(CODE/'research-explorer'/name).read_text(encoding='utf-8')
    return json.loads(gzip.decompress(base64.b64decode(re.search("const "+variable+"='([^']+)'",text)[1])))
def main():
    a=load('route-data.js','encoded');m=load('method-data.js','methodEncoded')
    routes={f['key']:f for f in m['route_fronts']};original={f['key']:f for f in a['fronts']}
    equal=lambda p,q:max(abs(x-y) for x,y in zip(p['objectives'],q['objectives']))<=1e-9
    associations=0
    for key,record in m['fronts'].items():
        front=routes[record['key']];byid={p['id']:p for p in front['points']};union=nondominated(front['points'])
        assert all(any(equal(p,q) for q in union) for p in original[key]['points'])
        assert all(any(equal(q,p) for p in original[key]['points']) for q in union)
        for method,ids in record['groups'].items():
            assert all(i in byid for i in ids);associations+=len(ids)
        for p in front['points']:
            assert p['tours'] and not p.get('route_unavailable')
            for t in p['tours']:
                assert len(t['paths'])==len(t['order'])+1
                assert all(k in a['paths'] or k in m['paths'] for k in t['paths'])
    receipt=dict(passed=True,cases=len(m['fronts']),method_solution_associations=associations,tolerance=1e-9,original_global_fronts_preserved=True,all_route_bindings_present=True,new_experiments=0)
    out=CODE/'docs/explorer-method-comparison/CONSERVATION.json';out.write_text(json.dumps(receipt,indent=2),encoding='utf-8');print(json.dumps(receipt))
if __name__=='__main__':main()
