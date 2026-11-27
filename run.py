"""Scientific experimentation project CLI."""
from bootstrap import activate
activate()
from experiments.controller import main
if __name__=="__main__":raise SystemExit(main())
