# Draws the profile images from the portfolio's own artwork and typeface.
#   uv run --with 'fonttools[woff]' --with uharfbuzz tools/build.py ~/Documents/Kav/portfolio
# GitHub strips web fonts, so text is shaped with HarfBuzz and written as outlines.
import io, re, sys
from pathlib import Path
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

SITE = Path(sys.argv[1]).expanduser()
OUT = Path(__file__).parent.parent / 'assets'
WIDTH = 460  # narrow enough that a phone barely shrinks it
THEMES = {'light': dict(ink='#28231e', muted='#675d50'), 'dark': dict(ink='#f3ead9', muted='#b5aa98')}

class Face:
    def __init__(self, style, weight):
        f = TTFont(SITE / f'public/type/source-serif-4-{style}.woff2')
        f = instantiateVariableFont(f, {'wght': weight}); f.flavor = None
        b = io.BytesIO(); f.save(b)
        self.glyphs, self.names, self.upm = f.getGlyphSet(), f.getGlyphOrder(), f['head'].unitsPerEm
        self.hb = hb.Font(hb.Face(b.getvalue()))
    def text(self, s, x, y, size, fill, track=0):
        buf = hb.Buffer(); buf.add_str(s); buf.guess_segment_properties(); hb.shape(self.hb, buf)
        k = size / self.upm; pen = SVGPathPen(self.glyphs, lambda v: f'{v:.2f}'.rstrip('0').rstrip('.'))
        for i, p in zip(buf.glyph_infos, buf.glyph_positions):
            self.glyphs[self.names[i.codepoint]].draw(TransformPen(pen, (k, 0, 0, -k, x + p.x_offset * k, y - p.y_offset * k)))
            x += p.x_advance * k + track * size
        self.end = x
        assert x < WIDTH - 1, f'{s!r} runs off the image at {x:.0f}'
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'
ROMAN, MEDIUM, BOLD, ITALIC = Face('normal', 400), Face('normal', 500), Face('normal', 550), Face('italic', 400)

STICKER = '''<filter id="cut" filterUnits="userSpaceOnUse" x="0" y="0" width="460" height="176"><feMorphology in="SourceAlpha" operator="dilate" radius="2" result="fat"/><feGaussianBlur in="fat" stdDeviation=".5" result="soft"/><feComponentTransfer in="soft" result="edge"><feFuncA type="linear" slope="6" intercept="-2.4"/></feComponentTransfer><feFlood flood-color="#faf6eb"/><feComposite in2="edge" operator="in" result="paper"/><feMerge><feMergeNode in="paper"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'''

def art(path, x, y, w, h, theme):
    s = (SITE / path).read_text(); box = re.search(r'viewBox="([^"]+)"', s)[1]
    inner = s[s.index('>') + 1:s.rindex('</svg>')]
    if theme == 'dark':  # ground shadows would become part of the paper cut-out
        inner = re.sub(r'<path[^>]*opacity="\.(?:15|17|18|22)"[^>]*/>', '', inner)
        inner = inner.replace('<path class="f" d="M194 423q75-7 216 0m-338 3 84-3m213 5 33-1"/>', '')
        inner = inner.replace('M94 304q-17 41-3 53m5-50q-1 34 14 41', '')  # loose strings blur into a smudge
    cut = ' filter="url(#cut)"' if theme == 'dark' else ''
    return f'<g{cut}><svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{box}">{inner}</svg></g>'

def icon(name, x, y, size, colour):
    m = re.search(rf'<symbol id="{name}" viewBox="0 0 24 24">(.*?)</symbol>', (SITE / 'public/ink.svg').read_text(), re.S)[1]
    return f'<g transform="translate({x} {y}) scale({size/24})" fill="none" stroke="{colour}" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round">{m}</g>'

def save(name, theme, w, h, body):
    d = STICKER if theme == 'dark' and 'url(#cut)' in body else ''
    (OUT / f'{name}-{theme}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}">{d}{body}</svg>\n')

ROWS = [('huber', 'Huber', 'A team of AI agents on your Mac.', 'public/companion.svg', 'away'),
        ('tipsy-trail', 'Tipsy Trail', 'Plan a walking pub crawl anywhere in the UK.', 'tipsy-trail/map.svg', 'away'),
        ('arcadia', 'Arcadia', 'A media server I built for family film nights.', 'arcadia/television.svg', 'next')]
LINKS = [('portfolio', 'Portfolio', 'next'), ('cv', 'CV', 'paper'), ('linkedin', 'LinkedIn', 'contact'), ('email', 'Email', 'mail')]

OUT.mkdir(exist_ok=True)
for old in OUT.glob('*.svg'): old.unlink()
for theme, c in THEMES.items():
    ink, muted = c['ink'], c['muted']
    kav = (SITE / 'public/kav.svg').read_text(); kav = kav[kav.index('</style>') + 8:kav.rindex('</svg>')]
    kav = re.sub(r'<g class="p">.*?</g>', '', kav, flags=re.S)  # bristle gaps are paper-coloured; no paper here
    save('hero', theme, WIDTH, 176,
        art('public/traveller.svg', 5, 4, 166, 166, theme)
        + f'<svg x="178" y="18" width="92" height="51" viewBox="20 10 348 192" fill="{ink}">{kav}</svg>'
        + MEDIUM.text('Kavindu Walisinghe', 178, 99, 24, ink, -.02)
        + ROMAN.text('Software engineer based in the UK.', 178, 127, 17.5, ink)
        + ROMAN.text('Co-founder of Huber.', 178, 151, 17.5, ink))
    save('heading', theme, WIDTH, 40, ITALIC.text('Selected projects', 2, 27, 20, muted, -.015))
    for slug, name, line, path, arrow in ROWS:
        body = art(path, 3, 8, 66, 55, theme) + BOLD.text(name, 84, 32, 21.5, ink, -.015) + ROMAN.text(line, 84, 56, 17, muted)
        assert ROMAN.end < WIDTH - 22, (slug, ROMAN.end)
        save(slug, theme, WIDTH, 72, body + icon(arrow, WIDTH - 19, 27, 17, muted))
    for slug, name, i in LINKS:
        t = ROMAN.text(name, 22, 23, 14.8, ink); w = round(ROMAN.end)
        save(slug, theme, w + 2, 34, icon(i, 1, 9, 16, ink) + t + f'<path d="M22 28.5H{w}" stroke="#ae9d84" stroke-width="1"/>')
