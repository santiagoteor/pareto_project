"""Reboot-safe process discovery and fail-closed parent campaign protection."""
import json,os,subprocess
from contextlib import ExitStack
from pathlib import Path

def discover_processes():
    if os.name!='nt':raise RuntimeError('No verified process discovery for this platform; recovery remains blocked')
    command="$ErrorActionPreference='Stop'; Get-CimInstance Win32_Process -Filter \"Name='python.exe' OR Name='pythonw.exe'\" | Select-Object ProcessId,ParentProcessId,CreationDate,CommandLine | ConvertTo-Json -Compress"
    result=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',command],capture_output=True,text=True,check=True,timeout=30,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    rows=json.loads(result.stdout) if result.stdout.strip() else []
    rows=rows if isinstance(rows,list) else [rows]
    if not any(int(r['ProcessId'])==os.getpid() for r in rows):raise RuntimeError('Process inventory omitted the observer; recovery remains blocked')
    return rows

def live_campaigns(rows,own_pid=None):
    # Generic controller/worker matches conservatively protect orphan processes.
    markers=('experiments.scientific_campaign','experiments.scientific_pending_recovery','dp-start-recovery/wait_and_recover.py','unified-r3/controlled_handoff')
    matched={int(r['ProcessId']) for r in rows if int(r['ProcessId'])!=own_pid and any(m in str(r.get('CommandLine') or '').lower().replace('\\','/') for m in markers)}
    while True:
        children={int(r['ProcessId']) for r in rows if int(r.get('ParentProcessId') or 0) in matched and int(r['ProcessId'])!=own_pid}
        if children<=matched:break
        matched|=children
    return [{'pid':int(r['ProcessId']),'parent_pid':int(r.get('ParentProcessId') or 0),'creation':r.get('CreationDate')} for r in rows if int(r['ProcessId']) in matched]

def terminal_parents(parents):
    problems=[]
    for parent in parents:
        try:state=json.loads((Path(parent)/'PROGRESS.json').read_text(encoding='utf-8'))
        except (OSError,ValueError) as error:problems.append({'parent':str(parent),'reason':'checkpoint_unreadable','error':type(error).__name__});continue
        if state.get('status') not in ('complete','finished_with_blocked') or state.get('active') is not None:
            problems.append({'parent':str(parent),'reason':'parent_not_terminal','status':state.get('status'),'active_task':(state.get('active') or {}).get('task')})
    return problems

def parent_locks(parents):
    from portable_runtime import file_lock
    stack=ExitStack()
    try:
        for parent in parents:
            for name in ('COORDINATOR.lock','CONTROLLER.lock'):
                stack.enter_context(file_lock(Path(parent)/name,blocking=False,native=True))
    except BaseException:stack.close();raise
    return stack

def try_parent_lease(parents,scan=None):
    scan=scan or discover_processes
    live=live_campaigns(scan(),os.getpid())
    if live:return None,{'phase':'waiting_live_campaigns','live_processes':live}
    pending=terminal_parents(parents)
    if pending:return None,{'phase':'waiting_terminal_checkpoints','parents':pending}
    try:lease=parent_locks(parents)
    except OSError:return None,{'phase':'waiting_parent_locks'}
    try:
        live=live_campaigns(scan(),os.getpid());pending=terminal_parents(parents)
        if live or pending:
            lease.close();return None,{'phase':'parent_state_changed','live_processes':live,'parents':pending}
        return lease,{'phase':'exclusive_parent_lease_acquired'}
    except BaseException:lease.close();raise
