"""Convert the simple existing canvas SVG primitives to vector PDF using the installed PDF runtime."""
from pathlib import Path
import xml.etree.ElementTree as ET
import fitz,os
ROOT=Path(__file__).resolve().parents[1];SOURCE=Path(os.environ.get('PUBLICATION_FIGURE_OUT',str(ROOT/'docs/editorial-review-20261208')))/'figures'
def colour(s):
 s=s.lstrip('#');return tuple(int(s[i:i+2],16)/255 for i in [0,2,4])
def main():
 for name in ['methodology-overview','planning-ABC','search-exact','budget-sensitivity']:
  root=ET.fromstring((SOURCE/(name+'.svg')).read_text(encoding='utf-8'));_,_,w,h=map(float,root.attrib['viewBox'].split());doc=fitz.open();p=doc.new_page(width=w,height=h);fontfile='C:/Windows/Fonts/arial.ttf';font=fitz.Font(fontfile=fontfile);p.insert_font(fontname='figurefont',fontfile=fontfile)
  for item in root:
   a=item.attrib;tag=item.tag.split('}')[-1]
   if tag=='line':p.draw_line((float(a['x1']),float(a['y1'])),(float(a['x2']),float(a['y2'])),color=colour(a['stroke']),width=float(a.get('stroke-width',1)))
   elif tag=='rect' and a.get('width')!='100%':
    x,y,ww,hh=[float(a[k]) for k in ['x','y','width','height']];p.draw_rect(fitz.Rect(x,y,x+ww,y+hh),color=None,fill=colour(a['fill']))
   elif tag=='circle':p.draw_circle((float(a['cx']),float(a['cy'])),float(a['r']),color=None,fill=colour(a['fill']))
   elif tag=='polygon':
    pts=[tuple(map(float,s.split(','))) for s in a['points'].split()];p.draw_polyline(pts,closePath=True,color=None,fill=colour(a['fill']))
   elif tag=='text':
    text=''.join(item.itertext());size=float(a['font-size']);x,y=float(a['x']),float(a['y']);length=font.text_length(text,fontsize=size);anchor=a.get('text-anchor','start');offset=length/2 if anchor=='middle' else length if anchor=='end' else 0
    if 'transform' in a:p.insert_text((x,y+offset),text,fontname='figurefont',fontsize=size,color=colour(a['fill']),rotate=90)
    else:p.insert_text((x-offset,y),text,fontname='figurefont',fontsize=size,color=colour(a['fill']))
  doc.subset_fonts();doc.save(SOURCE/(name+'.pdf'),garbage=4,deflate=True);doc.close()
 print('Four vector PDFs generated from source SVG primitives.')
if __name__=='__main__':main()
