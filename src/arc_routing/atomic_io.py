"""Same-directory durable atomic output, with bounded Windows sharing retries."""
import errno,os,tempfile,time
from pathlib import Path

def same_content(a,b):
    try:
        if a.stat().st_size!=b.stat().st_size:return False
        with a.open('rb') as left,b.open('rb') as right:
            while True:
                x=left.read(1024*1024);y=right.read(1024*1024)
                if x!=y:return False
                if not x:return True
    except FileNotFoundError:return False

def transient(error):
    return getattr(error,'winerror',None) in (5,32,33,1224) or error.errno in (errno.EACCES,errno.EPERM,errno.EBUSY)

def commit_temp(temporary,path,*,attempts=8,delay=.05):
    temporary=Path(temporary);path=Path(path)
    if attempts<1:raise ValueError('Positive atomic-write attempt count required')
    for i in range(attempts):
        try:
            # Reuse only a byte-for-byte verified complete destination; no blind exists() hit.
            if same_content(temporary,path):temporary.unlink();return
            os.replace(temporary,path);return
        except OSError as error:
            if not transient(error) or i+1==attempts:
                error.add_note('Atomic output not committed; staged file preserved: '+str(temporary)+'; destination: '+str(path))
                raise
            time.sleep(min(delay*2**i,.5))

def atomic_write(path,writer,*,encoding='utf-8',newline='',attempts=8,delay=.05):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    fd,temporary=tempfile.mkstemp(prefix=path.name+'.',suffix='.tmp',dir=path.parent)
    try:
        with os.fdopen(fd,'w',encoding=encoding,newline=newline) as stream:
            writer(stream);stream.flush();os.fsync(stream.fileno())
    except BaseException as error:
        error.add_note('Staged output preserved for diagnosis (possibly incomplete): '+str(temporary));raise
    commit_temp(temporary,path,attempts=attempts,delay=delay)
