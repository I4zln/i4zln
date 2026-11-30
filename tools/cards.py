"""Generate the profile's role/education cards (dark, light and auto) in the same style as the other assets.

Text is converted to outlines so the cards look the same everywhere.
Fonts: EB Garamond 700 (titles) and JetBrains Mono 400 (details), from @fontsource.
Run: python tools/cards.py  (expects the fonts in ./node_modules/@fontsource)
"""
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FS = ROOT / 'node_modules' / '@fontsource'
FONTS = {
    'serif': FS / 'eb-garamond/files/eb-garamond-latin-700-normal.woff',
    'mono': FS / 'jetbrains-mono/files/jetbrains-mono-latin-400-normal.woff',
}

CARDS = [
    ('role-pm-tuwaiq', 'Project Manager', 'Tuwaiq Club, Umm Al-Qura University',
     'Quality of Life Committee', 'Nov 2026 – Present'),
    ('role-pm-cc', 'Associate Project Manager', 'Computer Club (CC), Umm Al-Qura University',
     'TPPM Department', 'Nov 2026 – Present'),
    ('edu-bsc', 'B.Sc. in Software Engineering', 'Umm Al-Qura University',
     'Member of Tuwaiq Club and the Computer Club', '2025 – 2029'),
    ('edu-diploma', 'Programming & Computer Science', 'Diploma, Umm Al-Qura University',
     'Cooperative training at Makkah Municipality', '2022 – 2025'),
]

THEMES = {
    'light': dict(g0='#f8f3ea', g1='#efe6d6', ink='#1f1b17', line='#ddd3c2', acc='#a2683a', pill='#8a5629', soft='#6c6356'),
    'dark': dict(g0='#0e0d12', g1='#17141d', ink='#ece3d0', line='#2b2733', acc='#c8945f', pill='#c8945f', soft='#a39a8a'),
}

_fonts = {}


def _font(key):
    if key not in _fonts:
        _fonts[key] = TTFont(str(FONTS[key]))
    return _fonts[key]


def text_path(s, key, size, x, y, anchor='start'):
    f = _font(key)
    glyphs, cmap, hmtx = f.getGlyphSet(), f.getBestCmap(), f['hmtx']
    scale = size / f['head'].unitsPerEm
    names = [cmap.get(ord(ch), cmap[0x20]) for ch in s]
    w = sum(hmtx[n][0] for n in names) * scale
    if anchor == 'middle':
        x -= w / 2
    pen = SVGPathPen(glyphs, ntos=lambda v: ('%.1f' % v).rstrip('0').rstrip('.'))
    for n in names:
        glyphs[n].draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        x += hmtx[n][0] * scale
    return pen.getCommands(), w


def card(title, org, sub, date, theme):
    label = escape(f'{title}, {org}. {sub}. {date}')
    title_d, _ = text_path(title, 'serif', 38, 42, 64)
    org_d, _ = text_path(org, 'mono', 21, 42, 107)
    sub_d, _ = text_path(sub, 'mono', 20, 42, 144)
    _, dw = text_path(date, 'mono', 20, 0, 0)
    pw = dw + 34
    px = 970 - pw
    date_d, _ = text_path(date, 'mono', 20, px + pw / 2, 58, anchor='middle')

    if theme == 'auto':
        L, D = THEMES['light'], THEMES['dark']
        style = ('<style>.c0{stop-color:%s}.c1{stop-color:%s}.c2{fill:%s}.c3{stroke:%s}.c4{fill:%s}.c5{stroke:%s}.c6{fill:%s}.c7{fill:%s}'
                 '@media (prefers-color-scheme:dark){.c0{stop-color:%s}.c1{stop-color:%s}.c2{fill:%s}.c3{stroke:%s}.c4{fill:%s}.c5{stroke:%s}.c6{fill:%s}.c7{fill:%s}}</style>') % (
            L['g0'], L['g1'], L['ink'], L['line'], L['acc'], L['acc'], L['pill'], L['soft'],
            D['g0'], D['g1'], D['ink'], D['line'], D['acc'], D['acc'], D['pill'], D['soft'])
        a = dict(g0='class="c0"', g1='class="c1"', ink='class="c2"', line='class="c3"', acc='class="c4"',
                 accs='class="c5"', pill='class="c6"', soft='class="c7"')
    else:
        T = THEMES[theme]
        style = ''
        a = dict(g0=f'stop-color="{T["g0"]}"', g1=f'stop-color="{T["g1"]}"', ink=f'fill="{T["ink"]}"',
                 line=f'stroke="{T["line"]}"', acc=f'fill="{T["acc"]}"', accs=f'stroke="{T["acc"]}"',
                 pill=f'fill="{T["pill"]}"', soft=f'fill="{T["soft"]}"')

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="172" viewBox="0 0 1000 172" role="img" aria-label="{label}">'
        f'{style}<title>{label}</title><defs><linearGradient id="rg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" {a["g0"]}/><stop offset="1" {a["g1"]}/></linearGradient>\n'
        f'<pattern id="rd" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" {a["ink"]} fill-opacity=".07"/></pattern></defs>\n'
        f'<rect width="1000" height="172" rx="14" fill="url(#rg)"/><rect width="1000" height="172" rx="14" fill="url(#rd)"/>'
        f'<rect x=".5" y=".5" width="999" height="171" rx="13.5" fill="none" {a["line"]}/>'
        f'<rect x="0" y="22" width="6" height="128" rx="3" {a["acc"]}/>\n'
        f'<path d="{title_d}" {a["ink"]}/>\n'
        f'<rect x="{px:.1f}" y="32" width="{pw:.1f}" height="40" rx="20" fill="none" {a["accs"]} stroke-width="1.6"/>'
        f'<path d="{date_d}" {a["pill"]}/>\n'
        f'<path d="{org_d}" {a["ink"]}/><path d="{sub_d}" {a["soft"]}/></svg>\n'
    )


if __name__ == '__main__':
    out = ROOT / 'assets'
    for name, title, org, sub, date in CARDS:
        for theme, suffix in (('dark', '-dark'), ('light', '-light'), ('auto', '')):
            (out / f'{name}{suffix}.svg').write_text(card(title, org, sub, date, theme), encoding='utf-8')
    print(f'wrote {len(CARDS) * 3} cards')
