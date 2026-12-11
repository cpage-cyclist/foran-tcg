"""Card factory: turns cards/data/**/<KEY>.json (+ <KEY>.png photo) into finished card images.

    python3 tools/make_cards.py              # build every card, update site/js/cards.js, contact sheet
    python3 tools/make_cards.py INF_Dom      # only cards whose key contains this text
    python3 tools/make_cards.py --check      # validate the data only, render nothing

Card types (the "type" field):
  inform   Race Winner layout, black map with red roads, red rim, stat boosts   -> INF_<Rider>
  upgrade  Race Winner layout, silver rim, mid-season stat boosts               -> UPG_<Rider>
  legend   black-and-white full art, monochrome map, white-gold rim             -> LEG_<Rider>
  shiny    base-card layout with the rider's OLD headshot and a prismatic rim -> SHN_<Rider>
  item     sponsor kit-bag card: illustration, effect, sponsor logo             -> ITM_<Name>
Base cards are designed on the Claude design canvas and exported to site/img/ by hand.

Rules checked before anything renders:
  - rider cards: sprint + one-day + climbing + GC base scores add up to 280 (legends exempt)
  - required fields are present; rider photos are transparent PNG cut-outs
Output: site/img/<KEY>.webp (760x1062), site/js/cards.js, tools/shots/cards_sheet.jpg
Needs: pip install playwright pillow numpy && playwright install chromium
"""
import argparse, asyncio, glob, json, os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.join(HERE, '..')
DATA = os.path.join(REPO, 'cards', 'data'); ASSETS = os.path.join(REPO, 'cards', 'assets')
IMG = os.path.join(REPO, 'site', 'img'); BUILD = os.path.join(REPO, 'cards', 'build')
BASE = ['Charles_Page', 'Thomas_Quaid', 'Christo_Chilton', 'Craig_Macauley', 'Danylo_Riwnyj', 'Dom_Jackson',
        'Jack_Lockwood', 'Jordan_Giles', 'Liam_Crowley', 'Nathan_Levitt', 'Nick_Tyrie', 'Ollie_Hucks',
        'Ollie_Snodden', 'Tobias_Dahlhaus', 'Tom_Doig']
PREFIX = {'inform': 'INF_', 'upgrade': 'UPG_', 'legend': 'LEG_', 'shiny': 'SHN_', 'item': 'ITM_'}
SQUAD = {k: v for k, v in json.load(open(os.path.join(REPO, 'cards', 'squad.json'), encoding='utf-8')).items() if not k.startswith('_')}
BUDGET = 280
MS = 'font-family:Montserrat,sans-serif'
A = lambda f: 'file://' + os.path.join(ASSETS, f)

# ---------------------------------------------------------------- data + checks
def load(only=None):
    cards = []
    for f in sorted(glob.glob(os.path.join(DATA, '*', '*.json'))):
        key = os.path.basename(f)[:-5]
        if only and only.lower() not in key.lower(): continue
        d = json.load(open(f, encoding='utf-8'))
        base = SQUAD.get(d.get('rider'), {})
        d = {**base, **d, 'stats': {**base.get('stats', {}), **d.get('stats', {})}}   # anything not given comes from the rider's base card
        d['key'] = key; d['dir'] = os.path.dirname(f); cards.append(d)
    return cards

def check(c):
    errs, t = [], c.get('type')
    if t not in PREFIX: return [f"type must be one of {', '.join(PREFIX)}"]
    if not c['key'].startswith(PREFIX[t]): errs.append(f"file name should start with {PREFIX[t]}")
    need = {'item': ['name', 'sponsor', 'art', 'effect', 'flavour'], 'legend': ['rider', 'name', 'role', 'stats']}.get(t, ['rider', 'name', 'role', 'stats', 'bio'])
    errs += [f"missing '{k}'" for k in need if not c.get(k)]
    if t != 'item':
        s = c.get('stats', {})
        game = [s.get(k) for k in ('sprint', 'oneday', 'climbing', 'gc')]
        if None in game or s.get('threshold') is None or s.get('peak') is None: errs.append('stats need sprint, oneday, climbing, gc, threshold, peak')
        elif t != 'legend' and sum(game) != BUDGET: errs.append(f"game scores add up to {sum(game)}, not {BUDGET}")
        if t in ('inform', 'upgrade'):
            if not c.get('boosts'): errs.append("missing 'boosts'")
            if not c.get('race') or not c.get('date'): errs.append("missing 'race' or 'date'")
            if c.get('rider') not in BASE: errs.append(f"rider {c.get('rider')} has no base card")
        if t == 'shiny' and c.get('rider') not in BASE and not (c.get('name') and c.get('role')): errs.append('a former rider\'s shiny needs name, role and stats in its file')
        ph = os.path.join(c['dir'], c['key'] + '.png')
        if not os.path.exists(ph): errs.append(f"photo missing: {os.path.relpath(ph, REPO)}")
        else:
            im = Image.open(ph)
            if im.mode != 'RGBA' or im.getextrema()[3][0] == 255: errs.append('photo must be a transparent cut-out PNG')
    return errs

# ---------------------------------------------------------------- shared bits
def frame(rim, rim_sheen, inner_bg, body, panel_bg='rgba(244,236,234,.93)', panel_ink='#3b0a12'):
    return f'''<html><head><style>body{{margin:0;background:transparent}} .pn{{background:{panel_bg};color:{panel_ink}}}</style></head><body>
<div style="width:630px;height:880px;position:relative;border-radius:28px;padding:16px;box-sizing:border-box;background:{rim}">
<div style="position:absolute;inset:0;border-radius:28px;padding:16px;background:{rim_sheen};mix-blend-mode:screen;-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor"></div>
<div style="width:100%;height:100%;position:relative;overflow:hidden;border-radius:14px;font-family:Inter,sans-serif;background:{inner_bg};color:#fff">{body}</div></div></body></html>'''

def lab(t): return f'<div style="font-size:11px;letter-spacing:1.5px;font-weight:600;opacity:.8">{t}</div>'

def stat_row(label, base, boost, mx, kg, num='#f6d77f', up='#4ff08f'):
    pw = label in ('THRESHOLD', 'PEAK POWER'); v = base + (boost or 0)
    k = f'({v / kg:.1f} W/kg)' if pw and kg else ''; u = '<span style="font-size:13px">W</span>' if pw else ''
    name = label.replace(' ', '<br>') if label == 'PEAK POWER' else label
    bar = f'''<div style="flex:1;height:7px;border-radius:4px;overflow:hidden;background:rgba(255,255,255,.22);position:relative">
<div style="position:absolute;left:0;top:0;height:100%;border-radius:4px;width:{min(v / mx, 1) * 100:.0f}%;background:{up}"></div>
<div style="position:absolute;left:0;top:0;height:100%;border-radius:4px;width:{min(base / mx, 1) * 100:.0f}%;background:{num}"></div></div>'''
    plus = f'<span style="{MS};font-weight:800;font-size:12px;line-height:1;color:{up};min-width:30px">{"+" + str(boost) if boost else ""}</span>'
    return f'''<div><div style="text-align:right;{MS};font-weight:700;font-size:12px;line-height:12px;height:12px;margin-bottom:3px;opacity:.85">{k}</div>
<div style="display:flex;align-items:flex-end;justify-content:space-between;gap:6px;height:32px"><div style="{MS};font-weight:700;font-size:11px;letter-spacing:1.2px;line-height:1.1;padding-bottom:2px">{name}</div>
<span style="{MS};font-weight:900;font-size:32px;line-height:1;color:{num}">{v}{u}</span></div>
<div style="margin-top:5px;display:flex;align-items:center;gap:6px">{plus}{bar}</div></div>'''

STATS = [('SPRINT', 'sprint', 100), ('ONE-DAY', 'oneday', 100), ('CLIMBING', 'climbing', 100), ('GC', 'gc', 100), ('THRESHOLD', 'threshold', 450), ('PEAK POWER', 'peak', 2000)]

def find_head(im):
    """Best-guess head centre and width (within ~20%; check the contact sheet and set "photo": {"head": [x, y], "headWidth": w} to override) from a cut-out's transparency: follow the torso's centre line up
    to the top of the head, then measure the head's width a little below that. Raised arms are ignored."""
    import numpy as np
    al = np.asarray(im.split()[3]) > 40; ys, xs = np.nonzero(al)
    if not len(ys): return im.width / 2, im.height * 0.08, im.width * 0.2
    y0, y1 = ys.min(), ys.max(); H = y1 - y0
    mid = al[y0 + int(H * .3):y0 + int(H * .5)]
    cx = int(np.median(np.nonzero(mid)[1])) if mid.any() else im.width // 2
    band = al[:, max(0, cx - 6):cx + 7].any(1); top = int(np.argmax(band))
    row = al[min(top + int(H * .075), im.height - 1)]
    l = r = cx
    while l > 0 and row[l - 1]: l -= 1
    while r < len(row) - 1 and row[r + 1]: r += 1
    w = max(r - l, H * .04)
    return (l + r) / 2, top + w * 0.5, w

def photo_tag(c, target_head=66, at=(180, 150)):
    """Place the cut-out so the head sits where it would on a headshot."""
    ph = os.path.join(c['dir'], c['key'] + '.png'); im = Image.open(ph); p = c.get('photo', {})
    if 'head' in p: hx, hy = p['head']; hw = p.get('headWidth')
    else: hx, hy, hw = find_head(im)
    s = p.get('scale') or target_head / (hw or p.get('headWidth') or im.width * 0.2)
    return f'<img src="file://{ph}" style="position:absolute;left:{at[0] - hx * s - 16:.0f}px;top:{at[1] - hy * s - 16:.0f}px;width:{im.width * s:.0f}px;{p.get("css", "")};filter:{p.get("filter", "")} drop-shadow(0 10px 24px rgba(0,0,0,.6))">'

def rider_panel(c, left_title, left_html, facts=None):
    facts = facts or [['AGE', c.get('age')], ['HEIGHT', c.get('height')], ['WEIGHT', f"{c.get('weight')}kg" if c.get('weight') else None], ['HOMETOWN', c.get('hometown')]]
    facts = [f for f in facts if f[1]]
    fav = f'<div style="margin-top:auto;padding-top:6px">Favourite race: {c["fav"]}.</div>' if c.get('fav') else ''
    return f'''<div class="pn" style="height:290px;flex:none;box-sizing:border-box;border-radius:14px;padding:16px 18px;display:flex;flex-direction:column;gap:12px">
<div style="display:flex;align-items:flex-start;justify-content:space-between;gap:12px"><h1 style="margin:0;{MS};font-weight:900;font-size:36px;line-height:1">{c['name']}</h1><div style="{MS};font-weight:800;font-size:14px;letter-spacing:1.5px;line-height:1">{c['role']}</div></div>
<div style="display:grid;grid-template-columns:repeat({len(facts)},minmax(0,1fr));gap:8px;font-size:17px;font-weight:700">{''.join(f'<div>{lab(a)}{b}</div>' for a, b in facts)}</div>
<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;font-size:13.5px;line-height:1.38;flex:1;min-height:0">
<div><div style="{MS};font-weight:800;font-size:11px;letter-spacing:2px;margin-bottom:5px;opacity:.8">{left_title}</div>{left_html}</div>
<div style="display:flex;flex-direction:column"><div style="{MS};font-weight:800;font-size:11px;letter-spacing:2px;margin-bottom:5px;opacity:.8">BIO</div><div>{c.get('bio', '')}</div>{fav}</div></div></div>'''

def column(c, label, tag_css, stats_bg, num, up):
    kg = c.get('weight'); b = c.get('boosts', {})
    rows = ''.join(stat_row(l, c['stats'][k], b.get(k, 0), mx, kg, num, up) for l, k, mx in STATS)
    return f'''<div style="position:relative;height:100%;box-sizing:border-box;padding:24px 26px;display:flex;flex-direction:column;gap:12px">
<div style="display:flex;align-items:center;justify-content:space-between"><img src="{A('foran.webp')}" style="height:24px;filter:drop-shadow(0 2px 6px rgba(0,0,0,.35))">
<div style="{tag_css};{MS};font-weight:900;font-size:13px;letter-spacing:3px;padding:7px 12px;border-radius:6px">{label}</div></div>
<div style="flex:1;min-height:0;display:flex;justify-content:flex-end;align-items:center"><div style="width:210px;display:flex;flex-direction:column;gap:12px;background:{stats_bg};border-radius:14px;padding:14px">{rows}</div></div>'''

FOIL = '<div style="position:absolute;inset:0;mix-blend-mode:overlay;opacity:.18;background:repeating-linear-gradient(60deg,rgba(255,255,255,0) 0,rgba(255,255,255,.5) 2px,rgba(255,255,255,0) 6px)"></div>'
SHEEN = 'conic-gradient(from 30deg,rgba(255,120,200,.4),rgba(255,220,120,.35),rgba(120,255,210,.35),rgba(120,170,255,.4),rgba(255,120,200,.4))'

# ---------------------------------------------------------------- layouts
def tpl_special(c):
    up = c['type'] == 'upgrade'
    rim = 'linear-gradient(150deg,#ffffff,#9aa3ad 28%,#eef2f6 52%,#7d8792 78%,#f4f6f8)' if up else 'linear-gradient(150deg,#ff5a6e,#b3122c 30%,#e8344e 55%,#7d0f22 80%,#ff4d63)'
    bg_map = 'map_red.jpg' if up else 'map_black.jpg'; inner = '#8c1a2b' if up else '#0b0809'
    tag = 'background:linear-gradient(135deg,#ffffff,#b8c1cc);color:#1f2a36' if up else 'background:#d4a84b;color:#3b0a12'
    left = f'<div style="font-weight:700">{c["race"]}</div><div>{c["date"]}</div>'
    body = (f'<img src="{A(bg_map)}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">' + photo_tag(c) +
            '<div style="position:absolute;inset:0;mix-blend-mode:screen;opacity:.1;background:linear-gradient(115deg,#ff5f6d,#ffc371 16%,#f9f871 30%,#67f5c8 46%,#5ab2ff 62%,#b88bff 78%,#ff7ad9)"></div>' + FOIL +
            column(c, '<span style="display:inline-block;border:6px solid transparent;border-bottom:9px solid currentColor;border-top:0;margin-right:7px;vertical-align:1px"></span>UPGRADE' if up else 'INFORM', tag, 'rgba(20,6,10,.62)', '#ffffff' if up else '#f6d77f', '#4ff08f') +
            rider_panel(c, 'UPGRADED AT' if up else 'THE WIN', left) + '</div>')
    return frame(rim, SHEEN, inner, body)

def tpl_legend(c):
    left = f'<div style="font-weight:700">{c.get("headline", "")}</div><div>{c.get("subline", "")}</div>'
    c = dict(c); c['photo'] = dict(c.get('photo', {}), filter='grayscale(1) contrast(1.08)')
    body = (f'<img src="{A("map_mono.jpg")}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">'
            '<div style="position:absolute;left:-80px;top:40px;width:600px;height:600px;background:radial-gradient(circle,rgba(255,240,200,.28),rgba(255,240,200,0) 65%)"></div>' +
            photo_tag(c, at=(190, 150)) + FOIL +
            column(c, 'LEGEND', 'background:linear-gradient(135deg,#fff3cf,#c9a24a);color:#1b1408', 'rgba(10,10,12,.62)', '#f3dc9a', '#f3dc9a') +
            rider_panel(c, 'THE LEGEND', left, c.get('facts')) + '</div>')
    return frame('linear-gradient(150deg,#fff8e4,#c9a24a 28%,#fff3cf 50%,#a9822f 75%,#f7e6b5)',
                 'conic-gradient(from 30deg,rgba(255,255,255,.5),rgba(255,230,170,.2),rgba(255,255,255,.55),rgba(200,170,110,.2),rgba(255,255,255,.5))',
                 '#0d0d0e', body, 'rgba(246,241,230,.94)', '#1b1408')

SPONSOR = {  # band colour, logo, name shown
    'precision': ('#e5512b', 'logo_precision.png', 'Precision Fuel & Hydration'),
    'sigma': ('#1d2a44', 'logo_sigma.png', 'Sigma Sports'),
    'spatz': ('#111111', 'logo_spatz.png', 'Spatzwear'),
    'mph': ('#f2b705', 'logo_mph.png', 'MPH Hire & Sales'),
    'foran': ('#8c1a2b', 'foran.webp', 'Foran Cycling Team')}

ART = {  # flat illustrations, 560x300 viewBox, cream/burgundy palette + sponsor colour C
 'camp': '''<rect width="560" height="300" fill="#ffd9a8"/><circle cx="420" cy="90" r="46" fill="#fff3c4"/>
<path d="M0 230 L120 110 L200 190 L300 70 L420 210 L480 160 L560 220 V300 H0Z" fill="#8c1a2b"/><path d="M300 70 L330 105 L310 100 L290 115 L270 95Z" fill="#fff"/>
<path d="M0 260 Q180 230 280 255 T560 240 V300 H0Z" fill="#5e0f1c"/><path d="M90 300 Q200 255 300 262 T520 300" stroke="#f4ecea" stroke-width="10" fill="none" stroke-dasharray="24 18"/>''',
 'chew': '''<rect width="560" height="300" fill="#fbe3d9"/><rect x="170" y="40" width="220" height="230" rx="18" fill="C"/><rect x="170" y="40" width="220" height="40" rx="18" fill="#fff" opacity=".25"/>
<text x="280" y="160" font-family="Montserrat" font-weight="900" font-size="44" fill="#fff" text-anchor="middle">CHEW</text>
<g fill="#fff3ea" stroke="C" stroke-width="4"><rect x="80" y="200" width="60" height="60" rx="10"/><rect x="410" y="190" width="60" height="60" rx="10" transform="rotate(14 440 220)"/><rect x="430" y="110" width="46" height="46" rx="8" transform="rotate(-10 453 133)"/></g>''',
 'gel': '''<rect width="560" height="300" fill="#fbe3d9"/><path d="M200 30 H360 V60 L345 70 L360 80 V270 H200 V80 L215 70 L200 60Z" fill="C"/>
<rect x="200" y="30" width="160" height="22" fill="#fff" opacity=".35"/><text x="280" y="175" font-family="Montserrat" font-weight="900" font-size="48" fill="#fff" text-anchor="middle">GEL</text>
<path d="M120 120 l30 -10 M110 160 h34 M120 200 l30 10 M440 120 l-30 -10 M450 160 h-34 M440 200 l-30 10" stroke="C" stroke-width="8" stroke-linecap="round"/>''',
 'gloves': '''<rect width="560" height="300" fill="#e9e6e3"/>
<g fill="C"><path d="M150 270 V150 l-30 -40 q-8 -14 6 -20 l34 36 V50 q0 -14 14 -14 t14 14 V120 V40 q0 -14 14 -14 t14 14 V120 V48 q0 -14 14 -14 t14 14 V124 V70 q0 -14 14 -14 t14 14 V270Z"/>
<path d="M410 270 V150 l30 -40 q8 -14 -6 -20 l-34 36 V50 q0 -14 -14 -14 t-14 14 V120 V40 q0 -14 -14 -14 t-14 14 V120 V48 q0 -14 -14 -14 t-14 14 V124 V70 q0 -14 -14 -14 t-14 14 V270Z"/></g>
<rect x="146" y="232" width="102" height="18" fill="#8c1a2b"/><rect x="312" y="232" width="102" height="18" fill="#8c1a2b"/>''',
 'overshoes': '''<rect width="560" height="300" fill="#d8e3ea"/><path d="M60 250 Q60 150 140 120 L200 60 H270 L300 150 Q420 160 480 210 Q500 250 470 260 H70Z" fill="C"/>
<path d="M70 262 H470" stroke="#8c1a2b" stroke-width="14" stroke-linecap="round"/><path d="M215 80 L250 230" stroke="#fff" stroke-width="5" stroke-dasharray="10 9"/>
<g stroke="#7aa6c2" stroke-width="5" stroke-linecap="round"><path d="M380 40 l-14 28 M430 30 l-14 28 M480 50 l-14 28 M330 60 l-14 28"/></g>''',
 'store': '''<rect width="560" height="300" fill="#dfe6f2"/><rect x="70" y="60" width="420" height="230" fill="#f4ecea"/><rect x="60" y="40" width="440" height="50" fill="C"/>
<text x="280" y="74" font-family="Montserrat" font-weight="900" font-size="24" fill="#fff" text-anchor="middle" letter-spacing="3">HAMPTON WICK</text>
<path d="M70 90 h420 v28 q-26 18 -52 0 q-26 18 -52 0 q-26 18 -52 0 q-26 18 -52 0 q-26 18 -52 0 q-26 18 -52 0 q-26 18 -52 0 q-26 18 -56 0Z" fill="#8c1a2b"/>
<rect x="100" y="150" width="200" height="120" fill="#9fb7d6"/><rect x="340" y="150" width="110" height="140" fill="#5e6b80"/>
<g stroke="C" stroke-width="7" fill="none"><circle cx="160" cy="240" r="26"/><circle cx="240" cy="240" r="26"/><path d="M160 240 L190 205 H225 L240 240 M190 205 L200 240 H160"/></g>''',
 'helmet': '''<rect width="560" height="300" fill="#efe9e6"/><path d="M130 200 Q130 70 290 60 Q440 64 460 190 Q462 210 440 212 H150 Q130 212 130 200Z" fill="#8c1a2b"/>
<g fill="#efe9e6"><path d="M200 110 q20 -24 50 -30 l6 40 q-30 4 -46 20Z"/><path d="M280 76 q30 -2 54 8 l-12 40 q-20 -8 -40 -8Z"/><path d="M360 96 q32 16 46 46 l-36 14 q-12 -22 -30 -32Z"/></g>
<rect x="150" y="196" width="292" height="14" fill="#5e0f1c"/><path d="M190 238 H390 Q400 238 398 250 L392 270 Q388 280 376 280 H320 Q300 262 280 280 H214 Q202 280 198 270 L182 250 Q180 238 190 238Z" fill="#2a2a2a"/>
<path d="M200 246 H300 L294 262 H206Z" fill="#7fd3ff" opacity=".7"/><path d="M310 246 H384 L378 262 H316Z" fill="#ff8fb3" opacity=".7"/>''',
 'van': '''<rect width="560" height="300" fill="#e6eef5"/><path d="M40 230 V110 Q40 90 60 90 H360 L440 150 H500 Q520 150 520 170 V230Z" fill="#ffffff" stroke="#2a2a2a" stroke-width="5"/>
<path d="M362 100 L430 150 H362Z" fill="#9fb7d6"/><rect x="40" y="170" width="480" height="26" fill="C"/>
<text x="200" y="152" font-family="Montserrat" font-weight="900" font-size="34" fill="#8c1a2b" text-anchor="middle">FORAN</text>
<g fill="#2a2a2a"><circle cx="130" cy="238" r="32"/><circle cx="420" cy="238" r="32"/></g><g fill="#bbb"><circle cx="130" cy="238" r="12"/><circle cx="420" cy="238" r="12"/></g>
<path d="M0 274 H560" stroke="#9aa" stroke-width="6"/>''',
 'office': '''<rect width="560" height="300" fill="#dfe8f0"/><rect x="140" y="60" width="280" height="240" fill="#f4ecea" stroke="#8c1a2b" stroke-width="6"/>
<path d="M120 66 L280 10 L440 66Z" fill="#8c1a2b"/><g fill="#9fb7d6">''' + ''.join(f'<rect x="{x}" y="{y}" width="50" height="40"/>' for y in (90, 150) for x in (170, 255, 340)) + '''</g>
<rect x="250" y="220" width="60" height="80" fill="#8c1a2b"/><circle cx="298" cy="262" r="4" fill="#f6d77f"/>
<rect x="160" y="208" width="240" height="0" fill="none"/><text x="280" y="50" font-family="Montserrat" font-weight="900" font-size="18" fill="#fff" text-anchor="middle" letter-spacing="3">TEDDINGTON</text>
<path d="M40 300 V250 q30 -40 60 0 V300Z M470 300 V240 q35 -46 70 0 V300Z" fill="#5c8a4a"/>'''}

def tpl_item(c):
    col, logo, sname = SPONSOR[c['sponsor']]
    art = ART[c['art']].replace('"C"', f'"{col}"')
    return frame('linear-gradient(150deg,#f4ecea,#d9cbc7 40%,#ffffff 60%,#cdbdb9)',
                 SHEEN.replace('.4', '.25').replace('.35', '.2'), '#f4ecea', f'''
<div style="position:absolute;inset:0;background:linear-gradient(180deg,#f8f3f2,#efe5e3)"></div>
<div style="position:relative;height:100%;box-sizing:border-box;padding:22px 24px;display:flex;flex-direction:column;gap:14px;color:#3b0a12">
 <div style="display:flex;align-items:center;justify-content:space-between">
  <div style="{MS};font-weight:800;font-size:13px;letter-spacing:4px;opacity:.75">KIT BAG · ITEM</div>
  <div style="background:#8c1a2b;color:#fff;{MS};font-weight:900;font-size:12px;letter-spacing:3px;padding:6px 10px;border-radius:6px">FORAN 2027</div></div>
 <div style="height:360px;flex:none;border-radius:14px;overflow:hidden;border:4px solid {col};box-shadow:0 10px 24px rgba(60,10,20,.18)">
  <svg viewBox="0 0 560 300" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">{art}</svg></div>
 <h1 style="margin:0;{MS};font-weight:900;font-size:{40 if len(c['name']) < 18 else 31}px;line-height:1.05">{c['name']}</h1>
 <div style="border-radius:14px;background:#fff;border:3px solid {col};padding:18px 18px 16px">
  <div style="{MS};font-weight:800;font-size:11px;letter-spacing:3px;opacity:.6;margin-bottom:6px">EFFECT</div>
  <div style="{MS};font-weight:900;font-size:34px;line-height:1.1;color:#8c1a2b">{c['effect']}</div></div>
 <div style="font-size:19px;line-height:1.45;font-style:italic;opacity:.85">{c['flavour']}</div>
 <div style="margin-top:auto;height:86px;border-radius:12px;background:{col};display:flex;align-items:center;justify-content:space-between;padding:0 20px">
  <img src="{A(logo)}" style="max-height:58px;max-width:300px">
  <div style="color:#fff;{MS};font-weight:700;font-size:11px;letter-spacing:2px;text-align:right;opacity:.9">SUPPORTED BY<br>{sname.upper()}</div></div>
</div>''')

def tpl_shiny(c):
    kg = c.get('weight')
    rows = ''
    for l, k, mx in STATS:
        v = c['stats'][k]; pw = k in ('threshold', 'peak')
        kk = f'({v / kg:.1f} W/kg)' if pw and kg else ''
        rows += f'''<div><div style="text-align:right;{MS};font-weight:700;font-size:12px;line-height:12px;height:12px;margin-bottom:3px;opacity:.85">{kk}</div>
<div style="display:flex;align-items:flex-end;justify-content:space-between;gap:8px;height:34px"><div style="{MS};font-weight:700;font-size:12px;letter-spacing:1.5px;line-height:1.1;padding-bottom:2px">{l.replace(' ', '<br>') if l == 'PEAK POWER' else l}</div>
<div style="{MS};font-weight:900;font-size:34px;line-height:1">{v}{'<span style="font-size:14px">W</span>' if pw else ''}</div></div>
<div style="margin-top:6px;height:7px;border-radius:4px;overflow:hidden;background:rgba(255,255,255,.22)"><div style="height:100%;border-radius:4px;width:{min(v / mx, 1) * 100:.0f}%;background:linear-gradient(90deg,#fff,#ffd9f0,#d9f6ff)"></div></div></div>'''
    ph = os.path.join(c['dir'], c['key'] + '.png')
    year = c.get('year', '')
    left = f'<div style="font-weight:700">The original</div><div>Headshot from {year}.</div>' if year else '<div style="font-weight:700">The original</div><div>An old headshot, back in the set.</div>'
    body = f'''<img src="{A('map_red.jpg')}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">
<div style="position:absolute;inset:0;mix-blend-mode:color-dodge;opacity:.35;background:linear-gradient(125deg,rgba(255,95,109,0) 10%,#ff5f6d 22%,#ffc371 30%,#f9f871 38%,#67f5c8 46%,#5ab2ff 54%,#b88bff 62%,#ff7ad9 70%,rgba(255,122,217,0) 82%)"></div>
{FOIL}
<div style="position:relative;height:100%;box-sizing:border-box;padding:24px 26px;display:flex;flex-direction:column;gap:12px">
<div style="display:flex;align-items:center;justify-content:space-between"><img src="{A('foran.webp')}" style="height:24px">
<div style="background:linear-gradient(90deg,#ff9bd2,#fff3a6,#9ff5e1,#a9c8ff);color:#3b0a12;{MS};font-weight:900;font-size:13px;letter-spacing:3px;padding:7px 12px;border-radius:6px">SHINY{' · ' + str(year) if year else ''}</div></div>
<div style="position:relative;flex:1;min-height:0;display:flex;align-items:stretch;gap:8px">
<div style="position:relative;flex:1;min-width:0"><img src="file://{ph}" style="position:absolute;left:-26px;bottom:0;width:calc(100% + 26px);height:100%;object-fit:contain;object-position:30% 100%;filter:drop-shadow(0 10px 20px rgba(0,0,0,.35))"></div>
<div style="width:210px;display:flex;flex-direction:column;justify-content:center;gap:14px">{rows}</div></div>
{rider_panel(c, 'THE ORIGINAL', left)}</div>'''
    return frame('conic-gradient(from 210deg,#ff9bd2,#fff3a6,#9ff5e1,#a9c8ff,#e6b3ff,#ff9bd2)', SHEEN, '#8c1a2b', body, '#f4ecea', '#3b0a12')

TEMPLATES = {'shiny': tpl_shiny, 'inform': tpl_special, 'upgrade': tpl_special, 'legend': tpl_legend, 'item': tpl_item}

# ---------------------------------------------------------------- outputs
def write_cards_js(cards_all):
    by = lambda t: [c for c in cards_all if c['type'] == t]
    pair = lambda t: ',\n'.join(f"    {c['rider']}: '{c['key']}'" for c in by(t))
    items = ',\n'.join(f"    '{c['key']}'" for c in by('item'))
    base = ',\n'.join("    " + ", ".join(f"'{n}'" for n in BASE[i:i + 5]) for i in range(0, len(BASE), 5))
    js = f"""// GENERATED by tools/make_cards.py from cards/data/. Edit the card data there, not this file.
const CARDS = {{
  base: [
{base}
  ],
  informs: {{                  // rider -> inform card
{pair('inform')}
  }},
  upgrades: {{                 // rider -> mid-season upgrade card
{pair('upgrade')}
  }},
  legends: {{                  // former riders -> legend card (own slot in the collection)
{pair('legend')}
  }},
  shinies: {{                  // rider -> super-rare shiny (old headshot)
{pair('shiny')}
  }},
  items: [                    // sponsor kit-bag cards
{items}
  ]
}};
"""
    open(os.path.join(REPO, 'site', 'js', 'cards.js'), 'w').write(js)

async def render(cards, scale):
    from playwright.async_api import async_playwright
    os.makedirs(BUILD, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 630, 'height': 880}, device_scale_factor=scale)
        for c in cards:
            f = os.path.join(BUILD, c['key'] + '.html'); open(f, 'w', encoding='utf-8').write(TEMPLATES[c['type']](c))
            await pg.goto('file://' + f); await pg.wait_for_timeout(350)
            png = os.path.join(BUILD, c['key'] + '.png'); await pg.screenshot(path=png, omit_background=True)
            if scale == 760 / 630:
                Image.open(png).resize((760, 1062), Image.LANCZOS).save(os.path.join(IMG, c['key'] + '.webp'), quality=82, method=6)
            print('  built', c['key'])
        await b.close()

def sheet(cards):
    ims = [Image.open(os.path.join(IMG, c['key'] + '.webp')).convert('RGBA').resize((228, 318)) for c in cards]
    cols = 6; rows = -(-len(ims) // cols); W = Image.new('RGBA', (cols * 240, rows * 330), (240, 228, 232, 255))
    for i, im in enumerate(ims): W.alpha_composite(im, ((i % cols) * 240 + 6, (i // cols) * 330 + 6))
    os.makedirs(os.path.join(HERE, 'shots'), exist_ok=True); out = os.path.join(HERE, 'shots', 'cards_sheet.jpg')
    W.convert('RGB').save(out, quality=82); return out

def main():
    a = argparse.ArgumentParser(); a.add_argument('only', nargs='?'); a.add_argument('--check', action='store_true')
    a.add_argument('--print', action='store_true', help='also export 300dpi-ish PNGs to cards/build/ for the printer')
    o = a.parse_args()
    cards = load(o.only); bad = 0
    for c in cards:
        e = check(c)
        if e: bad += 1; print(f"✗ {c['key']}: " + '; '.join(e))
    if bad: sys.exit(f"\n{bad} card(s) need fixing before anything is built.")
    print(f"✓ {len(cards)} card(s) pass the checks")
    if o.check: return
    asyncio.run(render(cards, 760 / 630))
    if o.print: asyncio.run(render(cards, 4.0))
    write_cards_js(load()); print('  updated site/js/cards.js')
    print('  contact sheet:', os.path.relpath(sheet(cards), REPO))

if __name__ == '__main__': main()
