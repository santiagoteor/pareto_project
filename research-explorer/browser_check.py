"""Tiny stdlib Chrome DevTools client for local-only UI verification."""
import base64,json,os,socket,struct,time,urllib.request
class DevTools:
    def __init__(self,url):
        from urllib.parse import urlsplit
        u=urlsplit(url);self.s=socket.create_connection((u.hostname,u.port),timeout=20);key=base64.b64encode(os.urandom(16)).decode()
        self.s.sendall((f'GET {u.path} HTTP/1.1\r\nHost: {u.hostname}:{u.port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n').encode())
        header=b''
        while not header.endswith(b'\r\n\r\n'):header+=self.s.recv(1)
        assert header.startswith(b'HTTP/1.1 101 '),header
        self.seq=0
    def exact(self,n):
        b=b''
        while len(b)<n:
            p=self.s.recv(n-len(b))
            if not p:raise ConnectionError('Browser connection closed')
            b+=p
        return b
    def call(self,method,**params):
        self.seq+=1;data=json.dumps({'id':self.seq,'method':method,'params':params}).encode();n=len(data);mask=os.urandom(4)
        frame=bytes([129])+(bytes([128+n]) if n<126 else (bytes([254])+struct.pack('!H',n) if n<65536 else bytes([255])+struct.pack('!Q',n)))+mask+bytes(v^mask[i%4] for i,v in enumerate(data));self.s.sendall(frame)
        while True:
            a,b=self.exact(2);length=b&127
            if length==126:length=struct.unpack('!H',self.exact(2))[0]
            elif length==127:length=struct.unpack('!Q',self.exact(8))[0]
            m=self.exact(4) if b&128 else None;data=self.exact(length)
            if m:data=bytes(v^m[i%4] for i,v in enumerate(data))
            if a&15==8:raise ConnectionError('Browser closed socket')
            if a&15!=1:continue
            obj=json.loads(data)
            if obj.get('id')==self.seq:
                if 'error' in obj:raise RuntimeError(obj['error'])
                return obj.get('result',{})
    def evaluate(self,expression):
        r=self.call('Runtime.evaluate',expression=expression,returnByValue=True)
        if 'exceptionDetails' in r:raise RuntimeError(r['exceptionDetails'])
        return r.get('result',{}).get('value')
    def close(self):self.s.close()

def connect(profile):
    active=profile/'DevToolsActivePort'
    for _ in range(100):
        if active.exists():
            port=active.read_text().splitlines()[0]
            try:
                with urllib.request.urlopen('http://127.0.0.1:'+port+'/json',timeout=2) as f:pages=json.load(f)
                page=next((p for p in pages if p['type']=='page'),None)
                if page:return DevTools(page['webSocketDebuggerUrl'])
            except (OSError,ValueError):pass
        time.sleep(.1)
    raise RuntimeError('Local headless browser not ready')
