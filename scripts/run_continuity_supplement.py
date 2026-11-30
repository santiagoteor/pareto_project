"""Affected cells only; isolated runtime, exact certificates, original budgets."""
import os,subprocess,time,shutil,json,zipfile
from pathlib import Path
from bootstrap import activate,PROJECT
activate()
from src.arc_routing.common import read,save,sha
from experiments.arc_extension import hydrate,persistent
from scripts.certify_full_path_pairs import certify
P=PROJECT;BASE=P/'outputs/arc/definitive/20261128T125420Z';OUT=P/'outputs/arc/continuity-20261130';RUNTIME=P/'research/runtime-snapshots/continuity-20261130'

def main():
 OUT.mkdir(exist_ok=True)
 if not RUNTIME.exists():
  shutil.copytree(P/'research/runtime-snapshots/distance-parent-20261129',RUNTIME)
  for name in ['catalogue.py','search.py']:shutil.copy2(P/'src/arc_routing'/name,RUNTIME/'src/arc_routing'/name)
  f=RUNTIME/'experiments/arc_campaign.py';s=f.read_text();s=s.replace("PROJECT/'docs/ARC_EXTENSION_PROGRESS.json'","LAST_OUT/'PROGRESS.json'");f.write_text(s)
  save(OUT/'RUNTIME_SOURCES.json',{str(f.relative_to(RUNTIME)):sha(f) for f in RUNTIME.rglob('*.py')})
 for size in [20,50]:
  root=OUT/f'N{size}';root.mkdir(exist_ok=True);src=BASE/f'N{size}/B08/driving';stage=f'N{size}/B08/driving/acquisition'
  while not (src/'catalogue.json').exists() or stage not in read(BASE/'CHECKPOINT.json')['completed']:
   save(OUT/'WAITING.json',dict(size=size,required_stage=stage));time.sleep(30)
  cfg=read(P/'configs/arc-definitive.json');cfg.update(sizes=[size],neighborhoods=['B08'],modes=['driving']);config=P/f'configs/arc-continuity-N{size}-20261130.json'
  if config.exists():assert read(config)==cfg
  else:save(config,cfg)
  if not (root/'PREPARED.json').exists():
   cat=hydrate(src/'catalogue.json');receipt=read(src/'datasets.json')['economic_priority'];container='pareto-continuity-'+receipt['identity']
   exists=subprocess.run(['docker','inspect',container],capture_output=True).returncode==0
   if not exists:
    subprocess.run(['docker','run','-d','--name',container,'-p','127.0.0.1::5000','-v',receipt['folder']+':/data:ro',receipt['image'],'osrm-routed','-t','1','--algorithm','mld','/data/network.osrm'],check=True,capture_output=True)
   try:cat=certify(cat,8,root/'witnesses',container)
   finally:subprocess.run(['docker','stop',container],capture_output=True)
   assert cat.get('path_transitions'),'No full-path pair certified; stop, do not weaken rules'
   folder=root/f'N{size}/B08/driving';folder.mkdir(parents=True,exist_ok=True);save(folder/'catalogue.json',persistent(cat))
   for name in ['datasets.json','preprocessing.json']:shutil.copy2(src/name,folder/name)
   for name in ['instance.json','instance_provenance.json']:shutil.copy2(src.parent/name,folder.parent/name)
   save(root/'CHECKPOINT.json',dict(completed=[stage],status='prepared; original acquired paths plus exact full-pair certificates'))
   save(root/'PREPARED.json',dict(original_catalogue=str(src/'catalogue.json'),original_sha256=sha(src/'catalogue.json'),additional_path_pairs=len(cat['path_transitions']),original_paths_unchanged=True,config_sha256=sha(config),certifier_sha256=sha(P/'scripts/certify_full_path_pairs.py'),no_previous_optimization_imported=True))
  env=dict(os.environ,PARETO_PROJECT_ROOT=str(P),PYTHONPATH=str(RUNTIME),PYTHONDONTWRITEBYTECODE='1')
  print('Affected-case supplement:',size,root,flush=True)
  r=subprocess.run([str(P/'.venv/Scripts/python.exe'),'-B','-m','experiments.arc_campaign','--config',str(config.relative_to(P)),'--resume',str(root)],cwd=RUNTIME,env=env)
  save(OUT/f'N{size}-EXIT.json',dict(exit_code=r.returncode))
  if r.returncode:raise RuntimeError('Supplement failed; completed stages preserved')
 save(OUT/'COMPLETE.json',dict(sizes=[20,50],scope='B08 driving only; original experiments preserved'))
if __name__=='__main__':main()
