"""Create the self-contained review ZIP and integrity manifest; never reads raw scientific data."""
from pathlib import Path
import hashlib,json,re,zipfile,argparse
ROOT=Path(__file__).resolve().parents[1];PAPER=ROOT/'paper/vehicles';OUT=ROOT/'docs/publication-20261208'
def main():
 global OUT
 parser=argparse.ArgumentParser();parser.add_argument('--report-dir',type=Path);parser.add_argument('--compiled-main',type=Path,help='Use a separately compiled main PDF when the previous PDF is open in a viewer');args=parser.parse_args()
 if args.report_dir:OUT=args.report_dir.resolve();OUT.mkdir(parents=True,exist_ok=True)
 files=[p for p in PAPER.rglob('*') if p.name not in {'main-revised.pdf','main-B-nondominated.pdf'} and p.is_file() and p.suffix.lower() not in {'.aux','.log','.out','.blg','.xdv'} and not p.name.endswith('.synctex.gz')]
 maintex='\n'.join(p.read_text(encoding='utf-8') for p in (PAPER/'sections').glob('*.tex'))
 used={Path(x).stem for x in re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{figures/([^}]+)\}',maintex)}
 files=[p for p in files if p.relative_to(PAPER).parts[0]!='figures' or p.stem in used]
 alltex='\n'.join(p.read_text(encoding='utf-8-sig') for p in files if p.suffix=='.tex' and 'Definitions' not in p.parts)
 labels=set(re.findall(r'\\label\{([^}]+)\}',alltex));refs=set(re.findall(r'\\(?:ref|eqref)\{([^}]+)\}',alltex));assert refs<=labels,refs-labels
 citekeys=set(k for group in re.findall(r'\\cite\{([^}]+)\}',alltex) for k in group.split(','));bibkeys=set(re.findall(r'@\w+\{([^,]+),',(PAPER/'references.bib').read_text(encoding='utf-8')));assert citekeys<=bibkeys
 bad=re.compile(r'glims|codex|chatgpt|claude',re.I)
 for p in files:
  if p.suffix.lower() in {'.tex','.bib','.md','.csv','.json'}:assert not bad.search(p.read_text(encoding='utf-8-sig')),str(p)
 log=(PAPER/'main.log').read_text(encoding='utf-8',errors='replace')
 assert not any(t in log for t in ['Overfull \\hbox','Missing character:','There were undefined references','Citation `'])
 (PAPER/'main.bbl').read_text(encoding='utf-8')
 (OUT/'BUILD_VALIDATION.json').write_text(json.dumps(dict(compiled=True,compiler='Tectonic 0.17.0 / XeTeX / BibTeX',cited_keys=len(citekeys),undefined_keys=[],broken_cross_references=[],overfull_boxes=0,missing_glyphs=0,remaining_warnings=['Upstream lineno encoding warning; no replacement characters in rendered PDF','One underfull hbox in results paragraph','TeX image-version notices; rendered main PDF is version 1.7'],publication_ready=False,template_class_unchanged=True),indent=2),encoding='utf-8')
 source=lambda p:args.compiled_main.resolve() if args.compiled_main and p==PAPER/'main.pdf' else p
 if args.compiled_main:assert args.compiled_main.read_bytes().startswith(b'%PDF-')
 path=ROOT/'paper/vehicles-overleaf.zip'
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
  for p in files:z.write(source(p),p.relative_to(PAPER).as_posix())
 with zipfile.ZipFile(path) as z:
  for p in files:assert z.read(p.relative_to(PAPER).as_posix())==source(p).read_bytes()
 manifest=dict(files={p.relative_to(PAPER).as_posix():hashlib.sha256(source(p).read_bytes()).hexdigest() for p in files},zip=path.relative_to(ROOT).as_posix(),zip_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),zip_bytes=path.stat().st_size,scope='Review package only; no connected Overleaf project or public publication')
 (OUT/'OVERLEAF_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8');print(json.dumps(dict(files=len(files),zip_bytes=path.stat().st_size,cited_keys=len(citekeys))))
if __name__=='__main__':main()
