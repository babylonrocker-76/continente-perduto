import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1900,'height':1030});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file://'+sys.argv[1])
        await pg.evaluate("document.getElementById('battle')&&(window.btClose&&0)")
        await pg.evaluate("start(4,['A','B','C','D'],[0,1,2,3])")
        print(await pg.evaluate("[G.nv.hs.join('|'),LAND.length,Math.min(...LAND.map(l=>hd2(H[l].q,H[l].r,H[G.nv.v].q,H[G.nv.v].r)))]"))
        await pg.evaluate("for(let i=0;i<4;i++){G.cur=i;land(LAND[Math.floor(i*LAND.length/4)])}G.cur=0;Object.keys(H).forEach(k=>G.disc.add(k));draw()")
        # sposta esercito adiacente al villaggio
        await pg.evaluate("{const v=G.nv.v,n=nb(v).find(x=>!G.nv.hs.includes(x)&&G.own[x]==null);setPos(G.P[0],0,n);G.ap=3;draw()}")
        print(await pg.evaluate("[G.nv.base,G.nv.wn]"))
        await pg.screenshot(path='v12_map.png')
        await pg.evaluate("hx(G.nv.v)");await asyncio.sleep(.3)
        print(await pg.evaluate("[G.P[0].pos==G.nv.v,G.ap]"))
        await pg.evaluate("G.ap=3;G.P[0].armies[0].pos=G.nv.v;draw()");await asyncio.sleep(.3)
        await pg.screenshot(path='v12_panel.png')
        await pg.evaluate("assaultN()");await asyncio.sleep(1.2)
        await pg.screenshot(path='v12_battle.png')
        print(await pg.evaluate("[G.pvp.won,G.pvp.extra,G.pvp.need,G.pvp.R.length]"))
        print(errs or 'nessun errore');await b.close()
asyncio.run(main())
