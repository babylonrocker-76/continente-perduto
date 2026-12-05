import sys
s=open(sys.argv[1]).read()
def rep(x,y):
    global s
    if s.count(x)!=1: print('!!',s.count(x),x[:70]); sys.exit(1)
    s=s.replace(x,y)
# token nell'header (mai nell'URL) + SSE via fetch
rep("async function resync(force){try{const x=await fetch(`/api/sync?room=${NET.room}&token=${NET.token}`);","async function resync(force){try{const x=await fetch('/api/sync?room='+encodeURIComponent(NET.room),{headers:{'X-Token':NET.token},cache:'no-store'});")
a=s.index("function connect(){es=new EventSource");b=s.index("setInterval(()=>{if(NET&&!PB&&!PQ)resync(false)},3500);")
conn='''function connect(){if(es&&es.close)es.close();let dead=false,cur=null;es={close(){dead=true;if(cur)cur.abort()}};
 (async()=>{for(;!dead;){let wdt=null;try{cur=new AbortController();const r=await fetch('/api/events?room='+encodeURIComponent(NET.room),{headers:{'X-Token':NET.token},signal:cur.signal,cache:'no-store'});
   if(r.status==403||r.status==404){if(!dead)roomGone();return}
   if(!r.ok||!r.body)throw 0;OFF=false;if(G&&G.P&&MY<G.P.length)render();
   const rd=r.body.getReader(),dec=new TextDecoder();let buf='',wd=Date.now();const c0=cur;wdt=setInterval(()=>{if(Date.now()-wd>30000)c0.abort()},5000);
   for(;;){const{value,done}=await rd.read();if(done)break;wd=Date.now();buf+=dec.decode(value,{stream:true});let i;
    while((i=buf.indexOf('\\n\\n'))>=0){const blk=buf.slice(0,i);buf=buf.slice(i+2);const d=blk.split('\\n').filter(l=>l.startsWith('data: ')).map(l=>l.slice(6)).join('\\n');if(d){try{handle(JSON.parse(d))}catch(e){}}}}
  }catch(e){}
  if(wdt)clearInterval(wdt);if(dead)return;OFF=true;if(G&&G.P&&MY<G.P.length)render();await sleep(1500)}})()}
'''
s=s[:a]+conn+s[b:]
# codice stanza a 6 caratteri
rep("if(code.length<4)return er('Scrivi il codice della stanza (4 caratteri).')","if(code.length<6)return er('Scrivi il codice della stanza (6 caratteri).')")
rep('<input id="cd" placeholder="CODICE" size="5"','<input id="cd" placeholder="CODICE" size="8" maxlength="8"')
# difesa in profondita': pulizia delle stringhe dello stato ricevuto
rep("function unpack(s){H=s.H;","const scrubC=o=>{if(typeof o=='string')return o.replace(/[<>&\"'`\\\\]/g,'');if(Array.isArray(o)){for(let i=0;i<o.length;i++)o[i]=scrubC(o[i]);return o}if(o&&typeof o=='object'){for(const k of Object.keys(o))o[k]=scrubC(o[k]);return o}return o};\nfunction unpack(s){scrubC(s.G);H=s.H;")
rep(".toUpperCase().replace(/[^A-Z0-9]/g,'').slice(0,4)}\">",".toUpperCase().replace(/[^A-Z0-9]/g,'').slice(0,8)}\">")
open(sys.argv[2],'w').write(s);print('ok')
