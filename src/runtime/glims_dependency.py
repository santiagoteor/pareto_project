"""Load only hash/AST-verified functions from an explicit public GLIMS revision.
External source is fetched separately; no GLIMS source is vendored in this project.
"""
import ast,hashlib,json
from bootstrap import PROJECT
import numpy as np
MANIFEST=json.loads((PROJECT/'resources/glims-dependency.json').read_text())
def load(name):
 row=next(r for r in MANIFEST['functions'] if r['function']==name);path=PROJECT/'external/glims-sources'/row['path']
 if not path.exists():raise RuntimeError('Missing versioned GLIMS dependency; run python -B scripts/prepare_resources.py')
 raw=path.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=row['source_sha256']:raise RuntimeError('GLIMS source checksum mismatch')
 tree=ast.parse(raw.decode('utf-8-sig'));node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
 if hashlib.sha256(ast.dump(node,include_attributes=False).encode()).hexdigest()!=row['ast_sha256']:raise RuntimeError('GLIMS function differs from validated algorithm')
 ns={'np':np};exec(compile(ast.Module(body=[node],type_ignores=[]),str(path),'exec'),ns);return ns[name]
_biased_candidate_positions=load('_biased_candidate_positions')
_select_routes_to_destroy=load('_select_routes_to_destroy')
calculate_direct_route_operating_cost=load('calculate_direct_route_operating_cost')
