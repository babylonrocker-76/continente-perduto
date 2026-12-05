// Terre Perdute - server (solo moduli built-in): serve index.html + stanze multiplayer (SSE + POST)
// Versione "hardened": validazione degli input, rate limit per IP, limiti di risorse, header di sicurezza,
// sanificazione dello stato condiviso, nessun crash su input malformato. Pensato per stare dietro a un reverse proxy (Traefik).
'use strict';
const http=require('http'),fs=require('fs'),path=require('path'),crypto=require('crypto');
const E=process.env,PORT=+E.PORT||3000,TRUST=E.TRUST_PROXY==='1';                       // TRUST_PROXY=1: l'IP del client si legge dall'ultimo valore di X-Forwarded-For (messo da Traefik)
const ORIGINS=(E.ALLOWED_ORIGINS||'').split(',').map(s=>s.trim().replace(/\/$/,'')).filter(Boolean);   // es. https://gioco.tuodominio.it (se vuoto: Origin deve coincidere con Host)
const LIM={rooms:+E.MAX_ROOMS||200,roomsIp:+E.MAX_ROOMS_PER_IP||4,sseIp:+E.MAX_SSE_PER_IP||10,sseRoom:12,state:+E.MAX_STATE_BYTES||400e3,small:8e3};
const HTML=fs.readFileSync(path.join(__dirname,'index.html'));
const ALPHA='ABCDEFGHJKLMNPQRSTUVWXYZ23456789',CODELEN=6;
const SEC={'X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','X-Frame-Options':'DENY','Cross-Origin-Opener-Policy':'same-origin','Cross-Origin-Resource-Policy':'same-origin',
 'Permissions-Policy':'camera=(),microphone=(),geolocation=(),payment=(),usb=(),interest-cohort=()',
 'Content-Security-Policy':"default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' blob:; connect-src 'self'; font-src 'self' data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; object-src 'none'; upgrade-insecure-requests"};
const rooms=new Map(),buckets=new Map(),sseIp=new Map();
const BAD=/[<>&"'`\\\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f\u2028\u2029]/g;
const isObj=o=>o!==null&&typeof o==='object'&&!Array.isArray(o);
const code=x=>String(x==null?'':x).toUpperCase().replace(/[^A-Z0-9]/g,'').slice(0,8);
const clean=n=>String(n==null?'':n).replace(BAD,'').trim().slice(0,16);
const uniq=(R,n)=>{let c=n,k=2;while(R.players.some(p=>p.name.toLowerCase()==c.toLowerCase()))c=n.slice(0,13)+' '+k++;return c};
const eq=(a,b)=>{if(typeof a!=='string'||typeof b!=='string'||a.length!==b.length)return false;try{return crypto.timingSafeEqual(Buffer.from(a),Buffer.from(b))}catch(e){return false}};
const find=(R,tok)=>R&&R.players.find(p=>eq(p.token,tok));
const on=r=>{const t=new Set([...r.clients.values()].map(c=>c.tok));return r.players.map(p=>t.has(p.token))};
const msg=r=>r.state?{state:r.state,v:r.v,on:on(r)}:{lobby:1,room:r.id,names:r.players.map(p=>p.name),nats:r.players.map(p=>p.nat),on:on(r)};
const bc=(r,except,m)=>{const d='data: '+JSON.stringify(m||msg(r))+'\n\n';for(const[c,t]of r.clients)if(t.tok!==except){if(c.writableLength>2e6){c.destroy();continue}try{c.write(d)}catch(e){}}};
const hdr=(extra,q)=>{const h={...SEC,'Cache-Control':'no-store',...extra};if(q&&TRUST&&String(q.headers['x-forwarded-proto']||'').split(',')[0].trim()==='https')h['Strict-Transport-Security']='max-age=31536000; includeSubDomains';return h};
const send=(s,c,o,q)=>{if(s.headersSent||s.writableEnded)return;s.writeHead(c,hdr({'Content-Type':'application/json'},q));s.end(JSON.stringify(o))};
const ipOf=q=>{if(TRUST){const x=String(q.headers['x-forwarded-for']||'').split(',').map(v=>v.trim()).filter(Boolean);if(x.length)return x[x.length-1]}return q.socket.remoteAddress||'?'};
const hit=(k,max,win)=>{const n=Date.now();let b=buckets.get(k);if(!b||b.r<n){b={c:0,r:n+win};buckets.set(k,b)}return ++b.c<=max};
const freeNat=R=>[0,1,2,3].find(x=>!R.players.some(p=>p.nat===x));
const newId=()=>{let id;do{id='';for(let i=0;i<CODELEN;i++)id+=ALPHA[crypto.randomInt(ALPHA.length)]}while(rooms.has(id));return id};
const fail=(status,error)=>Object.assign(new Error(error),{status,error});
// corpo della richiesta: limite di dimensione, timeout, solo oggetto JSON
const body=(q,limit)=>new Promise((ok,no)=>{const ch=[];let n=0,done=false;const end=(f,v)=>{if(!done){done=true;clearTimeout(t);f(v)}};
 const t=setTimeout(()=>end(no,fail(408,'richiesta troppo lenta')),10000);
 q.on('data',c=>{n+=c.length;if(n>limit){end(no,fail(413,'richiesta troppo grande'));return}if(!done)ch.push(c)});
 q.on('error',()=>end(no,fail(400,'richiesta non valida')));q.on('aborted',()=>end(no,fail(400,'richiesta interrotta')));
 q.on('end',()=>{let o;try{o=JSON.parse(Buffer.concat(ch).toString('utf8'))}catch(e){return end(no,fail(400,'JSON non valido'))}if(!isObj(o))return end(no,fail(400,'JSON non valido'));end(ok,o)})});
// pulizia ricorsiva dello stato inviato dai client: niente HTML/virgolette nelle stringhe (anti-XSS tra giocatori), niente chiavi pericolose, profondità e dimensioni limitate
function scrub(o,d=0){if(d>30)throw fail(400,'stato troppo annidato');
 if(typeof o==='string')return o.replace(BAD,'').slice(0,2000);
 if(Array.isArray(o)){if(o.length>6000)throw fail(400,'array troppo grande');for(let i=0;i<o.length;i++)o[i]=scrub(o[i],d+1);return o}
 if(o&&typeof o==='object'){const r={};let n=0;for(const k of Object.keys(o)){if(k==='__proto__'||k==='constructor'||k==='prototype')continue;if(++n>400)throw fail(400,'oggetto troppo grande');r[k.replace(BAD,'').slice(0,60)]=scrub(o[k],d+1)}return r}
 if(typeof o==='number')return Number.isFinite(o)?o:0;return o}
function vetState(R,st,seat){
 if(!isObj(st)||!isObj(st.G)||!isObj(st.H)||!Array.isArray(st.LAND))throw fail(400,'stato non valido');
 const G=st.G;if(!Array.isArray(G.P)||G.P.length<1||G.P.length>4||G.P.length>R.players.length+0&&!R.state)throw fail(400,'giocatori non validi');
 G.P.forEach(p=>{if(!isObj(p)||!Array.isArray(p.hand)||!Array.isArray(p.armies)||!isObj(p.res))throw fail(400,'giocatore non valido')});
 if(!Number.isInteger(G.cur)||G.cur<0||G.cur>=G.P.length||!Number.isFinite(G.turn)||typeof G.phase!=='string')throw fail(400,'stato non valido');
 const prev=R.state&&R.state.G;
 if(prev){const reset=seat===0&&prev.phase==='over';
  if(!reset){if(G.turn<prev.turn)throw fail(409,'turno non valido');if(prev.phase==='over'&&G.phase!=='over')throw fail(409,'partita conclusa');
   const n=prev.P.length;if(G.cur!==prev.cur&&G.cur!==(prev.cur+1)%n&&G.cur!==(prev.cur+1)%G.P.length)throw fail(409,'cambio turno non valido')}}
 const s=scrub(st);                                              // nomi e fazioni sono decisi dal server, non dal client
 s.G.P.forEach((p,i)=>{const rp=R.players[i];if(rp){p.n=rp.name;if(Number.isInteger(rp.nat))p.nat=rp.nat}});
 return s}
const server=http.createServer((q,s)=>{handle(q,s).catch(e=>{if(e&&e.status){if(e.status==408||e.status==413){s.shouldKeepAlive=false;s.once('finish',()=>{try{q.socket.destroy()}catch(_){}})}send(s,e.status,{error:e.error},q)}else{console.error('ERR',e&&e.stack||e);send(s,500,{error:'errore interno'},q)}})});
server.headersTimeout=30000;server.requestTimeout=30000;server.keepAliveTimeout=75000;server.maxHeadersCount=60;server.maxConnections=600;
async function handle(q,s){
 const ip=ipOf(q),m=q.method;
 if(m!=='GET'&&m!=='POST'&&m!=='HEAD'){s.writeHead(405,hdr({Allow:'GET, POST, HEAD'},q));return s.end()}
 const u=new URL(q.url,'http://x'),P=u.pathname;
 if(P==='/health')return send(s,200,{ok:1},q);
 if(!hit('g:'+ip,600,60000))return send(s,429,{error:'troppe richieste: riprova tra poco'},q);
 if((m==='GET'||m==='HEAD')&&P==='/'){s.writeHead(200,hdr({'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-cache'},q));return s.end(m==='HEAD'?undefined:HTML)}
 if(P==='/favicon.ico'){s.writeHead(204,hdr({},q));return s.end()}
 if(m==='HEAD')return send(s,404,{},q);
 // ---- lettura (SSE / sync): il token viaggia nell'header X-Token, mai nell'URL
 if(m==='GET'&&(P==='/api/events'||P==='/api/sync')){
  const r=rooms.get(code(u.searchParams.get('room'))),pl=find(r,String(q.headers['x-token']||''));
  if(!pl){if(!hit('miss:'+ip,40,600000))return send(s,429,{error:'troppi tentativi'},q);return send(s,403,{error:'stanza non trovata'},q)}
  if(P==='/api/sync')return send(s,200,msg(r),q);
  if(r.clients.size>=LIM.sseRoom||(sseIp.get(ip)||0)>=LIM.sseIp)return send(s,429,{error:'troppe connessioni'},q);
  s.writeHead(200,hdr({'Content-Type':'text/event-stream','Cache-Control':'no-cache','Connection':'keep-alive','X-Accel-Buffering':'no'},q));
  sseIp.set(ip,(sseIp.get(ip)||0)+1);s.setTimeout(0);q.socket.setKeepAlive(true,30000);
  r.clients.set(s,{tok:pl.token,ip});s.write('retry: 1500\ndata: '+JSON.stringify(msg(r))+'\n\n');bc(r,pl.token,{on:on(r)});
  let gone=false;const hb=setInterval(()=>{try{s.write(': ping\n\n')}catch(e){}},10000);
  const bye=()=>{if(gone)return;gone=true;clearInterval(hb);r.clients.delete(s);const n=(sseIp.get(ip)||1)-1;n>0?sseIp.set(ip,n):sseIp.delete(ip);bc(r,null,{on:on(r)})};
  q.on('close',bye);s.on('close',bye);s.on('error',bye);return}
 if(m!=='POST')return send(s,404,{},q);
 // ---- scritture: solo JSON, solo dalla stessa origine
 if(!/^application\/json\b/i.test(String(q.headers['content-type']||'')))return send(s,415,{error:'content-type non valido'},q);
 const o=q.headers.origin;if(o){const ok=ORIGINS.length?ORIGINS.includes(o.replace(/\/$/,'')):(()=>{try{return new URL(o).host===q.headers.host}catch(e){return false}})();if(!ok)return send(s,403,{error:'origine non consentita'},q)}
 const big=P==='/api/state'||P==='/api/addplayer',b=await body(q,big?LIM.state:LIM.small);
 if(P==='/api/create'){
  if(!hit('create:'+ip,6,600000))return send(s,429,{error:'hai creato troppe stanze: riprova più tardi'},q);
  let mine=0;for(const r of rooms.values())if(r.ip===ip)mine++;
  if(rooms.size>=LIM.rooms||mine>=LIM.roomsIp)return send(s,503,{error:'server occupato: troppe stanze attive'},q);
  const id=newId(),t=crypto.randomUUID(),name=clean(b.name)||'Giocatore 1';
  rooms.set(id,{id,ip,players:[{name,token:t,nat:0}],clients:new Map(),state:null,v:0,last:Date.now()});return send(s,200,{room:id,token:t,seat:0,name},q)}
 const cd=code(b.room),R=cd.length===CODELEN?rooms.get(cd):null;
 if(!R){if(!hit('miss:'+ip,40,600000))return send(s,429,{error:'troppi tentativi'},q);return send(s,404,{error:'Stanza non trovata: controlla il codice ('+CODELEN+' caratteri)'},q)}
 if(P==='/api/join'){
  if(!hit('join:'+ip,60,600000))return send(s,429,{error:'troppi tentativi'},q);
  const typed=clean(b.name);
  if(R.state){
   const i=R.players.findIndex(p=>p.name.toLowerCase()==typed.toLowerCase());
   if(i>=0){if(on(R)[i])return send(s,409,{error:'Il giocatore «'+R.players[i].name+'» è già connesso. Se è una tua scheda rimasta aperta, chiudila e riprova.'},q);
    return send(s,200,{room:R.id,token:R.players[i].token,seat:i,name:R.players[i].name,rejoin:1},q)}
   if(R.players.length>=4)return send(s,409,{error:'La stanza è piena (4 giocatori). Per rientrare usa uno di questi nomi: '+R.players.map(p=>p.name).join(', ')},q);
   const t=crypto.randomUUID(),name=uniq(R,typed||'Giocatore '+(R.players.length+1));
   R.players.push({name,token:t,nat:freeNat(R),late:true});R.last=Date.now();return send(s,200,{room:R.id,token:t,seat:R.players.length-1,name,late:1},q)}
  if(R.players.length>=4)return send(s,409,{error:'Stanza piena (max 4)'},q);
  const t=crypto.randomUUID(),name=uniq(R,typed||'Giocatore '+(R.players.length+1));
  R.players.push({name,token:t,nat:freeNat(R)});R.last=Date.now();bc(R);return send(s,200,{room:R.id,token:t,seat:R.players.length-1,name},q)}
 const me=find(R,b.token);
 if(P==='/api/nation'){if(!me||R.state)return send(s,403,{error:'non autorizzato'},q);const n=+b.nat;if(![0,1,2,3].includes(n))return send(s,400,{error:'nazione non valida'},q);
  if(R.players.some(p=>p!==me&&p.nat===n))return send(s,409,{error:'Nazione già scelta da un altro giocatore'},q);me.nat=n;bc(R);return send(s,200,{ok:1},q)}
 if(P==='/api/addplayer'){
  const seat=me?R.players.indexOf(me):-1,PL=R.state&&R.state.G&&R.state.G.P;if(seat<0||!Array.isArray(PL)||!isObj(b.player))return send(s,403,{error:'non autorizzato'},q);
  if(PL.length>seat)return send(s,200,{ok:1,already:1},q);
  if(PL.length<seat)return send(s,409,{error:'Un altro giocatore sta entrando: riprovo…',retry:1},q);
  if(PL.length>=4)return send(s,409,{error:'stanza piena'},q);
  const nat=+b.player.nat;if(![0,1,2,3].includes(nat)||PL.some(p=>p.nat===nat))return send(s,409,{error:'Nazione già scelta da un altro giocatore'},q);
  if(JSON.stringify(b.player).length>40000||!Array.isArray(b.player.hand)||!Array.isArray(b.player.armies)||!isObj(b.player.res))return send(s,400,{error:'dati non validi'},q);
  const pl=scrub(b.player);pl.n=R.players[seat].name;pl.nat=nat;R.players[seat].nat=nat;PL.push(pl);
  R.state.G.log.unshift({c:'gain',s:'👋 '+pl.n+' si unisce alla partita: sbarcherà al suo turno'});R.v++;R.last=Date.now();bc(R);return send(s,200,{ok:1,v:R.v},q)}
 if(P==='/api/state'){const seat=me?R.players.indexOf(me):-1;if(seat<0||!isObj(b.state))return send(s,403,{error:'non autorizzato'},q);
  if(R.state?R.state.G.cur!==seat:seat!==0)return send(s,409,{error:'non è il tuo turno'},q);
  const st=vetState(R,b.state,seat);
  let extra=null,from=0;
  if(R.state&&st.G.P.length<R.state.G.P.length){from=st.G.P.length;extra=R.state.G.P.slice(from);st.G.P.push(...extra)}
  R.state=st;R.v++;R.last=Date.now();bc(R,me.token);return send(s,200,{ok:1,v:R.v,extra,from},q)}
 send(s,404,{},q)}
server.listen(PORT,()=>console.log('Terre Perdute su porta '+PORT));
setInterval(()=>{const n=Date.now();for(const[k,r]of rooms){const idle=n-r.last;if(idle>(r.state?864e5:72e5)){for(const c of r.clients.keys())try{c.end()}catch(e){}rooms.delete(k)}}for(const[k,b]of buckets)if(b.r<n)buckets.delete(k)},6e4).unref();
process.on('uncaughtException',e=>console.error('uncaught',e&&e.stack||e));
process.on('unhandledRejection',e=>console.error('unhandled',e&&e.stack||e));
for(const sig of['SIGTERM','SIGINT'])process.on(sig,()=>{console.log('chiusura');server.close(()=>process.exit(0));setTimeout(()=>process.exit(0),3000).unref()});
