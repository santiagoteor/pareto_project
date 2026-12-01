"""Host resource locations only; no scientific settings or dependency changes."""
import os,shutil
from pathlib import Path
from bootstrap import PROJECT

def glims_root(settings):
    # Separate from portable_runtime's pinned economic-code GLIMS_ROOT: that
    # variable can point at a legacy snapshot without OSRM data.
    value=os.environ.get('PARETO_GLIMS_ROOT') or settings.get('glims_root')
    if not value:raise ValueError('Set glims_root in the configuration or PARETO_GLIMS_ROOT')
    p=Path(value).expanduser()
    return (p if p.is_absolute() else PROJECT/p).resolve()

def chrome_executable():
    override=os.environ.get('CHROME_EXECUTABLE')
    if override:
        candidate=shutil.which(override) or str(Path(override).expanduser())
        if not Path(candidate).is_file():raise FileNotFoundError('CHROME_EXECUTABLE not found: '+override)
        return candidate
    for name in ['google-chrome','chromium','chromium-browser','chrome']:
        found=shutil.which(name)
        if found:return found
    for name in ['C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Google/Chrome/Application/chrome.exe']:
        if Path(name).is_file():return name
    local=os.environ.get('LOCALAPPDATA')
    if local:
        p=Path(local)/'Google/Chrome/Application/chrome.exe'
        if p.is_file():return str(p)
    raise FileNotFoundError('Chrome/Chromium not found; set CHROME_EXECUTABLE')
