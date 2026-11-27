_portable_guard_roots=set()
"""Prevent implicit external writes before importing any GLIMS component."""
import hashlib,json,os,subprocess,sys
from portable_runtime import Path

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def install_guard(allowed):
    allowed=Path(allowed).resolve()
    global _portable_guard_roots
    if str(allowed) in _portable_guard_roots:return
    _portable_guard_roots.add(str(allowed))
    def check(p):
        if isinstance(p,int) or p is None:return
        target=Path(os.fsdecode(p)).resolve()
        from bootstrap import PROJECT
        permitted=target.is_relative_to(PROJECT/'outputs') or target.is_relative_to(PROJECT/'cache')
        if not permitted or not target.is_relative_to(allowed):raise PermissionError('External write prevented: '+str(target))
    def audit(event,args):
        if event=='open':
            path,mode,flags=args
            if any(c in (mode or '') for c in 'wax+') or flags & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND):check(path)
        elif event in ('os.remove','os.rmdir','os.mkdir','os.chmod','os.utime','os.truncate'):check(args[0])
        elif event in ('os.rename','os.link','os.symlink'):
            check(args[0]);check(args[1])
    sys.addaudithook(audit)

def snapshot(root):
    root=Path(root);files={}
    for parent,dirs,names in os.walk(root):
        dirs[:]=[d for d in dirs if d not in ('.git','.venv','.venv-traffic','__pycache__')]
        for name in names:
            p=Path(parent)/name;s=p.stat();files[str(p.relative_to(root))]=[s.st_size,s.st_mtime_ns]
    def git(*args):
        r=subprocess.run(['git','--no-optional-locks','-C',str(root),*args],capture_output=True)
        return dict(returncode=r.returncode,stdout=r.stdout.decode('utf-8',errors='replace'),stderr=r.stderr.decode('utf-8',errors='replace'))
    diff=git('diff','--no-ext-diff','--binary')
    return dict(root=str(root),files=files,head=git('rev-parse','HEAD'),status=git('status','--porcelain=v1','--untracked-files=normal'),
                diff_sha256=hashlib.sha256(diff['stdout'].encode()).hexdigest(),
                git_index_sha256=sha(root/'.git/index') if (root/'.git/index').is_file() else None)

def differences(before,after):
    result={}
    for k in before:
        if before[k]==after[k]:continue
        if k=='files':result[k]=[p for p in sorted(set(before[k])|set(after[k])) if before[k].get(p)!=after[k].get(p)]
        else:result[k]=dict(before=before[k],after=after[k])
    return result
