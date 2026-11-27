"""Dependency-light scientific SVG + PNG plots, using existing Pillow; no map downloads."""
import html
import importlib.util
import json
import math
from pathlib import Path

from PIL import Image,ImageDraw,ImageFont
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform


class Figure:
    def __init__(self,width,height,title):
        self.width,self.height=width,height
        self.image=Image.new('RGB',(width,height),'white');self.draw=ImageDraw.Draw(self.image)
        self.svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}"><rect width="100%" height="100%" fill="white"/>']
        spec=importlib.util.find_spec('matplotlib')  # font asset only; never imports broken DLL
        self.font=Path(spec.origin).parent/'mpl-data/fonts/ttf/DejaVuSans.ttf' if spec else None
        self.text(35,40,title,27)

    def line(self,points,color='#222222',width=2):
        if len(points)<2:return
        self.draw.line(points,fill=color,width=max(1,int(width)))
        self.svg.append('<polyline points="'+' '.join(f'{x:.3f},{y:.3f}' for x,y in points)+f'" fill="none" stroke="{color}" stroke-width="{width}"/>')

    def polygon(self,points,fill,outline=None):
        if len(points)<3:return
        self.draw.polygon(points,fill=fill,outline=outline)
        self.svg.append('<polygon points="'+' '.join(f'{x:.3f},{y:.3f}' for x,y in points)+f'" fill="{fill}" stroke="{outline or fill}"/>')

    def rect(self,x,y,w,h,fill):self.polygon([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],fill)

    def circle(self,x,y,r,color):
        self.draw.ellipse((x-r,y-r,x+r,y+r),fill=color)
        self.svg.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r}" fill="{color}"/>')

    def text(self,x,y,text,size=18,color='#202b33'):
        font=ImageFont.truetype(str(self.font),size) if self.font and self.font.exists() else ImageFont.load_default()
        self.draw.text((x,y-size),str(text),font=font,fill=color)
        self.svg.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans,Arial,sans-serif" font-size="{size}" fill="{color}">{html.escape(str(text))}</text>')

    def save(self,root,name):
        self.image.save(root/(name+'.png'),dpi=(170,170))
        (root/(name+'.svg')).write_text('\n'.join([*self.svg,'</svg>']),encoding='utf-8')

