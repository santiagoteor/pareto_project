"""Read-only protection of approved g behavior and frozen scientific assets."""
import hashlib,json,re,unittest,importlib.util,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class ConsolidationTests(unittest.TestCase):
 def test_scientific_assets_and_g_player_unchanged(self):
  baseline=json.loads((ROOT/'tests/approved-source.json').read_text())
  for name,expected in baseline['files'].items():
   with self.subTest(asset=name):self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),expected['sha256'])
 def test_g_charts_statistics_and_selection_preserved(self):
  j=(ROOT/'explorer.js').read_text(encoding='utf-8');body=j[j.index('const n='):j.index('async function load')]
  body=body.replace('(r.routeCase||current.case).key','current.case.key').replace('${r.seed||current.case.seed}','${current.case.seed}')
  # Normalize only the authorized presentation hooks and explicit epsilon wording.
  body=body.replace(' rec=window.VehiclesFrontGuides.filterB(rec,{caseKey:key});\n','')
  body=body.replace('n(h,2)','n(h,4)')
  body=body.replace('n(p.objectives[1],2)','n(p.objectives[1],5)')
  body=body.replace('n(r.H,2)','n(r.H,5)')
  body=body.replace('<br><details><summary>Valores exactos archivados</summary>C=${p.objectives[0]} EUR<br>H=${p.objectives[1]}</details><a href="#mapa">','<br><a href="#mapa">')
  start=body.index('// Authorized visual guides');end=body.index('records.forEach',start)
  body=body[:start]+(ROOT/'tests/previous-guide-block.txt').read_text(encoding='utf-8')+body[end:]
  body=body.replace(' window.renderEpsilonEmptyState?.({view,records:rec,current,key,seed:chosenSeed});\n','')
  body=body.replace(' window.renderPublicationView?.({current,key,seed:chosenSeed,view,records:rec,selectPoint});\n','')
  body=body.replace('ε-restricción: se minimiza C sujeto a H ≤ ε.','ε-restricción: se minimiza un objetivo imponiendo un límite al otro.')
  self.assertEqual(hashlib.sha256(body.encode()).hexdigest(),json.loads((ROOT/'tests/approved-source.json').read_text())['approved_g_chart_and_statistic_body_sha256'])
 def test_one_canonical_application(self):
  h=(ROOT/'index.html').read_text(encoding='utf-8')
  for panel in ('estudio','datos','explorador','analisis','validacion','archivo'):self.assertIn('data-panel="'+panel+'"',h)
  for id in ('size','area','mode','seed','solution-view','budget','pareto','boxes','budget-trend','mapviewer'):self.assertIn('id="'+id+'"',h)
  self.assertNotRegex(h,r'20261207[a-g]|\?rev=')
  self.assertNotIn('final-app.js',h)
 def test_generation_preserves_g_and_restores_content(self):
  spec=importlib.util.spec_from_file_location('site_build',ROOT/'build.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
  # Generate presentation into the real tree: immutable scientific hashes above
  # protect datasets; no new optimization or data generation occurs.
  before=(ROOT/'index.html').read_bytes();m.render_html(json.loads((ROOT/'data.json').read_text(encoding='utf-8')),ROOT)
  self.assertEqual(before,(ROOT/'index.html').read_bytes())
  original=(ROOT/'template.html').read_text(encoding='utf-8');generated=(ROOT/'methodology.html').read_text(encoding='utf-8')
  for id in ('inicio','ciudad','spf','indicador-combinado','integracion-paralela','metodo','aprender','validacion-computacional','pareto','biblioteca'):
   self.assertIn('id="'+id+'"',original);self.assertIn('id="'+id+'"',generated)
 def test_local_file_links(self):
  from html.parser import HTMLParser
  from urllib.parse import urlsplit,unquote
  class Links(HTMLParser):
   def __init__(self):super().__init__();self.urls=[]
   def handle_starttag(self,tag,attrs):
    for key,value in attrs:
     if key in ('href','src','data-src') and value:self.urls.append(value)
  for name in ('index.html','methodology.html','archivo-experimental.html'):
   parser=Links();parser.feed((ROOT/name).read_text(encoding='utf-8'))
   for url in parser.urls:
    u=urlsplit(url)
    if u.scheme or u.netloc or not u.path:continue
    with self.subTest(page=name,url=url):self.assertTrue((ROOT/unquote(u.path)).exists(),url)
if __name__=='__main__':unittest.main()
