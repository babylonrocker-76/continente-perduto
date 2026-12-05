import asyncio,sys,json
from playwright.async_api import async_playwright
INIT="window.AudioContext=class extends OfflineAudioContext{constructor(){super(2,44100*9,44100)}};"
JS="""async([kind,name,inten])=>{music.mode('none');music.start();const ac=music._ac();
 if(kind=='sfx'){music.sfx(name)}else{music.mode(name);music.inten(inten);music.tick(8.5)}
 const b=await ac.startRendering();const o=[];let nan=0,pk=0;const d=b.getChannelData(0),sr=b.sampleRate;
 for(let s=0;s<9;s++){let e=0,m=0;for(let i=s*sr;i<(s+1)*sr;i++){const x=d[i];if(x!==x)nan++;e+=x*x;m=Math.max(m,Math.abs(x))}o.push([+Math.sqrt(e/sr).toFixed(3),+m.toFixed(2)]);pk=Math.max(pk,m)}
 return {nan,pk:+pk.toFixed(2),rms:o.map(x=>x[0])}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        tests=[('mus',m,i) for m,i in [('map',.5),('menu',.5),('battle',.4),('battle',.9)]]+[('sfx',n,0) for n in "click dice clash hit step sail explore build loot coin card roar gong boom ping endturn err fanfare win lose vict".split()]
        for t in tests:
            pg=await b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));await pg.add_init_script(INIT)
            await pg.goto('file://'+sys.argv[1]);r=await pg.evaluate(JS,list(t));print(t[:2],t[2] if t[0]=='mus' else '',r['nan'],r['pk'],r['rms'][:7] if t[0]=='mus' else max(r['rms']),errs or '');await pg.close()
        await b.close()
asyncio.run(main())
