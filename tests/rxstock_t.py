# 💊 나간 약 받아서 약장 앱 재고에서 빼기(sb-recv.ps1 /rx/used): 가짜 약장 앱 DB(Firebase 흉내)로 — 꺼짐·시험 모드·실제 차감(기한 빠른 로트부터)·소수 알 모으기·중복 방지·연결 안 된 이름·낱개 아닌 약·재고 부족
import subprocess,time,json,os,sys,shutil,base64,tempfile,threading,urllib.request,urllib.error
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
pw='/tmp/pwsh7/pwsh' if os.path.exists('/tmp/pwsh7/pwsh') else shutil.which('pwsh')
ok=True
def check(n,c):
    global ok
    print(('PASS ' if c else 'FAIL ')+n)
    if not c: ok=False
if not pw: print('SKIP pwsh 없음'); sys.exit(0)
ROOM='testroom'
def fresh():
    return {'core':{'products':{'pA':{'name':'팔렉신캡슐 500','pill':True,'per':20,'rxAcc':0,'rx':{'Cephalexin 500mg':1}},
                        'pB':{'name':'상자 단위 약','rx':{'Famotidine 20mg':1}},
                        'pC':{'name':'연결 없는 약'}},
            'lots':{'l1':{'pid':'pA','qty':10,'exp':'2099-01-01'},'l2':{'pid':'pA','qty':5,'exp':'2098-01-01'},'l3':{'pid':'pA','qty':50,'exp':'2001-01-01'},'lb':{'pid':'pB','qty':3,'exp':'2099-01-01'}},
            'rxunk':{}},'logs':{}}
D=fresh();REQS=[]
class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def _j(self,o,code=200):
        b=json.dumps(o).encode();self.send_response(code);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def _body(self):
        n=int(self.headers.get('Content-Length') or 0);return self.rfile.read(n) if n else b''
    def do_POST(self):
        b=self._body();REQS.append(('POST',self.path))
        if 'signUp' in self.path: return self._j({'localId':'U1','idToken':'TOK','refreshToken':'RT','expiresIn':'3600'})
        if 'v1/token' in self.path: return self._j({'user_id':'U1','id_token':'TOK','refresh_token':'RT','expires_in':'3600'})
        self._j({},404)
    def _path(self):
        from urllib.parse import unquote
        p=unquote(self.path.split('?')[0])
        pre='/expiry/%s/'%ROOM
        return p[len(pre):-5].split('/') if p.startswith(pre) and p.endswith('.json') else None
    def do_GET(self):
        q=self._path();REQS.append(('GET',self.path))
        if not q: return self._j({},404)
        o=D
        for k in q: o=o.get(k) if isinstance(o,dict) else None
        self._j(o)
    def _apply(self,tgt,body):
        for k,v in body.items():
            if isinstance(v,dict) and '.sv' in v:
                sv=v['.sv']
                if isinstance(sv,dict) and 'increment' in sv: tgt[k]=(tgt.get(k) or 0)+sv['increment']
                else: tgt[k]=int(time.time()*1000)
            elif isinstance(v,dict) and isinstance(tgt.get(k),dict): self._apply(tgt[k],v)
            else: tgt[k]=v
    def do_PATCH(self):
        q=self._path();body=json.loads(self._body() or b'{}');REQS.append(('PATCH',self.path))
        if not q: return self._j({},404)
        o=D
        for k in q[:-1]: o=o.setdefault(k,{})
        t=o.setdefault(q[-1],{});self._apply(t,body);self._j(t)
    def do_PUT(self):
        q=self._path();body=json.loads(self._body() or b'{}');REQS.append(('PUT',self.path))
        if not q: return self._j({},404)
        o=D
        for k in q[:-1]: o=o.setdefault(k,{})
        o[q[-1]]=body;self._j(body)
srv=ThreadingHTTPServer(('127.0.0.1',18460),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
FB='http://127.0.0.1:18460'
def jwt(uid):
    e=lambda d:base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip('=')
    return e({'alg':'none'})+'.'+e({'user_id':uid})+'.'+'x'*60+'TESTOK'
TOK=jwt('UID1234567890')
def run(port,cfg,fn):
    ad=tempfile.mkdtemp();d=os.path.join(ad,'songpabaro-lab');os.makedirs(d)
    if cfg is not None: open(os.path.join(d,'rxstock.json'),'w',encoding='utf-8').write(json.dumps(cfg))
    env=dict(os.environ,APPDATA=ad);U='http://127.0.0.1:%d'%port
    pr=subprocess.Popen([pw,'-NoProfile','-File','lab/sb-recv.ps1','-Prefix',U+'/','-Origin','https://songpabaro-care.github.io','-MaxSec','60','-NoUpdate','-TestHome','/tmp/sbhome3','-TestAuth','-StkDb',FB,'-StkAuth',FB],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env=env)
    for _ in range(80):
        try: urllib.request.urlopen(U+'/ping',timeout=1);break
        except Exception: time.sleep(0.5)
    def used(k,items,tok=TOK):
        hd={'Content-Type':'application/json'}
        if tok: hd['X-SB-Token']=tok
        r=urllib.request.Request(U+'/rx/used',data=json.dumps({'k':k,'items':items}).encode(),method='POST',headers=hd)
        try: x=urllib.request.urlopen(r,timeout=30);return x.status,json.loads(x.read())
        except urllib.error.HTTPError as e: return e.code,{}
    try: fn(used,d)
    finally:
        pr.terminate()
        try: pr.wait(timeout=10)
        except Exception: pr.kill()
CEPH=lambda ea:{'n':'Cephalexin 500mg','ea':ea}
# 1) 설정 파일이 없으면 꺼짐: 아무것도 안 건드려요
def t_off(used,d):
    s,j=used('k0',[CEPH(2)]);check('설정 없으면 꺼져 있다고 답해요(off)',s==200 and j.get('off')==1)
    check('꺼져 있으면 약장 앱 DB를 건드리지 않아요',not [r for r in REQS if r[0]!='GET' and '/expiry/' in r[1]] and D['core']['lots']['l2']['qty']==5)
    s,j=used('k0',[CEPH(2)],tok=None);check('승인 안 된 기기는 401',s==401)
run(18461,None,t_off)
# 2) 시험 모드: 로그에만 · DB 그대로 · 소수 알 저장 안 함
def t_dry(used,d):
    before=json.dumps(D,sort_keys=True)
    s,j=used('k1',[CEPH(2.6),{'n':'Mystery 5mg','ea':1}]);check('시험 모드 응답(dry)',s==200 and j.get('dry')==1 and j.get('unk')==1)
    check('시험 모드에선 재고·기록·알림 아무것도 안 바뀌어요',json.dumps(D,sort_keys=True)==before)
    check('시험 모드에선 모아 둔 값(rxAcc)도 안 바뀌어요',D['core']['products']['pA']['rxAcc']==0)
    s,j=used('k1',[CEPH(2.6)]);check('시험 모드는 같은 처방을 또 보내도 다시 시험(중복 방지 안 걸림)',s==200 and j.get('dry')==1 and not j.get('dup'))
run(18462,{'room':ROOM,'dry':True},t_dry)
# 3) 실제 차감
def t_real(used,d):
    s,j=used('k2',[CEPH(2.6)])
    check('2.6알 → 모아 두기: 2알 빼요(기한 빠른 로트 l2부터)',s==200 and j.get('n')==1 and D['core']['lots']['l2']['qty']==3 and D['core']['lots']['l1']['qty']==10)
    check('만료된 로트는 안 건드려요',D['core']['lots']['l3']['qty']==50)
    lg=list(D['logs'].values())
    check('기록에 "처방 자동"으로 남아요(취소 가능한 모양)',len(lg)==1 and lg[0]['by']=='처방 자동' and lg[0]['type']=='open' and lg[0]['d']==-2 and lg[0]['pid']=='pA' and lg[0]['lid']=='l2' and lg[0]['from']==5 and lg[0]['to']==3)
    check('남은 0.6알은 약 칸에 100배 정수(rxAcc=60)로 모아 둬요',D['core']['products']['pA']['rxAcc']==60 and lg[0].get('rxU')==260)
    s,j=used('k2',[CEPH(2.6)]);check('같은 처방(k)은 두 번 안 빼요',s==200 and j.get('dup')==1 and D['core']['lots']['l2']['qty']==3)
    s,j=used('k3',[CEPH(0.5)]);check('0.6+0.5=1.1 → 1알 빼요',D['core']['lots']['l2']['qty']==2)
    check('0.6+0.5=1.1 → rxAcc 10',D['core']['products']['pA']['rxAcc']==10)
    s,j=used('k4',[CEPH(0.5)]);lg=sorted(D['logs'].values(),key=lambda x:x['t']);check('0.1+0.5=0.6 → 안 빼고 모아 둬요(rxAcc 60) · 취소할 수 있게 d:0 기록(rxU 50)이 남아요',D['core']['lots']['l2']['qty']==2 and D['core']['products']['pA']['rxAcc']==60 and len(lg)==3 and lg[-1]['d']==0 and lg[-1]['rxU']==50 and lg[-1]['lid']=='l2')
    s,j=used('k5',[{'n':'Mystery 5mg','ea':1}]);check('연결 안 된 이름은 새 처방 약 알림(rxunk)으로',j.get('unk')==1 and D['core']['rxunk'].get('Mystery 5mg',{}).get('n')==1)
    s,j=used('k6',[{'n':'Mystery 5mg','ea':1}]);check('같은 이름이 또 오면 횟수만 늘어요',D['core']['rxunk']['Mystery 5mg']['n']==2)
    s,j=used('k7',[{'n':'Famotidine 20mg','ea':2}]);check('알 단위로 안 세는(상자 단위) 약은 안 빼요',j.get('skip')==1 and D['core']['lots']['lb']['qty']==3)
    s,j=used('k8',[CEPH(100)]);check('(rxAcc 상한 99) 재고가 모자라면 있는 만큼만(l2 2 + l1 10 = 12) 빼고 알려요',j.get('short')==1 and D['core']['lots']['l2']['qty']==0 and D['core']['lots']['l1']['qty']==0 and D['core']['lots']['l3']['qty']==50 and D['core']['products']['pA']['rxAcc']==99)
    s,j=used('k9',[CEPH(0)]);check('0알은 건너뛰어요',j.get('skip')==1)
    check('케어 노트가 아닌 약장 앱 DB에만 써요',all('/expiry/%s/'%ROOM in r[1] or 'signUp' in r[1] or 'token' in r[1] for r in REQS))
run(18463,{'room':ROOM,'dry':False},t_real)
# 4) 올림 모드
D.clear();D.update(fresh())
def t_up(used,d):
    s,j=used('u1',[CEPH(2.1)]);check('올림 모드: 2.1알 → 3알',D['core']['lots']['l2']['qty']==2)
run(18464,{'room':ROOM,'dry':False,'round':'up'},t_up)
print('ALL OK' if ok else 'SOME FAIL');sys.exit(0 if ok else 1)
