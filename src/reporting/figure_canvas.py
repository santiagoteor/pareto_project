import os,html,json
from pathlib import Path
RASTER_DPI=400
ROOT=Path.cwd()/"outputs"
def write(path,text):
 p=ROOT/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding="utf-8")
class Canvas:
    """The same drawing commands emit vector SVG and high-resolution PNG."""

    def __init__(self, width, height):
        from PIL import Image, ImageDraw, ImageFont
        self.ImageFont = ImageFont
        self.w, self.h = (width, height)
        self.scale = RASTER_DPI / 25.4 * 180 / width
        self.image = Image.new('RGB', (round(width * self.scale), round(height * self.scale)), 'white')
        self.draw = ImageDraw.Draw(self.image)
        roots = [Path(os.getenv('EDITORIAL_FONT_DIR', 'fonts')), Path(os.getenv('WINDIR', 'C:/Windows')) / 'Fonts', Path('/usr/share/fonts/truetype/dejavu'), Path('/usr/share/fonts/truetype/liberation2')]
        self.font_path = next((q for r in roots for q in (r / 'arial.ttf', r / 'DejaVuSans.ttf', r / 'LiberationSans-Regular.ttf') if q.exists()), None)
        if self.font_path is None:
            raise RuntimeError('A scalable publication font is required; set EDITORIAL_FONT_DIR.')
        self.svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="180mm" height="{180 * height / width:.4f}mm" viewBox="0 0 {width} {height}">', '<rect width="100%" height="100%" fill="white"/>']

    def line(self, x1, y1, x2, y2, color='#dce1e5', width=1):
        self.svg.append(f'<line x1="{x1:.5f}" y1="{y1:.5f}" x2="{x2:.5f}" y2="{y2:.5f}" stroke="{color}" stroke-width="{width}"/>')
        self.draw.line(tuple((round(v * self.scale) for v in (x1, y1, x2, y2))), fill=color, width=max(1, round(width * self.scale)))

    def rect(self, x, y, w, h, color):
        self.svg.append(f'<rect x="{x:.5f}" y="{y:.5f}" width="{w:.5f}" height="{h:.5f}" fill="{color}"/>')
        self.draw.rectangle(tuple((round(v * self.scale) for v in (x, y, x + w, y + h))), fill=color)

    def point(self, x, y, color, radius=6, diamond=False):
        if diamond:
            pts = [(x, y - radius), (x + radius, y), (x, y + radius), (x - radius, y)]
            self.svg.append('<polygon points="' + ' '.join((f'{a:.5f},{b:.5f}' for a, b in pts)) + f'" fill="{color}"/>')
            self.draw.polygon([(round(a * self.scale), round(b * self.scale)) for a, b in pts], fill=color)
        else:
            self.svg.append(f'<circle cx="{x:.5f}" cy="{y:.5f}" r="{radius}" fill="{color}"/>')
            self.draw.ellipse(tuple((round(v * self.scale) for v in (x - radius, y - radius, x + radius, y + radius))), fill=color)

    def text(self, x, y, content, size=28, anchor='start', color='#25313b', rotate=False):
        content = str(content)
        attr = f' transform="rotate(-90 {x} {y})"' if rotate else ''
        self.svg.append(f'<text x="{x:.5f}" y="{y:.5f}" text-anchor="{anchor}" font-family="Arial, Liberation Sans, DejaVu Sans, sans-serif" font-size="{size}" fill="{color}"{attr}>{html.escape(content)}</text>')
        font = self.ImageFont.truetype(str(self.font_path), max(1, round(size * self.scale)))
        if rotate:
            from PIL import Image, ImageDraw
            box = self.draw.textbbox((0, 0), content, font=font)
            layer = Image.new('RGBA', (box[2] + 12, box[3] - box[1] + 12))
            ImageDraw.Draw(layer).text((6, 6 - box[1]), content, fill=color, font=font)
            layer = layer.rotate(90, expand=True)
            self.image.paste(layer, (round(x * self.scale - layer.width / 2), round(y * self.scale - layer.height / 2)), layer)
        else:
            a = {'start': 'ls', 'middle': 'ms', 'end': 'rs'}[anchor]
            self.draw.text((round(x * self.scale), round(y * self.scale)), content, font=font, fill=color, anchor=a)

    def save(self, stem, metadata):
        self.svg.insert(1, '<metadata>' + html.escape(json.dumps(metadata, ensure_ascii=False)) + '</metadata>')
        write('figures/' + stem + '.svg', '\n'.join(self.svg) + '\n</svg>\n')
        self.image.save(ROOT / 'figures' / (stem + '.png'), dpi=(RASTER_DPI, RASTER_DPI))
