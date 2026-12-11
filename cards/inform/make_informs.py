import asyncio, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from playwright.async_api import async_playwright
from PIL import Image
R=[dict(key='INF_Danylo_Riwnyj',img='dany.png',head=(480,95,150),name='DANYLO RIWNYJ',role='PUNCHEUR',age='28',h='1.80m',w='72kg',town='London',kg=72,
  win='Tour of the Reservoir · 7 June 2026',bio='A bit of an all-rounder, but loves to attack as the terrain rises. Espresso lover.',fav='Favourite race: Paris-Roubaix.',
  st=[('SPRINT',55,2),('ONE-DAY',80,6),('CLIMBING',70,5),('GC',75,2),('THRESHOLD',385,10),('PEAK POWER',1430,40)]),
 dict(key='INF_Dom_Jackson',img='dom.png',head=(340,160,112),name='DOM JACKSON',role='ALL-ROUNDER',age='29',h='1.86m',w='73kg',town='London',kg=73,
  win='Hillingdon · 19 August 2025',bio='Just a chill guy who likes cycling. Enjoys eating PF&amp;H products, wearing Spatz kit and shopping at Sigma Sports.',fav='Favourite race: Rás Tailteann.',
  st=[('SPRINT',25,5),('ONE-DAY',67,6),('CLIMBING',91,1),('GC',97,1),('THRESHOLD',380,8),('PEAK POWER',1327,60)]),
 dict(key='INF_Ollie_Hucks',img='hucks.png',head=(215,48,78),name='OLLIE HUCKS',role='PUNCHEUR',age='28',h='1.75m',w='64kg',town='Macclesfield',kg=64,
  win='Ronde van Wymeswold · 20–21 June 2026',bio='Often seen out the saddle in the drops on anything over 8%. Would happily put you in a hedge if I see you litter. Long live the rim brake.',fav='Favourite race: Rás Mumhan.',
  st=[('SPRINT',58,2),('ONE-DAY',77,3),('CLIMBING',83,4),('GC',62,6),('THRESHOLD',330,10),('PEAK POWER',1150,30)])]
MS='font-family:Montserrat,sans-serif'
def stat(l,base,b,kg):
  pw=l in('THRESHOLD','PEAK POWER'); mx=450 if l=='THRESHOLD' else 2000 if pw else 100; v=base+b
  k=f'({v/kg:.1f} W/kg)' if pw else ''; u='<span style="font-size:13px">W</span>' if pw else ''
  return f'''<div><div style="text-align:right;{MS};font-weight:700;font-size:12px;line-height:12px;height:12px;margin-bottom:3px;opacity:.85">{k}</div>
<div style="display:flex;align-items:flex-end;justify-content:space-between;gap:6px;height:32px"><div style="{MS};font-weight:700;font-size:11px;letter-spacing:1.2px;line-height:1.1;padding-bottom:2px">{l.replace(' ','<br>') if l=='PEAK POWER' else l}</div>
<span style="{MS};font-weight:900;font-size:32px;line-height:1;color:#f6d77f">{v}{u}</span></div>
<div style="margin-top:5px;display:flex;align-items:center;gap:6px"><span style="{MS};font-weight:800;font-size:12px;line-height:1;color:#4ff08f;min-width:30px">+{b}</span>
<div style="flex:1;height:7px;border-radius:4px;overflow:hidden;background:rgba(255,255,255,.22);position:relative"><div style="position:absolute;left:0;top:0;height:100%;border-radius:4px;width:{v/mx*100:.0f}%;background:#4ff08f"></div><div style="position:absolute;left:0;top:0;height:100%;border-radius:4px;width:{base/mx*100:.0f}%;background:#f6d77f"></div></div></div></div>'''
def card(r):
  hx,hy,hw=r['head']; s=66/hw; left=180-hx*s; top=150-hy*s
  lab=lambda t:f'<div style="font-size:11px;letter-spacing:1.5px;font-weight:600;opacity:.8">{t}</div>'
  return f'''<html><head><style>body{{margin:0;background:transparent}}</style></head><body>
<div style="width:630px;height:880px;position:relative;border-radius:28px;padding:16px;box-sizing:border-box;background:linear-gradient(150deg,#ff5a6e,#b3122c 30%,#e8344e 55%,#7d0f22 80%,#ff4d63)">
<div style="position:absolute;inset:0;border-radius:28px;padding:16px;background:conic-gradient(from 30deg,rgba(255,120,200,.4),rgba(255,220,120,.35),rgba(120,255,210,.35),rgba(120,170,255,.4),rgba(255,120,200,.4));mix-blend-mode:screen;-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor"></div>
<div style="width:100%;height:100%;position:relative;overflow:hidden;border-radius:14px;font-family:Inter,sans-serif;background:#0b0809;color:#fff">
<img src="map_black.jpg" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">
<img src="{r['img']}" style="position:absolute;left:{left-16:.0f}px;top:{top-16:.0f}px;width:{Image.open(r['img']).width*s:.0f}px;filter:drop-shadow(0 10px 24px rgba(0,0,0,.6))">
<div style="position:absolute;inset:0;mix-blend-mode:screen;opacity:.1;background:linear-gradient(115deg,#ff5f6d 0%,#ffc371 16%,#f9f871 30%,#67f5c8 46%,#5ab2ff 62%,#b88bff 78%,#ff7ad9 100%);background-size:300% 300%;background-position:50% 50%"></div>
<div style="position:absolute;inset:0;mix-blend-mode:overlay;opacity:.18;background:repeating-linear-gradient(60deg,rgba(255,255,255,0) 0,rgba(255,255,255,.5) 2px,rgba(255,255,255,0) 6px)"></div>
<div style="position:relative;height:100%;box-sizing:border-box;padding:24px 26px;display:flex;flex-direction:column;gap:12px">
<div style="display:flex;align-items:center;justify-content:space-between"><img src="foran.webp" style="height:24px;filter:drop-shadow(0 2px 6px rgba(0,0,0,.35))">
<div style="background:#d4a84b;color:#3b0a12;{MS};font-weight:900;font-size:13px;letter-spacing:3px;padding:7px 12px;border-radius:6px">INFORM</div></div>
<div style="flex:1;min-height:0;display:flex;justify-content:flex-end;align-items:center"><div style="width:210px;display:flex;flex-direction:column;gap:12px;background:rgba(20,6,10,.62);border-radius:14px;padding:14px">
{''.join(stat(l,b,x,r['kg']) for l,b,x in r['st'])}</div></div>
<div style="height:290px;flex:none;box-sizing:border-box;border-radius:14px;padding:16px 18px;display:flex;flex-direction:column;gap:12px;background:rgba(244,236,234,.93);color:#3b0a12">
<div style="display:flex;align-items:flex-start;justify-content:space-between;gap:12px"><h1 style="margin:0;{MS};font-weight:900;font-size:36px;line-height:1">{r['name']}</h1><div style="{MS};font-weight:800;font-size:14px;letter-spacing:1.5px;line-height:1">{r['role']}</div></div>
<div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;font-size:17px;font-weight:700"><div>{lab('AGE')}{r['age']}</div><div>{lab('HEIGHT')}{r['h']}</div><div>{lab('WEIGHT')}{r['w']}</div><div>{lab('HOMETOWN')}{r['town']}</div></div>
<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;font-size:13.5px;line-height:1.38;flex:1;min-height:0">
<div><div style="{MS};font-weight:800;font-size:11px;letter-spacing:2px;margin-bottom:5px;opacity:.8">THE WIN</div><div style="font-weight:700">{r['win'].split(' · ')[0]}</div><div>{r['win'].split(' · ')[1]}</div></div>
<div style="display:flex;flex-direction:column"><div style="{MS};font-weight:800;font-size:11px;letter-spacing:2px;margin-bottom:5px;opacity:.8">BIO</div><div>{r['bio']}</div><div style="margin-top:auto;padding-top:6px">{r['fav']}</div></div></div></div>
</div></div></div></body></html>'''
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':630,'height':880},device_scale_factor=760/630)
    for r in R:
      open('rw.html','w').write(card(r)); await pg.goto('file://'+os.path.abspath('rw.html')); await pg.wait_for_timeout(400)
      await pg.screenshot(path=r['key']+'.png',omit_background=True)
      im=Image.open(r['key']+'.png').resize((760,1062),Image.LANCZOS); im.save(f"../../site/img/{r['key']}.webp",quality=90,method=6)
    await b.close()
asyncio.run(main())
ims=[Image.open(f"../../site/img/{r['key']}.webp").convert('RGBA') for r in R]
W=Image.new('RGBA',(760*3+40,1062),(240,228,232,255))
for i,im in enumerate(ims):W.alpha_composite(im,(i*780,0))
W.convert('RGB').resize((1170,545)).save('preview.jpg',quality=85)
