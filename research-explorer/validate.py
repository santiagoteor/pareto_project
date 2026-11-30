"""Focused offline export/UI checks using an installed Chromium browser; no experiments."""
from pathlib import Path
import argparse,hashlib,html,json,os,re,subprocess,time,base64
from html.parser import HTMLParser

HERE=Path(__file__).resolve().parent
class Parser(HTMLParser):
    def __init__(self):super().__init__();self.ids=[];self.links=[];self.qa=False;self.result=''
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if 'id' in d:self.ids.append(d['id'])
        if tag=='a' and 'href' in d:self.links.append(d['href'])
        if tag=='pre' and d.get('id')=='qa-results':self.qa=True
    def handle_endtag(self,tag):
        if tag=='pre':self.qa=False
    def handle_data(self,data):
        if self.qa:self.result+=data

def main():
    p=argparse.ArgumentParser();p.add_argument('--browser',type=Path,default=Path('C:/Program Files/Google/Chrome/Application/chrome.exe'));p.add_argument('--root',type=Path,default=HERE);args=p.parse_args();root=args.root.resolve()
    data=json.loads((root/'data.json').read_text(encoding='utf-8'));source=(root/'index.html').read_text(encoding='utf-8');parsed=Parser();parsed.feed(source)
    assert len(parsed.ids)==len(set(parsed.ids)), 'Duplicate DOM IDs'
    assert len(data['fronts'])==168 and len(data['references'])==48 and len(data['maps'])==9
    for href in parsed.links:
        if href.startswith('#'):assert href[1:] in parsed.ids,href
        elif not href.startswith(('http:','https:','mailto:')):assert (root/href).is_file(),href
    for key,m in data['maps'].items():
        assert len(m['snaps'])==9
        assert all(s['distance_m']>=0 for s in m['snaps'])
        for alt in m['alternatives']:
            assert sorted(i for tour in alt['plan'] for i in tour)==list(range(1,9))
            assert len(alt['lines'])==len(alt['path_ids'])
            assert alt['coverage'] is not None and 0<=alt['coverage']<=1
    assert 'fetch(' not in (root/'app.js').read_text(encoding='utf-8')
    qa=root/'qa';qa.mkdir(exist_ok=True)
    results={'static_checks':'pass','scientific_evaluations':0,'html_sha256':hashlib.sha256((root/'index.html').read_bytes()).hexdigest(),'browser':str(args.browser),'screens':[]}
    baseline=qa/'REFINEMENT_BASELINE.json'
    if baseline.exists():
        preserved=json.loads(baseline.read_text(encoding='utf-8'))
        assert all(hashlib.sha256((root/name).read_bytes()).hexdigest()==digest for name,digest in preserved.items())
        results['preserved_evidence_sha256']=preserved
    if not args.browser.exists():raise FileNotFoundError('Supply --browser with an installed Chromium executable; no installation is performed.')
    from browser_check import connect
    profile=(qa/('profile-cdp-'+str(os.getpid()))).resolve();assert profile.is_relative_to(qa.resolve())
    command=[str(args.browser),'--headless=new','--disable-background-networking','--disable-extensions','--disable-sync','--disable-component-update','--no-first-run','--no-default-browser-check','--hide-scrollbars','--disable-features=MediaRouter,OptimizationHints','--user-data-dir='+str(profile),'--remote-debugging-port=0','about:blank']
    process=subprocess.Popen(command,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));client=None
    try:
        client=connect(profile)
        for label,width,height,dark in [('laptop-light',1366,768,False),('laptop-dark',1366,768,True),('desktop-light',1920,1080,False),('desktop-dark',1920,1080,True),('mobile',390,844,False)]:
            client.call('Emulation.setDeviceMetricsOverride',width=width,height=height,deviceScaleFactor=1,mobile=label=='mobile')
            client.call('Emulation.setPageScaleFactor',pageScaleFactor=1)
            client.call('Page.navigate',url=(root/'index.html').as_uri()+'?qa=1')
            receipt=None
            for _ in range(100):
                try:receipt=client.evaluate("document.getElementById('qa-results')?.textContent")
                except RuntimeError:pass
                if receipt:break
                time.sleep(.1)
            assert receipt,'Browser produced no UI receipt: '+label
            record=json.loads(receipt);assert record['passed'],record
            assert record['viewport']==width and not record['overflow'],record
            client.evaluate("document.body.classList.toggle('dark',"+str(dark).lower()+");redraw()")
            typography=client.evaluate("""(()=>{
              const style=s=>{const e=document.querySelector(s),c=getComputedStyle(e);return {font:c.fontFamily,size:parseFloat(c.fontSize),lineHeight:c.lineHeight}};
              const text=[...document.querySelectorAll('#real-plot text')].map(t=>({size:parseFloat(getComputedStyle(t).fontSize)*Math.abs(t.getScreenCTM().a)}));
              return {body:style('body'),paragraph:style('.question p'),navigation:style('nav a'),controls:style('#plot-model'),caption:style('.micro'),chartPixels:text.map(t=>t.size),zoom:window.devicePixelRatio,overflow:document.documentElement.scrollWidth>innerWidth+1};
            })()""")
            assert not typography['overflow'],typography
            assert typography['body']['size']>=16 and typography['controls']['size']>=14 and typography['caption']['size']>=12,typography
            assert all(12<=v<=14 for v in typography['chartPixels']),typography
            assert client.evaluate("renderMarkdown('# Example').startsWith('<h1>Example</h1>')"),'Document headings'
            assert client.evaluate("renderMarkdown('| A | B |\\n|---|---|\\n| 1 | 2 |').includes('<table>')"),'Document tables'
            assert not client.evaluate("renderMarkdown('## Abstract {#sec:abstract}').includes('{#')"),'Document anchor presentation'
            assert client.evaluate("document.querySelector('#point-panel h3').textContent==='Detalle de la solución seleccionada'"),'Dynamic editorial wording'
            client.evaluate('window.scrollTo(0,0)');time.sleep(.15)
            (qa/(label+'.png')).write_bytes(base64.b64decode(client.call('Page.captureScreenshot',format='png')['data']))
            record.update(viewport_requested=[width,height],screenshot=label+'.png',dark_theme=dark,typography=typography,document_tables=True)
            results['screens'].append(record)
            sections=['pareto'] if label!='mobile' else []
            if label=='laptop-light':sections=['ciudad','aprender','pareto','propuestas','biblioteca']
            for section in sections:
                    client.evaluate("document.documentElement.style.scrollBehavior='auto';document.getElementById('"+section+"').scrollIntoView({behavior:'instant',block:'start'})")
                    time.sleep(.15)
                    assert not client.evaluate('document.documentElement.scrollWidth>innerWidth+1'),section
                    (qa/(label+'-'+section+'.png')).write_bytes(base64.b64decode(client.call('Page.captureScreenshot',format='png')['data']))
            if label=='laptop-light':
                for tab in ['bayes','tradeoff','search']:
                    client.evaluate("document.querySelector('[data-lab=\""+tab+"\"]').click();document.getElementById('aprender').scrollIntoView({behavior:'instant'})")
                    assert not client.evaluate('document.documentElement.scrollWidth>innerWidth+1'),tab
                    (qa/('learning-'+tab+'.png')).write_bytes(base64.b64decode(client.call('Page.captureScreenshot',format='png')['data']))
                client.evaluate("openDocument('manuscript')")
                assert client.evaluate("document.querySelectorAll('#document-body table').length>0"),'Actual manuscript tables'
                (qa/'document-reader.png').write_bytes(base64.b64decode(client.call('Page.captureScreenshot',format='png')['data']))
                client.evaluate("document.querySelector('#document-body table').scrollIntoView({behavior:'instant',block:'center'})")
                (qa/'document-table.png').write_bytes(base64.b64decode(client.call('Page.captureScreenshot',format='png')['data']))
                client.evaluate("document.getElementById('document-dialog').close()")
    finally:
        if client:
            try:client.call('Browser.close')
            except (OSError,ConnectionError):pass
            client.close()
        try:process.wait(timeout=5)
        except subprocess.TimeoutExpired:process.terminate()
    (qa/'VALIDATION.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    print(json.dumps(results,indent=2))
if __name__=='__main__':main()
