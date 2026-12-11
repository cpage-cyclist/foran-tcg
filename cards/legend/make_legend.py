"""Renders the Robin Mould LEGEND card -> site/img/LEG_Robin_Mould.webp
Stats: average of the squad's rouleurs (Giles, Snodden, Doig) + 10%."""
import asyncio, os
from playwright.async_api import async_playwright
from PIL import Image
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
# monochrome map: grey roads on near-black
a=np.asarray(Image.open('map_red.jpg').convert('L')).astype(np.float32); vals,c=np.unique(a.astype(int),return_counts=True); b0=vals[c.argmax()]
d=a-b0; out=14+np.clip(d/18,0,1)*58+np.clip(-d/14,0,1)*(a>b0-25)*18
Image.fromarray(np.clip(out,0,255).astype(np.uint8)).convert('RGB').save('map_mono.jpg',quality=90)
RIDERS={'Jordan_Giles':(5,95,90,90,400,1146),'Ollie_Snodden':(61,88,71,60,415,1570),'Tom_Doig':(92,80,48,60,407,1750)}
avg=[sum(r[i] for r in RIDERS.values())/3*1.10 for i in range(6)]
ST=[('SPRINT',avg[0],100,''),('ONE-DAY',avg[1],100,''),('CLIMBING',avg[2],100,''),('GC',avg[3],100,''),('THRESHOLD',avg[4],450,'W'),('PEAK POWER',avg[5],2000,'W')]
MS='font-family:Montserrat,sans-serif'
def stat(l,v,mx,u):
  v=round(v); uu=f'<span style="font-size:14px">{u}</span>' if u else ''
  lab=l.replace(' ','<br>') if l=='PEAK POWER' else l
  return f'''<div><div style="display:flex;align-items:flex-end;justify-content:space-between;gap:8px;height:34px"><div style="{MS};font-weight:700;font-size:12px;letter-spacing:1.5px;line-height:1.1;padding-bottom:2px">{lab}</div>
<div style="{MS};font-weight:900;font-size:34px;line-height:1;color:#f3dc9a">{v}{uu}</div></div>
<div style="margin-top:6px;height:7px;border-radius:4px;overflow:hidden;background:rgba(255,255,255,.2)"><div style="height:100%;border-radius:4px;width:{min(v/mx,1)*100:.0f}%;background:linear-gradient(90deg,#c9a24a,#f6e3a6)"></div></div></div>'''
lab=lambda t:f'<div style="font-size:11px;letter-spacing:1.5px;font-weight:600;opacity:.75">{t}</div>'
im=Image.open('robin.png'); s=1.0; hx,hy=165,60  # head centre in robin.png
HTML=f'''<html><head><style>body{{margin:0;background:transparent}}</style></head><body>
<div style="width:630px;height:880px;position:relative;border-radius:28px;padding:16px;box-sizing:border-box;background:linear-gradient(150deg,#fff8e4,#c9a24a 28%,#fff3cf 50%,#a9822f 75%,#f7e6b5)">
<div style="position:absolute;inset:0;border-radius:28px;padding:16px;background:conic-gradient(from 30deg,rgba(255,255,255,.5),rgba(255,230,170,.2),rgba(255,255,255,.55),rgba(200,170,110,.2),rgba(255,255,255,.5));mix-blend-mode:screen;-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor"></div>
<div style="width:100%;height:100%;position:relative;overflow:hidden;border-radius:14px;font-family:Inter,sans-serif;background:#0d0d0e;color:#fff">
<img src="map_mono.jpg" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">
<div style="position:absolute;left:-80px;top:40px;width:600px;height:600px;background:radial-gradient(circle,rgba(255,240,200,.28),rgba(255,240,200,0) 65%)"></div>
<img src="robin.png" style="position:absolute;left:{190-hx*s-16:.0f}px;top:{150-hy*s-16:.0f}px;width:{im.width*s:.0f}px;filter:contrast(1.08) drop-shadow(0 10px 24px rgba(0,0,0,.7))">
<div style="position:absolute;inset:0;mix-blend-mode:overlay;opacity:.16;background:repeating-linear-gradient(60deg,rgba(255,255,255,0) 0,rgba(255,255,255,.5) 2px,rgba(255,255,255,0) 6px)"></div>
<div style="position:relative;height:100%;box-sizing:border-box;padding:24px 26px;display:flex;flex-direction:column;gap:12px">
<div style="display:flex;align-items:center;justify-content:space-between"><img src="foran.webp" style="height:24px;filter:drop-shadow(0 2px 6px rgba(0,0,0,.35))">
<div style="background:linear-gradient(135deg,#fff3cf,#c9a24a);color:#1b1408;{MS};font-weight:900;font-size:13px;letter-spacing:4px;padding:7px 12px;border-radius:6px">LEGEND</div></div>
<div style="flex:1;min-height:0;display:flex;justify-content:flex-end;align-items:center"><div style="width:210px;display:flex;flex-direction:column;gap:14px;background:rgba(10,10,12,.62);border-radius:14px;padding:14px">
{''.join(stat(*x) for x in ST)}</div></div>
<div style="height:290px;flex:none;box-sizing:border-box;border-radius:14px;padding:16px 18px;display:flex;flex-direction:column;gap:12px;background:rgba(246,241,230,.94);color:#1b1408">
<div style="display:flex;align-items:flex-start;justify-content:space-between;gap:12px"><h1 style="margin:0;{MS};font-weight:900;font-size:36px;line-height:1">ROBIN MOULD</h1><div style="{MS};font-weight:800;font-size:14px;letter-spacing:1.5px;line-height:1">ROULEUR</div></div>
<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;font-size:17px;font-weight:700"><div>{lab('WITH FORAN')}From day one</div><div>{lab('ROLE')}Road captain</div><div>{lab('NOW')}Netherlands</div></div>
<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;font-size:13.5px;line-height:1.38;flex:1;min-height:0">
<div><div style="{MS};font-weight:800;font-size:11px;letter-spacing:2px;margin-bottom:5px;opacity:.75">THE LEGEND</div><div style="font-weight:700">The evergreen road captain</div><div>With the team from the very start.</div></div>
<div style="display:flex;flex-direction:column"><div style="{MS};font-weight:800;font-size:11px;letter-spacing:2px;margin-bottom:5px;opacity:.75">BIO</div><div>Kept the bunch in line and the team on the front for years, until we lost him to the Netherlands. Sorely missed.</div></div></div></div>
</div></div></div></body></html>'''
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':630,'height':880},device_scale_factor=760/630)
    open('legend.html','w').write(HTML); await pg.goto('file://'+os.path.abspath('legend.html')); await pg.wait_for_timeout(400)
    await pg.screenshot(path='legend.png',omit_background=True); await b.close()
  Image.open('legend.png').resize((760,1062),Image.LANCZOS).save('../../site/img/LEG_Robin_Mould.webp',quality=82,method=6)
  print('stats',[round(x) for x in avg])
asyncio.run(main())
