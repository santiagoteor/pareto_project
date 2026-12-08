"""Render every page of the editorial revision using the existing PDF environment."""
from pathlib import Path
import fitz,json,re,hashlib,os
ROOT=Path(__file__).resolve().parents[1];OUT=Path(os.environ.get('PUBLICATION_PDF_REVIEW_OUT',str(ROOT/'docs/editorial-review-20261208/pdf-review')))
def main():
 OUT.mkdir(parents=True,exist_ok=True);records=[]
 for name in ['main','supplementary']:
  path=Path(os.environ['PUBLICATION_MAIN_PDF']) if name=='main' and os.environ.get('PUBLICATION_MAIN_PDF') else ROOT/'paper/vehicles'/f'{name}.pdf';doc=fitz.open(path);folder=OUT/name;folder.mkdir(exist_ok=True);text='\n'.join(p.get_text() for p in doc)
  assert '\ufffd' not in text and not re.search(r'glims|codex|chatgpt|claude',text+json.dumps(doc.metadata),re.I)
  for i,page in enumerate(doc):page.get_pixmap(matrix=fitz.Matrix(1.35,1.35)).save(folder/f'page-{i+1}.png')
  (folder/'text.txt').write_text(text,encoding='utf-8');records.append(dict(document=name,pages=len(doc),words=len(text.split()),rendered_pages=list(range(1,len(doc)+1)),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),pdf_header=path.read_bytes()[:8].decode(),missing_glyph_replacements=False,prohibited_terms=False))
 (OUT/'REVIEW.json').write_text(json.dumps(records,indent=2),encoding='utf-8');print(json.dumps(records))
if __name__=='__main__':main()
