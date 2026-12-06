"""Scientific CLI: official approved routing; legacy commands remain reproducible."""
import sys
from bootstrap import activate
activate()
if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=='analysis':
        del sys.argv[1]
        from src.reporting.final_analysis import main
    elif len(sys.argv)>1 and sys.argv[1]=='official':
        del sys.argv[1]
        from experiments.official_routing import main
    else:
        from experiments.controller import main
    raise SystemExit(main())
