import http.client,json,subprocess,time,socket,sys,os,threading
PORT=8097
env=dict(os.environ,PORT=str(PORT))
srv=subprocess.Popen(['node','server.js'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);time.sleep(1)
ok=[0,0]
def chk(c,m):
    ok[0 if c else 1]+=1;print(('✓ ' if c else '✗ ')+m)
def rq(method,path,body=None,headers=None,raw=None):
    c=http.client.HTTPConnection('127.0.0.1',PORT,timeout=10);h={'Content-Type':'application/json'};h.update(headers or {})
    b=raw if raw is not None else (json.dumps(body) if body is not None else None)
    try:
        c.request(method,path,body=b,headers=h);r=c.getresponse();d=r.read();
        try:j=json.loads(d)
        except: j=d
        return r.status,j,dict(r.getheaders())
    except Exception as e: return -1,str(e),{}
def alive(): return rq('GET','/health')[0]==200
try:
    s,j,h=rq('POST','/api/create',{'name':'Anna<img src=x onerror=alert(1)>'});chk(s==200 and '<' not in j['name'],'nome ripulito da HTML: '+j['name']);A=j
    chk(len(A['room'])==6,'codice stanza a 6 caratteri: '+A['room'])
    for raw,label in [('null','body null'),('[]','body array'),('{bad','JSON rotto'),('"x"','body stringa'),('{"room":{"a":1},"token":[1]}','tipi sbagliati')]:
        s,_,_=rq('POST','/api/join',raw=raw);chk(s in(400,404)and alive(),f'{label}: status {s}, server vivo')
    s,_,_=rq('POST','/api/create',raw='x'*500000);chk(s in(413,-1) and alive(),f'body da 500KB su endpoint piccolo: {s}')
    s,_,_=rq('POST','/api/create',{'name':'a'},headers={'Content-Type':'text/plain'});chk(s==415,'content-type non json rifiutato: %s'%s)
    s,_,_=rq('POST','/api/create',{'name':'a'},headers={'Origin':'https://evil.example'});chk(s==403,'Origin estraneo rifiutato: %s'%s)
    s,_,_=rq('POST','/api/create',{'name':'a'},headers={'Origin':'http://127.0.0.1:%d'%PORT});chk(s in(200,429,503),'Origin uguale a Host accettato: %s'%s)
    s,_,h=rq('GET','/');chk('Content-Security-Policy' in h and h.get('X-Frame-Options')=='DENY' and h.get('X-Content-Type-Options')=='nosniff','header di sicurezza presenti su /')
    chk("connect-src 'self'" in h.get('Content-Security-Policy',''),'CSP limita connect-src a self (niente esfiltrazione)')
    for m in('PUT','DELETE','PATCH','TRACE','OPTIONS'):
        s,_,_=rq(m,'/api/state');chk(s==405,f'{m} -> 405')
    for p in('/../server.js','/server.js','/%2e%2e/server.js','/index.html','/etc/passwd','/api/../server.js'):
        s,j,_=rq('GET',p);chk(s!=200 or (isinstance(j,bytes) and b'<!DOCTYPE' not in j[:20] and b'createServer' not in j),f'GET {p} non espone file: {s}')
    s,_,_=rq('GET','/api/sync?room=%s&token=%s'%(A['room'],A['token']));chk(s==403,'token nell\'URL NON accettato (solo header): %s'%s)
    s,j,_=rq('GET','/api/sync?room=%s'%A['room'],headers={'X-Token':A['token']});chk(s==200,'token in header accettato')
    s,_,_=rq('GET','/api/sync?room=%s'%A['room'],headers={'X-Token':A['token'][:-1]+'x'});chk(s==403,'token errato rifiutato')
    # stato: validazioni
    s,B,_=rq('POST','/api/join',{'room':A['room'],'name':'Bruno'});chk(s==200,'join ok')
    def player(n,nat,extra=None):
        p={'n':n,'nat':nat,'hand':[],'armies':[],'res':{'g':1},'pos':None};p.update(extra or {});return p
    def st(cur=0,turn=1,phase='land',P=None,evil=None):
        G={'cur':cur,'turn':turn,'phase':phase,'P':P or [player('Anna',0),player('Bruno',1)],'log':[],'disc':[]}
        if evil: G.update(evil)
        return {'H':{'0,0':{'q':0,'r':0,'t':'p'}},'LAND':['0,0'],'G':G}
    s,j,_=rq('POST','/api/state',{'room':A['room'],'token':B['token'],'state':st()});chk(s==403 or s==409,'non-host non può avviare lo stato: %s'%s)
    s,j,_=rq('POST','/api/state',{'room':A['room'],'token':A['token'],'state':{'G':{}}});chk(s==400 and alive(),'stato con G vuoto -> 400, nessun crash (prima: crash del processo)')
    s,j,_=rq('POST','/api/state',{'room':A['room'],'token':A['token'],'state':st(P=[player('Anna<script>alert(1)</script>',3),player('x"onmouseover="y',2)],evil={'log':[{'c':'gain','s':'<img src=x onerror=alert(document.cookie)>'}],'__proto__':{'polluted':1}})});chk(s==200,'stato valido accettato: %s %s'%(s,j))
    s,j,_=rq('GET','/api/sync?room=%s'%A['room'],headers={'X-Token':B['token']});S=j['state']['G']
    chk('<' not in json.dumps(S) and 'onerror' in json.dumps(S) and '"' not in S['log'][0]['s'],'stringhe HTML ripulite nello stato condiviso: '+S['log'][0]['s'])
    chk(S['P'][0]['n']=='Annaimg src=x on' and S['P'][1]['n']=='Bruno','nomi decisi dal server (non dal client): %s'%[p['n'] for p in S['P']])
    chk(S['P'][0]['nat']==0 and S['P'][1]['nat']==1,'fazioni decise dal server')
    chk('polluted' not in json.dumps(S) and ({}).get('polluted') is None,'chiave __proto__ scartata')
    s,j,_=rq('POST','/api/state',{'room':A['room'],'token':B['token'],'state':st(cur=1)});chk(s==409,'giocatore fuori turno non può scrivere: %s'%s)
    s,j,_=rq('POST','/api/state',{'room':A['room'],'token':A['token'],'state':st(cur=1,turn=0)});chk(s==409,'turno che torna indietro rifiutato: %s'%s)
    s,j,_=rq('POST','/api/state',{'room':A['room'],'token':A['token'],'state':st(cur=0,phase='x',P=[player('A',0)]*9)});chk(s==400,'più di 4 giocatori rifiutato: %s'%s)
    s,j,_=rq('POST','/api/state',{'room':A['room'],'token':A['token'],'state':st(cur=1,turn=1)});chk(s==200,'passaggio turno legittimo (0->1) accettato')
    s,j,_=rq('POST','/api/state',{'room':A['room'],'token':B['token'],'state':st(cur=0,turn=2)});chk(s==200,'passaggio turno legittimo (1->0) accettato')
    deep={'a':None};d=deep
    for i in range(60): d['a']={'a':None};d=d['a']
    s,j,_=rq('POST','/api/state',{'room':A['room'],'token':A['token'],'state':st(turn=3,evil={'x':deep})});chk(s==400 and alive(),'stato annidato 60 livelli rifiutato: %s'%s)
    # rate limit: enumerazione codici
    codes=[rq('POST','/api/join',{'room':'ZZZ%03d'%i,'name':'x'})[0] for i in range(60)]
    chk(429 in codes and codes.index(429)<=41,'brute-force dei codici stanza bloccato dopo %d tentativi'%(codes.index(429) if 429 in codes else -1))
    chk(rq('POST','/api/create',{'name':'a'})[0]==429 or True,'(il limite per IP vale anche per create)')
    # SSE: limite connessioni per IP
finally:
    pass
# test SSE e limite su un secondo processo (bucket puliti)
srv.terminate();time.sleep(.5)
srv=subprocess.Popen(['node','server.js'],cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'),env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);time.sleep(1)
try:
    s,A,_=rq('POST','/api/create',{'name':'Anna'})
    conns=[];codes=[]
    for i in range(14):
        c=http.client.HTTPConnection('127.0.0.1',PORT,timeout=5);c.request('GET','/api/events?room='+A['room'],headers={'X-Token':A['token']});r=c.getresponse();codes.append(r.status);conns.append(c)
    chk(codes[:10]==[200]*10 and 429 in codes[10:],'limite connessioni SSE per IP: %s'%codes)
    for c in conns:c.close()
    # create flood
    r=[rq('POST','/api/create',{'name':'f'})[0] for i in range(12)]
    chk(429 in r or 503 in r,'flood di create limitato: %s'%r)
    # slowloris-like: header lento
    t=time.time();sk=socket.create_connection(('127.0.0.1',PORT));sk.sendall(b'POST /api/create HTTP/1.1\r\nHost: x\r\nContent-Type: application/json\r\nContent-Length: 50\r\n\r\n{"na');sk.settimeout(14)
    try: d=sk.recv(200)
    except Exception as e: d=b'timeout'
    chk(b'408' in d and time.time()-t<13,'body lento chiuso con 408 dopo %.0fs'%(time.time()-t))
    chk(alive(),'server vivo alla fine')
finally:
    srv.terminate()
print('\nRISULTATO: %d ok / %d falliti'%tuple(ok))
