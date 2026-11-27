"""Atomic research-extension checkpoints, not an alternative experiment engine."""
import csv,json,os,time
from contextlib import contextmanager
from datetime import datetime,timezone
from portable_runtime import Path
from evaluator import read,sha
from regression import HERE

PROGRESS=HERE/'progress'
OUT=HERE/'runs/extension-007'

def replace_file(source,target):
    # Retry transient Windows reader/antivirus sharing violations, preserving
    # the same completed temporary bytes and atomic replacement semantics.
    for attempt in range(101):
        try:os.replace(source,target);return
        except PermissionError:
            if attempt==100:raise
            time.sleep(.05)


def atomic(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_name(path.name+'.tmp')
    temp.write_text(json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8');replace_file(temp,path)


def atomic_text(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_name(path.name+'.tmp');temp.write_text(value,encoding='utf-8');replace_file(temp,path)


def atomic_append(path,value):
    """Append a complete UTF-8 entry while preserving every existing byte."""
    path=Path(path);temp=path.with_name(path.name+'.tmp')
    temp.write_bytes(path.read_bytes()+value.encode('utf-8'));replace_file(temp,path)

def _checkpoint(batch,status,reason='',**state):
    cp=read(PROGRESS/'CHECKPOINT.json');cp.update(state)
    cp.update(status=status,current_batch=batch,last_update_utc=datetime.now(timezone.utc).isoformat(),last_note=reason)
    parts=batch.removeprefix('STAT-').removeprefix('W2023-').split('-')
    if len(parts)==3 and parts[0] in ('N8','N20','N50'):
        cp.update(instance_size=int(parts[0][1:]),neighborhood=parts[1],mode=parts[2],current_window='2023-2025' if batch.startswith('W2023-') else '2024-2025')
        if batch.startswith('STAT-'):cp['current_window']='Three fixed historical-window sensitivities'
        if 'phase' not in state:cp['phase']='Fixed-portfolio robustness' if batch.startswith('STAT-') else ('conditional historical-window optimization' if batch.startswith('W2023-') else 'baseline optimization')
    manifest=PROGRESS/'EXPERIMENT_MANIFEST.csv'
    with manifest.open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
    if not any(r['batch_id']==batch for r in rows):
        row={k:'' for k in rows[0]};row.update(batch_id=batch,phase='conditional_window' if batch.startswith('W2023-') else 'extension',scenario='2023-2025' if batch.startswith('W2023-') else '',output='runs/extension-007/window-search/'+batch.removeprefix('W2023-'))
        if batch.startswith('STAT-'):row.update(phase='sensitivity',scenario='Three historical windows',output='runs/extension-007/analysis/'+batch.removeprefix('STAT-'))
        if len(parts)==3 and parts[0] in ('N8','N20','N50'):row.update(size=parts[0][1:],neighborhood=parts[1],mode=parts[2])
        rows.append(row)
    for row in rows:
        if row['batch_id']==batch:
            row.update(status=status,reason=reason)
            if batch.startswith(('N20-','N50-')):row['output']='runs/extension-007/'+batch
    temporary=manifest.with_name(manifest.name+'.tmp')
    with temporary.open('w',encoding='utf-8',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    replace_file(temporary,manifest)
    cp['completed_batches']=[r['batch_id'] for r in rows if r['status'] in ('Completed','Verified')]
    cp['pending_batches']=[r['batch_id'] for r in rows if r['status'] not in ('Completed','Verified','Skipped with justification')]
    if status in ('Completed','Verified'):cp['last_successful_checkpoint']=batch
    atomic(PROGRESS/'CHECKPOINT.json',cp)
    text='# Persistent extension progress\n\nFull researcher scope: TASK_SCOPE.md. Latest machine state: CHECKPOINT.json.\n\n'
    text+=f'Current batch: {batch}; status: {status}.\n\n{reason}\n\n'
    text+='|Batch|Status|Reason|\n|---|---|---|\n'+'\n'.join(f"|{r['batch_id']}|{r['status']}|{r['reason']}|" for r in rows)
    text+='\n\nProtected: manuscripts, original153/pilot13/harmonized182, frozen Sant Antoni N20 and all campaigns through statistical-006. Scientific bounds: partial observed history, fixed cost model/support semantics, no permanent coverage cuts,2022 excluded, no algorithm-superiority campaign.\n\nNext action: '+cp.get('next_action','Inspect actual per-batch manifests and continue first unfinished item.')+'\n'
    atomic_text(PROGRESS/'PROGRESS.md',text)

def seal(folder,extra=None):
    folder=Path(folder)
    atomic(folder/'SUCCESS.json',dict(success=True,**(extra or {}),outputs_sha256={str(p.relative_to(folder)):sha(p) for p in folder.rglob('*') if p.is_file() and p.name!='SUCCESS.json' and not p.name.endswith('.tmp')}))

def verified(folder):
    folder=Path(folder);path=folder/'SUCCESS.json'
    if not path.exists():return False
    record=read(path)
    if not record['success']:return False
    for n,h in record['outputs_sha256'].items():
        if sha(folder/n)!=h:raise RuntimeError('Changed sealed extension artifact: '+str(folder/n))
    return True


@contextmanager
def lock(path):
    """Local Windows byte lock; no Git or external-process modifications."""
    from portable_runtime import msvcrt
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('a+b') as stream:
        if path.stat().st_size==0:stream.write(b'0');stream.flush()
        while True:
            stream.seek(0)
            try:msvcrt.locking(stream.fileno(),msvcrt.LK_NBLCK,1);break
            except OSError:time.sleep(1)
        try:yield
        finally:stream.seek(0);msvcrt.locking(stream.fileno(),msvcrt.LK_UNLCK,1)


def checkpoint(batch,status,reason='',**state):
    with lock(PROGRESS/'checkpoint.lock'):_checkpoint(batch,status,reason,**state)
