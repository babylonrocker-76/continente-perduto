window.SIM=(()=>{
render=()=>{};draw=()=>{};lscape=()=>'';
const FS={};const f0=fight;fight=function(p,t,ctx,b){const r=f0(p,t,ctx,b);const key=p.nat+'|'+ctx.split(' ')[0];const o=FS[key]||(FS[key]=[0,0,0,0]);o[0]++;o[1]+=r?1:0;o[2]+=G.last?G.last.att:0;o[3]+=G.last?G.last.pw:0;return r};
const PERMS=[];(function p(a,r){if(!a.length)return PERMS.push(r);a.forEach((x,i)=>p(a.filter((_,j)=>j!=i),[...r,x]))})([0,1,2,3],[]);
const tot=p=>Object.values(p.res).reduce((a,b)=>a+b,0);
const bfs=(from,goal)=>{const dist={[from]:0},prev={},q=[from];let best=null,bs=1e9;
 while(q.length){const u=q.shift(),d=dist[u];for(const v of nb(u)){if(dist[v]!=null)continue;const disc=G.disc.has(v);dist[v]=d+1;prev[v]=u;const sc=goal(v,disc);if(sc!=null&&d+1+sc<bs){bs=d+1+sc;best=v}if(disc)q.push(v)}}
 if(best==null)return null;let c=best;while(prev[c]!==from)c=prev[c];return{next:c,target:best}};
const cstS=(p,t)=>cst(p,t);
function equipAll(p){for(let j=0;j<p.armies.length;j++){selA(j);auto()}selA(0)}
function buyAll(p){const na=p.armies.length;for(let n=0;n<12;n++){let best=-1,bv=.28;
 SHOP.forEach((t,i)=>{if(t.k=='h'||t.nb||!unl(p,t))return;const c=cstS(p,t);if(!afford(p,c))return;const have=p.hand.filter(x=>x.k==t.k).length;if(have>=CAP[t.k]*na+(t.k=='s'?2:0))return;if(t.k=='g'&&G.turn<6)return;
  const cost=Object.values(c).reduce((a,b)=>a+b,0)||1,tb=(NAT[p.nat].tb||{})[t.u]||0;const v=((t.a+tb)+t.d*.8+(t.sg||0)*1.6+(t.vm||0)*.3+(t.inc?2.5:0)+(t.ap?6:0))/cost;
  const left=tot(p)-cost;if(G.turn>=4&&left<3&&!t.ap&&!t.inc)return;if(v>bv){bv=v;best=i}});
 if(best<0)break;buy(best)}}
function garrison(p){const k=p.pos;if(!k||G.own[k]!==G.cur||!G.B[k])return;for(let n=0;n<4;n++){const g=G.gar[k]||[];if(g.length>=slots(k))break;const i=p.hand.findIndex(c=>c.k=='t'&&c.ar<0&&!c.w);if(i<0)break;gAdd(i)}}
const ab=(p,pv)=>{const a=NAT[p.nat].ab;if(p.cd>0)return;if(a.k=='buff'){if(pv)useAb()}else useAb()};
function favorable(p,k,own,jdArmy,D){const Aw=aw(p,p.sel);if(own==null||own===G.cur){const a=pw(p,p.sel,k,G.cur,false,aw(D,jdArmy),0,true),b=pw(D,jdArmy,k,G.P.indexOf(D),true,Aw,0,false);return a.v-b.v}
 const jd=dA(D,k),a=pw(p,p.sel,k,-1,false,jd>=0?aw(D,jd):null,0,true),b=pw(jd>=0?D:null,Math.max(jd,0),k,own,true,Aw,Aw.sg,false);return a.v-b.v}
function act(p,j){selA(j);const k=p.pos;if(!k||!lead(p))return false;const own=G.own[k],W=aw(p,p.sel);
 if(nvOn(k)){if(G.ap>=2&&G.turn>=3){const a=pw(p,p.sel,k,-1,false,null,0,true).v,b=nvDef(k).v;if(a-b>=-1){assaultN();return true}}return false}
 if(own===G.cur&&!G.B[k]){for(const b of['z','k','c','t'])if(G.ap>=1&&afford(p,bc(p,b))){build(b);return true}}
 if(own!=null&&own!==G.cur&&G.ap>=2&&!(G.prot[k]>=G.turn)){const D=G.P[own],f=favorable(p,k,own,0,D);if(f>=-1){ab(p,1);assault();return true}}
 if(G.ap>=2&&G.turn>=3)for(let q=0;q<G.P.length;q++){if(q===G.cur)continue;const D=G.P[q],jd=dA(D,k);if(jd<0)continue;if(own!=null&&own!==G.cur)continue;const f=favorable(p,k,own,jd,D);if(f>=0){ab(p,1);duel(q);return true}}
 if(own==null&&G.disc.has(k)&&G.ap>=1){const t=H[k].t,boost=3+Math.floor(hexOf(G.cur).length/2),pwe=T[t].b+1.5+MB+Math.min(9,Math.floor(G.turn/2)),att=W.a+W.vm;
  if(att+3.5+4>=pwe+boost-1&&att+3.5+(p.cd>0?0:NAT[p.nat].ab.k=='buff'?NAT[p.nat].ab.v:0)>=pwe+boost-3){if(att+3.5<pwe+boost-1)ab(p,1);if(G.ap>=2){conq();return true}}
  if(tot(p)<8&&att+3.5>=pwe-2){raid();return true}}
 const aggr=G.turn>=4&&W.a+W.d>=9;const r=bfs(k,(v,disc)=>{if(nvOn(v)){return (aggr&&G.nv.base!=null)?1:null}if(!disc)return .5;const o=G.own[v];if(o==null)return 0;if(o===G.cur)return null;if(!aggr||G.prot[v]>=G.turn+1)return null;return 2});
 if(r&&G.ap>=1){hx(r.next);return true}return false}
function turn(){const p=G.P[G.cur];
 if(G.phase=='land'||!p.pos){const f=LAND.filter(k=>G.own[k]==null&&!G.P.some(q=>q.pos==k));land(f[Math.floor(Math.random()*f.length)]);return}
 ab(p,0);if(p.armies.length<2)newA();equipAll(p);let g=0;
 while(apLeft()>0&&g++<80&&G.phase=='play'){let did=false;for(let j=0;j<p.armies.length;j++){selA(j);if(G.ap>0&&act(p,j))did=true}if(!did)break}
 buyAll(p);equipAll(p);selA(0);garrison(p);end()}
function game(gi){const perm=PERMS[gi%24];WIN=SIM.W||40;start(4,['A','B','C','D'],perm);MY=null;const R={perm,snap:{},pvp:[],mon:[]};let lastbs=0,lastm=0,guard=0;
 while(G.phase!='over'&&G.turn<=160&&guard++<6000){const t0=G.turn;turn();
  if(G.pvp&&G.pvp.bs>lastbs&&G.pvp.bs>0){lastbs=Math.max(lastbs,G.pvp.bs);R.pvp.push({k:G.pvp.kind,an:G.pvp.na,dn:G.pvp.nd,w:G.pvp.won?1:0,t:G.turn})}
  if(G.last&&G.last.bs&&G.last.bs>lastm&&G.last.la){lastm=G.last.bs;R.mon.push({n:G.last.na,w:G.last.w?1:0})}
  if(G.phase=='play'&&[10,20,30].includes(G.turn)&&!R.snap[G.turn])R.snap[G.turn]=G.P.map((p,i)=>vp(i))}
 const to=G.phase!='over';let win=G.winner;if(to)win=G.P.map((_,i)=>i).reduce((b,i)=>vp(i)>=vp(b)?i:b,0);
 R.turns=G.turn;R.end=to?'timeout':(G.thr&&G.thr.n>=6&&G.thr.i==win?'trono':'punti');R.win=win;R.nvl=G.nv?G.nv.hs.length:-1;R.nvb=G.nv?G.nv.base:-1;R.nvw=G.nv?G.nv.who:-1;R.wn=G.P[win].nat;
 R.P=G.P.map((p,i)=>({nat:p.nat,vp:vp(i),hex:hexOf(i).length,bld:hexOf(i).filter(k=>G.B[k]).length,arm:p.armies.length,rz:p.rz,w:p.w,l:p.l,pen:G.pen[i]||0}));return R}
return{FS,W:40,run:(n,s)=>{const o=[];for(let i=0;i<n;i++)o.push(game(s+i));return o},game}})();
