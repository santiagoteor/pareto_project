"""Verify unchanged original Explorer evidence and normalize edited presentation text."""
from pathlib import Path
import json,hashlib
from bootstrap import CODE

def main():
    root=CODE/'research-explorer';baseline=json.loads((root/'qa/REFINEMENT_BASELINE.json').read_text(encoding='utf-8'))
    actual={name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in baseline}
    assert actual==baseline,'Original evidence changed'
    assert (root/'development/index.html').is_file()
    assert (CODE/'docs/development-20261201/SESSION_REPORT.md').is_file()
    # Presentation only: source-hashed scientific modules and frozen evidence
    # are deliberately excluded from byte normalization.
    for name in ['research-explorer/README.md','research-explorer/template.html','research-explorer/development-template.html','scripts/export_path_dp_explorer.py','scripts/report_path_dp.py']:
        path=CODE/name;body=path.read_text(encoding='utf-8-sig').replace('\r\n','\n').rstrip()+'\n'
        with path.open('w',encoding='utf-8',newline='\n') as f:f.write(body)
    (root/'development/qa/PRESERVATION.json').write_text(json.dumps(dict(preserved=True,hashes=actual,scientific_evaluations=0),indent=2),encoding='utf-8')
    print('Original Explorer evidence and manuscript assets unchanged; edited presentation text normalized')
if __name__=='__main__':main()
