"""Speed check: plays a pack through at iPhone size with the CPU slowed down, and reports smoothness per step.

    python3 tools/perf.py            # base pack + inform pack, CPU slowed 4x
    python3 tools/perf.py --cpu 6    # harsher (older phone)

Numbers are for comparing before/after a change, not absolute phone FPS (no GPU here).
"""
import asyncio, argparse, threading, functools, http.server, os, statistics
from playwright.async_api import async_playwright
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','site')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
def serve():
    h=functools.partial(Q,directory=ROOT)
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),h); threading.Thread(target=s.serve_forever,daemon=True).start(); return s.server_address[1]
REC="""window.__f=[];(function L(t){window.__f.push([t,clock,typeof INF!=='undefined'&&INF]);requestAnimationFrame(L)})(performance.now());"""
def phase(c,T):
    if c<=T['ZOOM0']:return '1 carousel'
    if c<T['CUT0']:return '2 pack zoom'
    if c<T['C0']:return '3 tear + burst'
    if c<T['R']:return '4 cards 1-4'
    if c<T['G']:return '5 card 5 / inform'
    return '6 collection'
async def run(p,port,cpu,inform):
    b=await p.chromium.launch()
    pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=3,is_mobile=True,has_touch=True)
    cdp=await pg.context.new_cdp_session(pg); await cdp.send('Emulation.setCPUThrottlingRate',{'rate':cpu})
    await pg.goto(f'http://127.0.0.1:{port}/'); await pg.wait_for_timeout(2500)
    await pg.evaluate("try{localStorage.clear()}catch(e){};owned=new Set();"+("{const r=Math.random;Math.random=()=>0.05;start();Math.random=r}" if inform else "{const r=Math.random;Math.random=()=>0.95;start();Math.random=r}"))
    T=await pg.evaluate("({ZOOM0:T_ZOOM[0],CUT0:T_CUT0,C0:T_C0,R:T_R,G:T_G})")
    await pg.evaluate(REC)
    await pg.wait_for_timeout(1800)
    for _ in range(12):
        if await pg.evaluate("waiting&&waiting.k==='end'"):break
        for _ in range(200):
            if await pg.evaluate("!!waiting"):break
            await pg.wait_for_timeout(100)
        await pg.wait_for_timeout(500); await pg.keyboard.press('Space')
    await pg.wait_for_timeout(1500)
    f=await pg.evaluate("window.__f"); await b.close()
    by={}
    for (t0,c0,_),(t1,c1,_) in zip(f,f[1:]): by.setdefault(phase(c1,T),[]).append(t1-t0)
    return by
def report(name,by):
    print(f"\n{name}\n  {'step':22}{'fps':>6}{'p95 ms':>8}{'janky':>8}")
    tot=[]
    for k in sorted(by):
        d=by[k]; tot+=d; fps=1000/statistics.mean(d); p95=sorted(d)[int(len(d)*.95)-1]; j=sum(x>33.4 for x in d)/len(d)*100
        print(f"  {k:22}{fps:6.0f}{p95:8.0f}{j:7.0f}%")
    return tot
async def main():
    a=argparse.ArgumentParser(); a.add_argument('--cpu',type=float,default=4); o=a.parse_args()
    port=serve()
    async with async_playwright() as p:
        allf=report('BASE PACK',await run(p,port,o.cpu,False))+report('INFORM PACK',await run(p,port,o.cpu,True))
    print(f"\nOverall: {1000/statistics.mean(allf):.0f} fps avg, {sum(x>33.4 for x in allf)/len(allf)*100:.0f}% janky frames (CPU {o.cpu}x slower)")
asyncio.run(main())
