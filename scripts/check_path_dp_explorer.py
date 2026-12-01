"""Focused offline smoke test of the new development view; no scientific replay."""
import base64,json,os,subprocess,sys,time
from pathlib import Path
from bootstrap import CODE
sys.path.insert(0,str(CODE/'research-explorer'))
from browser_check import connect

def main():
    root=CODE/'research-explorer/development';qa=root/'qa';qa.mkdir(exist_ok=True)
    browser=Path('C:/Program Files/Google/Chrome/Application/chrome.exe')
    if not browser.exists():raise FileNotFoundError('Existing Chrome unavailable; no installation attempted')
    profile=qa/('profile-'+str(os.getpid()));screens=[]
    process=subprocess.Popen([str(browser),'--headless=new','--disable-background-networking','--disable-extensions','--disable-sync','--no-first-run','--disable-gpu','--user-data-dir='+str(profile),'--remote-debugging-port=0','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    client=None
    try:
        client=connect(profile)
        for width,height,dark in [(1366,768,False),(1366,768,True),(1920,1080,False),(390,844,False)]:
            client.call('Emulation.setDeviceMetricsOverride',width=width,height=height,deviceScaleFactor=1,mobile=False)
            client.call('Emulation.setEmulatedMedia',features=[dict(name='prefers-color-scheme',value='dark' if dark else 'light')])
            client.call('Page.navigate',url=(root/'index.html').as_uri())
            for _ in range(100):
                if client.evaluate('window.developmentReady===true'):break
                time.sleep(.1)
            assert client.evaluate('window.developmentReady===true'),'Development page failed to initialize'
            assert not client.evaluate('document.documentElement.scrollWidth>innerWidth+1'),'Page overflow'
            assert client.evaluate("document.querySelectorAll('#plot circle').length>0"),'No saved data plotted'
            client.evaluate("document.querySelector('#plot circle').dispatchEvent(new Event('click'))")
            assert client.evaluate("document.getElementById('detail').textContent.includes('coste')"),'Point inspection failed'
            # Switch to an exact-certified N8 case and an unexecuted combination.
            client.evaluate("document.getElementById('size').value='8';document.getElementById('seeds').value='42';document.getElementById('iterations').value='40';draw()")
            assert client.evaluate("document.getElementById('legend').textContent.includes('exact')"),'Exact overlay absent'
            client.evaluate("document.getElementById('iterations').value='100';draw()")
            assert client.evaluate("document.getElementById('plot').textContent.includes('no se ejecutó')"),'Absent data must not be inferred'
            client.evaluate("document.getElementById('size').value='20';document.getElementById('iterations').value='40';draw();document.getElementById('plot').scrollIntoView()")
            name=f'{width}-{height}-'+('dark' if dark else 'light')+'.png'
            (qa/name).write_bytes(base64.b64decode(client.call('Page.captureScreenshot',format='png')['data']))
            screens.append(dict(width=width,height=height,dark=dark,point_inspection=True,exact_overlay=True,missing_case_explicit=True,no_page_overflow=True,screenshot=name))
    finally:
        if client:
            try:client.call('Browser.close')
            except (OSError,ConnectionError):pass
            client.close()
        try:process.wait(timeout=10)
        except subprocess.TimeoutExpired:process.terminate();process.wait(timeout=5)
    (qa/'RESULTS.json').write_text(json.dumps(dict(passed=True,screens=screens,scientific_evaluations=0,browser_stopped=True),indent=2),encoding='utf-8')
    print('Development Explorer checked:',len(screens),'viewports; browser stopped')
if __name__=='__main__':main()
