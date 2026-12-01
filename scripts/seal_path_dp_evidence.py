"""Focused integrity receipt for this development output only; no scientific replay."""
import hashlib,zipfile
from bootstrap import activate,CODE
activate()
from src.arc_routing.common import read,save,sha
from experiments.path_dp_study import OUT

def main():
    objects={};receipts={};requirements=[];inputs={}
    for z in OUT.glob('N*/sources.zip'):
        with zipfile.ZipFile(z) as archive:
            for name in archive.namelist():
                body=archive.read(name);objects[hashlib.sha256(body).hexdigest()]=body
    for file in OUT.rglob('COMPLETE.json'):
        r=read(file);assert r.get('complete');root=file.parent
        receipts[str(root.relative_to(OUT))]={p.name:sha(p) for p in [file,root/'front.json',root/'TASK.json'] if p.exists()}
        src=root/'SOURCES.json'
        if src.exists():
            for name,digest in read(src).items():
                p=CODE/name
                if digest not in objects and p.is_file() and sha(p)==digest:objects[digest]=p.read_bytes()
                requirements.append(dict(case=str(root.relative_to(OUT)),source=name,sha256=digest))
        meta=r.get('input_identity')
        if meta:
            for key in ['catalogue','instance']:
                path=meta[key];expected=meta[key+'_sha256']
                if path not in inputs:inputs[path]=dict(expected=expected,actual=sha(path))
    assert all(v['actual']==v['expected'] for v in inputs.values()),'A frozen development input changed'
    frozen=OUT/'frozen_sources';frozen.mkdir(exist_ok=True)
    for digest,body in objects.items():
        dest=frozen/(digest+'.py')
        if dest.exists():assert sha(dest)==digest
        else:dest.write_bytes(body)
    missing=[r for r in requirements if r['sha256'] not in objects]
    save(OUT/'analysis/INTEGRITY.json',dict(complete_receipts=len(receipts),receipt_hashes=receipts,input_checks=inputs,source_requirements=len(requirements),frozen_source_objects=len(objects),missing_source_objects=missing,
        scope='Focused checks of newly generated development receipts and referenced inputs only; no historical campaign audit or objective replay'))
    save(frozen/'INDEX.json',requirements)
    print('Integrity:',len(receipts),'sealed tasks;',len(objects),'source objects;',len(missing),'missing; frozen inputs match')
if __name__=='__main__':main()
