"""Draws assets/village.svg and the project cards.

Usage: python tools/build_art.py [SCREENSHOT_DIR]
Without a screenshot folder, only the banner is redrawn.
Needs: fonttools, playwright (with Chrome) and Berlin Sans FB installed on Windows.
Text is converted to outlines, so the images need no fonts.
"""
import asyncio, base64, io, sys
from math import cos, radians
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = {"bold": "BRLNSDB.TTF", "regular": "BRLNSR.TTF"}
FONTS = {k: TTFont(Path("C:/Windows/Fonts") / v) for k, v in FONTS.items()}
CX = cos(radians(30))
GOLD, CREAM = "#f8c75c", "#fff6e0"

def text(s, x, y, size, fill, font="bold", spacing=0):
    f = FONTS[font]; gs = f.getGlyphSet(); cmap = f.getBestCmap()
    k = size / f["head"].unitsPerEm; d = ""
    for ch in s:
        g = cmap[ord(ch)]; pen = SVGPathPen(gs, lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        gs[g].draw(TransformPen(pen, (k, 0, 0, -k, x, y))); d += pen.getCommands()
        x += gs[g].width * k + spacing
    return f'<path d="{d}" fill="{fill}"/>'

def shade(c, k):
    v = [int(c[i:i+2], 16) for i in (1, 3, 5)]
    v = [round(n * k) if k <= 1 else round(n + (255 - n) * (k - 1)) for n in v]
    return "#%02x%02x%02x" % tuple(v)

class Iso:
    def __init__(self, ox, oy, s): self.o = (ox, oy, s); self.out = []
    def p(self, x, y, z):
        ox, oy, s = self.o
        return f"{ox + (x - y) * CX * s:.1f} {oy + (x + y) * .5 * s - z * s:.1f}"
    def poly(self, pts, fill, extra=""):
        self.out.append(f'<path d="M{"L".join(self.p(*q) for q in pts)}Z" fill="{fill}" {extra}/>')
    def box(self, x, y, z, w, d, h, c, top=None):
        X, Y, Z = x + w, y + d, z + h
        self.poly([(x, Y, z), (X, Y, z), (X, Y, Z), (x, Y, Z)], shade(c, .78))
        self.poly([(X, y, z), (X, Y, z), (X, Y, Z), (X, y, Z)], shade(c, .52))
        self.poly([(x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)], top or shade(c, 1.12))
    def hip(self, x, y, z, w, d, h, c):
        X, Y, a = x + w, y + d, (x + w / 2, y + d / 2, z + h)
        self.poly([(x, Y, z), (X, Y, z), a], c)
        self.poly([(X, y, z), (X, Y, z), a], shade(c, .68))
    def gable(self, x, y, z, w, d, h, c, wall):
        X, Y, m = x + w, y + d, y + d / 2
        self.poly([(x, y, z), (X, y, z), (X, m, z + h), (x, m, z + h)], shade(c, .8))
        self.poly([(x, Y, z), (X, Y, z), (X, m, z + h), (x, m, z + h)], c)
        self.poly([(X, y + .12, z), (X, Y - .12, z), (X, m, z + h - .12)], shade(wall, .52))
    def left(self, x, z, w, h, Y, fill, extra=""):   # rectangle on the left-facing wall
        self.poly([(x, Y, z), (x + w, Y, z), (x + w, Y, z + h), (x, Y, z + h)], fill, extra)
    def right(self, y, z, w, h, X, fill, extra=""):  # rectangle on the right-facing wall
        self.poly([(X, y, z), (X, y + w, z), (X, y + w, z + h), (X, y, z + h)], fill, extra)
    def flag(self, x, y, z, h, c):
        a, b = self.p(x, y, z), self.p(x, y, z + h)
        self.out.append(f'<path d="M{a}L{b}" stroke="{CREAM}" stroke-width="{self.o[2]*.07:.1f}" stroke-linecap="round"/>')
        self.poly([(x, y, z + h), (x + .75, y - .1, z + h - .28), (x, y, z + h - .55)], c)

STONE = "#8d7bb5"
def lit(i): return f'class="lit" style="animation-delay:{i*.16:.2f}s"'

def coski(g, x, y):      # playhouse: stage with a play sign
    c = "#ff7f5c"
    g.box(x, y, 0, 3, 3, .35, STONE); g.box(x+.25, y+.25, .35, 2.5, 2.5, 1.7, STONE)
    g.box(x+.05, y+.05, 2.05, 2.9, 2.9, .38, c)
    Y, X = y + 2.75, x + 2.75
    g.left(x+.65, .6, 1.7, 1.2, Y, "#2b1d4d")
    g.poly([(x+1.15, Y, .8), (x+1.15, Y, 1.6), (x+1.95, Y, 1.2)], GOLD, lit(0))
    for i in range(2): g.right(y+.6+i*1.1, .85, .6, .75, X, GOLD, lit(1+i))
    g.box(x+.9, y+.9, 2.43, 1.2, 1.2, .5, STONE, c); g.flag(x+1.5, y+1.5, 2.93, 1.5, GOLD)

def briefready(g, x, y): # scribe's house: a page on the wall
    c = "#7fb0ee"
    g.box(x, y, 0, 3, 2.7, .3, STONE); g.box(x+.25, y+.2, .3, 2.5, 2.3, 1.5, STONE)
    g.gable(x+.05, y, 1.8, 2.9, 2.7, 1.5, c, STONE)
    Y, X = y + 2.5, x + 2.75
    g.left(x+.5, .55, .95, 1.1, Y, CREAM)
    for i, w in enumerate((.65, .65, .4)): g.left(x+.65, 1.38-i*.26, w, .1, Y, "#53648f")
    g.left(x+1.85, .75, .6, .7, Y, GOLD, lit(3)); g.right(y+.95, .3, .75, 1.2, X, "#2b1d4d")
    g.right(y+1.08, 1.98, .5, .45, x+2.95, GOLD, lit(4))

def meterline(g, x, y):  # counting house: three rising bars
    c = "#c9ee7c"
    g.box(x, y, 0, 3.2, 2.2, .3, STONE)
    for i, h in enumerate((3.1, 2.2, 1.3)):
        a = x + .2 + i * .95
        g.box(a, y+.25, .3, .9, 1.7, h, STONE); g.box(a, y+.25, .3+h, .9, 1.7, .22, c)
        for k in range(int(h / .85)): g.left(a+.25, .6+k*.85, .4, .5, y+1.95, GOLD, lit(5+i+k))

def civic(g, x, y):      # town hall: columns and a signal beacon
    c = "#66d2b4"
    g.box(x, y, 0, 3.4, 3.4, .25, STONE); g.box(x+.2, y+.2, .25, 3, 3, .22, STONE)
    g.box(x+.45, y+.45, .47, 2.5, 2.5, 1.7, STONE)
    Y, X = y + 2.95, x + 2.95
    for i in range(4): g.left(x+.55+i*.63, .47, .2, 1.7, Y, "#cbbfe6")
    for i in range(3): g.left(x+.83+i*.63, .75, .27, 1.0, Y, GOLD, lit(9+i))
    for i in range(2): g.right(y+.85+i*.95, .85, .55, .85, X, GOLD, lit(12+i))
    g.box(x+.25, y+.25, 2.17, 2.9, 2.9, .25, c); g.hip(x+.45, y+.45, 2.42, 2.5, 2.5, 1.35, c)
    bx, by = g.p(x+1.7, y+1.7, 4.15).split(); s = g.o[2]
    g.out.append(f'<circle class="beacon" cx="{bx}" cy="{by}" r="{s*.62:.1f}" fill="{GOLD}" opacity=".3"/>'
                 f'<circle cx="{bx}" cy="{by}" r="{s*.24:.1f}" fill="{CREAM}"/>')

BUILD = {"coski": coski, "briefready": briefready, "meterline": meterline, "civic-signal": civic}

def tree(g, x, y, h=1.0):
    g.box(x+.2, y+.2, 0, .18, .18, .4, "#7a5a63")
    g.hip(x-.1, y-.1, .35, .78, .78, h, "#4d7f86"); g.hip(x, y, .35+h*.5, .58, .58, h*.8, "#5f979a")

def banner():
    g = Iso(924, 96, 25)
    g.box(-.4, -.4, -.9, 10.4, 10.4, .9, "#3b2f68", "#3a3a6c")
    g.poly([(4.25, -.4, 0), (5.15, -.4, 0), (5.15, 10, 0), (4.25, 10, 0)], "#5a4d84")
    g.poly([(-.4, 4.35, 0), (10, 4.35, 0), (10, 5.25, 0), (-.4, 5.25, 0)], "#5a4d84")
    civic(g, .4, .4); tree(g, 8.9, .2); meterline(g, 5.6, 1.2); tree(g, 9.1, 2.9, .8)
    tree(g, .1, 8.9); coski(g, .7, 5.8); tree(g, 3.4, 9.1, .8)
    briefready(g, 5.9, 6.0); tree(g, 9.2, 8.9)
    stars = "".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in
        [(70,44,2),(214,70,1.4),(388,38,1.8),(520,84,1.3),(612,40,2),(655,150,1.3),(1060,46,1.8),(1132,84,1.4),(1168,150,1.8),(790,58,1.3)])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 420" role="img" aria-labelledby="t d">
<title id="t">Shivam Kumar, full-stack developer</title>
<desc id="d">A night-time village with four buildings, one for each live app: COSKI, BriefReady, Meterline and Civic Signal.</desc>
<defs><linearGradient id="sky" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#0a1330"/><stop offset=".6" stop-color="#1d1a45"/><stop offset="1" stop-color="#43235a"/></linearGradient>
<radialGradient id="glow"><stop stop-color="{GOLD}" stop-opacity=".26"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>
<style>.lit{{animation:on .5s ease-out both}}.beacon{{transform-box:fill-box;transform-origin:center;animation:pulse 3.6s ease-in-out 3s infinite}}
@keyframes on{{from{{fill:#33265a}}}}@keyframes pulse{{50%{{transform:scale(1.5);opacity:.12}}}}
@media (prefers-reduced-motion:reduce){{.lit,.beacon{{animation:none}}}}</style>
<rect width="1200" height="420" rx="22" fill="url(#sky)"/><g fill="#ffe9b0" opacity=".75">{stars}</g>
<ellipse cx="924" cy="229" rx="330" ry="200" fill="url(#glow)"/>
{text("Shivam Kumar", 56, 178, 92, CREAM)}
{text("I build web apps, test them", 60, 244, 35, "#d9d3f0", "regular")}
{text("and get them live.", 60, 286, 35, "#d9d3f0", "regular")}
{text("Full-stack, applied AI, DevOps", 60, 346, 28, GOLD, "regular")}
{"".join(g.out)}</svg>'''

def card_html(name, shots):
    img = base64.b64encode((shots / f"{name}.png").read_bytes()).decode()
    g = Iso(150, 116, 38); BUILD[name](g, 0, 0)
    return f'''<style>*{{margin:0}}body{{width:1200px;height:750px;background:transparent}}
.c{{position:relative;width:1200px;height:750px;border-radius:28px;overflow:hidden;background:linear-gradient(135deg,#141a3f,#43235a)}}
.s{{position:absolute;left:44px;top:44px;width:1112px;border-radius:16px;display:block}}
.b{{position:absolute;right:14px;bottom:8px;filter:drop-shadow(0 10px 22px rgba(16,10,44,.55))}}</style>
<div class="c"><img class="s" src="data:image/png;base64,{img}"><svg class="b" width="300" height="300" viewBox="0 -60 300 300" overflow="visible">{"".join(g.out)}</svg></div>'''

async def cards(shots):
    from PIL import Image
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel="chrome")
        async def one(n):
            p = await b.new_page(viewport={"width": 1200, "height": 750})
            await p.set_content(card_html(n, shots), wait_until="load")
            png = await p.screenshot(omit_background=True)
            Image.open(io.BytesIO(png)).save(ROOT / f"assets/projects/{n}.webp", quality=88, method=6)
        await asyncio.gather(*map(one, BUILD)); await b.close()

if __name__ == "__main__":
    (ROOT / "assets/village.svg").write_text(banner(), encoding="utf-8")
    if len(sys.argv) > 1:
        asyncio.run(cards(Path(sys.argv[1])))
