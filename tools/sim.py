import asyncio,sys,json,time
from playwright.async_api import async_playwright
N=int(sys.argv[2]);OUT=sys.argv[3]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.set_default_timeout(280000)
        await pg.goto('file://'+sys.argv[1]);await pg.evaluate(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'sim.js')).read());await pg.evaluate('SIM.W='+sys.argv[4])
        res=[];t=time.time()
        for s in range(0,N,6):
            res+=await pg.evaluate(f'SIM.run({min(6,N-s)},{s})')
            json.dump(res,open(OUT,'w'));print(len(res),round(time.time()-t),'s',errs[:2],flush=True)
        json.dump(await pg.evaluate('SIM.FS'),open(OUT+'.fs','w'));await b.close()
asyncio.run(main())
