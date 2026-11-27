"""One final notification, reusing the read-only GLIMS SMTP implementation."""
import getpass,importlib.util,os,time
from pathlib import Path

class FinalNotification:
 def __init__(self,enabled,prompt,out):self.enabled=enabled;self.prompt=prompt;self.out=Path(out);self.state='failed';self.sent=False
 def __enter__(self):
  self.started=time.monotonic();self.credentials={k:v for k,v in os.environ.items() if k.startswith(('GLIMS_SMTP_','GLIMS_EMAIL_'))}
  if self.enabled and self.prompt:self.credentials['GLIMS_SMTP_PASSWORD']=getpass.getpass('SMTP password (memory only): ')
  for k in self.credentials:os.environ.pop(k,None)
  return self
 def __exit__(self,kind,error,tb):
  from experiments.run import atomic
  if kind:self.state='failed'
  status=dict(state=self.state,elapsed_seconds=time.monotonic()-self.started,output=str(self.out),email_requested=self.enabled,email_sent=False)
  if self.enabled:
   from portable_runtime import PROJECTS
   tool=PROJECTS/'GLIMS/tools/run_with_email.py'
   try:
    spec=importlib.util.spec_from_file_location('readonly_glims_notification',tool);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    os.environ.update(self.credentials)
    module.send_email(None,'[Vehicles] '+self.state.upper(),f"State: {self.state}\nElapsed: {status['elapsed_seconds']:.1f} seconds\nOutputs/logs: {self.out}\n")
    self.sent=True;status['email_sent']=True
   except Exception as exc:status['email_error_type']=type(exc).__name__  # Never log SMTP payloads or credential values.
   finally:
    for k in self.credentials:os.environ.pop(k,None)
  self.credentials.clear();atomic(self.out/'notification.json',status)
  return False
