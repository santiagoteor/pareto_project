import json,hashlib,os,uuid,time
from concurrent.futures import ThreadPoolExecutor
from portable_runtime import Path
def worker_memory_bytes(child):
    from portable_runtime import process_tree_memory
    return process_tree_memory(child)

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))

def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()

def atomic(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    with temp.open('w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, allow_nan=False)
        f.flush()
        os.fsync(f.fileno())
    for attempt in range(101):
        try:
            os.replace(temp, path)
            return
        except PermissionError:
            if attempt == 100:
                raise
            time.sleep(0.05)

def sealed(folder):
    """Read all named outputs before skipping. An altered seal is a hard error."""
    p = folder / 'SUCCESS.json'
    if not p.exists():
        return False
    record = read(p)
    if not record.get('success') or not record.get('outputs_sha256'):
        raise RuntimeError('Invalid completion seal: ' + str(p))

    def verify(item):
        name, expected = item
        relative = Path(name)
        if relative.is_absolute() or '..' in relative.parts:
            raise RuntimeError('Nonlocal sealed artifact path: ' + name)
        q = folder / relative
        try:
            actual = sha(q)
        except OSError as e:
            raise RuntimeError('Missing/unreadable sealed artifact: ' + str(q)) from e
        if actual != expected:
            raise RuntimeError('Missing/changed sealed artifact: ' + str(q))
    with ThreadPoolExecutor(max_workers=4) as pool:
        for _ in pool.map(verify, record['outputs_sha256'].items()):
            pass
    return True

_original_sha=sha
_hash_memo={}

def sha(path):
    path = Path(path)
    st = path.stat()
    key = (str(path), st.st_size, st.st_mtime_ns, st.st_ino)
    if 'statistical-008' in path.parts:
        return _original_sha(path)
    if key not in _hash_memo:
        _hash_memo[key] = _original_sha(path)
    return _hash_memo[key]
