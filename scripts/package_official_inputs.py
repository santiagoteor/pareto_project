"""Package only hash-pinned prepared inputs, never search results/checkpoints."""
import argparse,json,hashlib,zipfile
from pathlib import Path
P=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    a=argparse.ArgumentParser();a.add_argument('--config',action='append',required=True);a.add_argument('--output',type=Path,required=True);args=a.parse_args()
    if args.output.exists():raise ValueError('Never overwrite an existing input package')
    files={}
    for c in args.config:
        config=json.loads((P/c).read_text());files[c]=sha(P/c)
        for entry in config['prepared']['files'].values():
            path=(P/entry['path']).resolve()
            if not path.is_relative_to(P.resolve()):raise ValueError('Input lies outside project; explicit portable export required')
            if sha(path)!=entry['sha256']:raise ValueError('Changed prepared input: '+entry['path'])
            files[path.relative_to(P).as_posix()]=entry['sha256']
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(args.output,'x',zipfile.ZIP_DEFLATED) as z:
        for relative in files:z.write(P/relative,relative)
        z.writestr('OFFICIAL_INPUT_MANIFEST.json',json.dumps({'files':files,'scope':'Prepared inputs only; no optimization results or checkpoints','base_resources':'resources/reference-inputs.json'},indent=2))
    print(json.dumps({'archive':str(args.output.resolve()),'sha256':sha(args.output),'files':len(files)}))
if __name__=='__main__':main()
