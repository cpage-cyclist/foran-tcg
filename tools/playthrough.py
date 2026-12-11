"""Plays a pack at iPhone size and saves a screenshot at every step, for checking visual changes.

    python3 tools/playthrough.py            # base pack
    python3 tools/playthrough.py --inform   # force an inform pack
Screenshots go to tools/shots/ (git-ignored), plus a contact sheet: tools/shots/sheet.jpg
"""
import asyncio, argparse, os, threading, functools, http.server
from playwright.async_api import async_playwright
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..','site'); OUT=os.path.join(HERE,'shots')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
async def main(inform):
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=ROOT)); threading.Thread(target=s.serve_forever,daemon=True).start()
    os.makedirs(OUT,exist_ok=True); shots=[]
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':393,'height':852},device_scale_factor=2,is_mobile=True,has_touch=True)
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(f'http://127.0.0.1:{s.server_address[1]}/'); await pg.wait_for_timeout(1500)
        await pg.evaluate("try{localStorage.clear()}catch(e){};owned=new Set();{const r=Math.random;Math.random=()=>%s;start();Math.random=r}"%('0.05' if inform else '0.95'))
        async def snap(tag):
            f=os.path.join(OUT,f'{len(shots):02d}_{tag}.jpg'); await pg.screenshot(path=f,type='jpeg',quality=70); shots.append(f)
        for step in range(14):
            for _ in range(80):
                if await pg.evaluate("!!waiting"):break
                await pg.wait_for_timeout(100)
            k=await pg.evaluate("waiting.k"); await pg.wait_for_timeout(400); await snap(k)
            if k=='end':break
            await pg.keyboard.press('Space'); await pg.wait_for_timeout(260); await snap('mid')
        await b.close()
    ims=[Image.open(f).resize((196,425)) for f in shots]; cols=8; rows=-(-len(ims)//cols)
    W=Image.new('RGB',(cols*200,rows*430),'white')
    for i,im in enumerate(ims): W.paste(im,((i%cols)*200,(i//cols)*430))
    W.save(os.path.join(OUT,'sheet.jpg'),quality=80); print(f'{len(shots)} shots -> {OUT}/sheet.jpg; page errors: {errs or "none"}')
a=argparse.ArgumentParser(); a.add_argument('--inform',action='store_true'); asyncio.run(main(a.parse_args().inform))
