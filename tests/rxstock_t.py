# 💊 나간 약 받아서 약장 앱 재고에서 빼기(sb-recv.ps1 /rx/used): 가짜 약장 앱 DB(Firebase 흉내)로 — 꺼짐·시험 모드·실제 차감(기한 빠른 로트부터)·소수 알 모으기·중복 방지·연결 안 된 이름·낱개 아닌 약·재고 부족
#   + 빼는 도중 끊겨도 두 번 안 빠짐(한꺼번에 쓰기·대답만 못 받은 경우·껐다 켠 뒤) · 고쳐서 다시 뽑은 처방은 늘어난 만큼만 · EA 뜻 확인
import re,subprocess,time,json,os,sys,shutil,base64,tempfile,threading,urllib.request,urllib.error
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
D=fresh();REQS=[];MK=[];FAIL={'patch':'','n':0,'get':0}   # patch: before=안 들어가고 실패, after=들어갔는데 대답만 못 받음 · get: 기록 확인도 몇 번 실패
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
        if p=='/expiry/%s.json'%ROOM: return []   # 병원 칸 전체 = 여러 칸 한 번에 쓰기
        return p[len(pre):-5].split('/') if p.startswith(pre) and p.endswith('.json') else None
    def do_GET(self):
        q=self._path();REQS.append(('GET',self.path))
        if q is None: return self._j({},404)
        if q and q[0]=='logs' and FAIL['get']>0: FAIL['get']-=1;return self._j({'error':'x'},500)
        o=D
        for k in q: o=o.get(k) if isinstance(o,dict) else None
        self._j(o)
    def _multi(self,body):   # '경로/경로':값 을 모두 한 번에
        MK.extend(body)
        for k,v in body.items():
            q=k.split('/');o=D
            if v is None:
                for x in q[:-1]: o=o.get(x) if isinstance(o,dict) else None
                if isinstance(o,dict): o.pop(q[-1],None)
                continue
            for x in q[:-1]: o=o.setdefault(x,{})
            self._apply(o,{q[-1]:v})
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
        if q is None: return self._j({},404)
        if q==[]:
            f=FAIL['patch'] if FAIL['n']>0 else ''
            if f: FAIL['n']-=1
            if f!='before': self._multi(body)
            return self._j({'error':'x'},500) if f else self._j(body)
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
def run(port,cfg,fn,ad=None):
    ad=ad or tempfile.mkdtemp();d=os.path.join(ad,'songpabaro-lab');os.makedirs(d,exist_ok=True)
    if cfg is not None: open(os.path.join(d,'rxstock.json'),'w',encoding='utf-8').write(json.dumps(cfg))
    env=dict(os.environ,APPDATA=ad);U='http://127.0.0.1:%d'%port
    pr=subprocess.Popen([pw,'-NoProfile','-File','lab/sb-recv.ps1','-Prefix',U+'/','-Origin','https://songpabaro-care.github.io','-MaxSec','60','-NoUpdate','-TestHome','/tmp/sbhome3','-TestAuth','-StkDb',FB,'-StkAuth',FB,'-RxKey','rk'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env=env)
    for _ in range(80):
        try: urllib.request.urlopen(U+'/ping',timeout=1);break
        except Exception: time.sleep(0.5)
    def used(k,items,tok=TOK):
        hd={'Content-Type':'application/json'}
        if tok: hd['X-SB-Token']=tok
        r=urllib.request.Request(U+'/rx/used',data=json.dumps({'k':k,'items':items}).encode(),method='POST',headers=hd)
        try: x=urllib.request.urlopen(r,timeout=30);return x.status,json.loads(x.read())
        except urllib.error.HTTPError as e: return e.code,{}
    def post_rx(o):
        r=urllib.request.Request(U+'/rx',data=json.dumps(o).encode(),method='POST',headers={'Content-Type':'application/json','X-SB-Key':'rk'});return urllib.request.urlopen(r,timeout=10).status
    used.rx=post_rx
    try: fn(used,d)
    finally:
        pr.terminate()
        try: pr.wait(timeout=10)
        except Exception: pr.kill()
    return ad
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
    lg=[x for x in D['logs'].values() if x.get('rxU')==10000];check('모자란 기록: 뺀 양 100알 · 실제로 바뀐 양 12.39알 · 못 뺀 알 88개, 두 로트가 한 묶음',len(lg)==1 and lg[0].get('rxE')==1200+99-60 and lg[0].get('rxS')==88 and len([x for x in D['logs'].values() if x['grp']==lg[0]['grp']])==2)
    check('모자란 약 이름을 알려 줘요',j.get('shortN')==['팔렉신캡슐 500'])
    s,j=used('k9',[CEPH(0)]);check('0알은 건너뛰어요',j.get('skip')==1)
    check('케어 노트가 아닌 약장 앱 DB에만 써요',all('/expiry/%s/'%ROOM in r[1] or r[1].startswith('/expiry/%s.json'%ROOM) or 'signUp' in r[1] or 'token' in r[1] for r in REQS))
    check('한 번에 쓰는 칸은 재고 수·모아 둔 알·새 이름 알림·처방 기록뿐',bool(MK) and all(re.match(r'core/lots/\w+/qty$|core/products/\w+/rxAcc$|core/rxunk/[^/]+/[nt]$|logs/gR\w+(/[td])?$',k) for k in MK))
run(18463,{'room':ROOM,'dry':False},t_real)
# 4) 올림 모드
D.clear();D.update(fresh())
def t_up(used,d):
    s,j=used('u1',[CEPH(2.1)]);check('올림 모드: 2.1알 → 3알',D['core']['lots']['l2']['qty']==2)
run(18464,{'room':ROOM,'dry':False,'round':'up'},t_up)
# 5) 빼는 도중 끊김: 한 처방은 모두 빠지거나 하나도 안 빠져요
def two():
    D.clear();D.update(fresh());D['core']['products']['pE']={'name':'가바펜틴 100','pill':True,'per':100,'rxAcc':0,'rx':{'Gabapentin 100mg':1,'Neurontin 100mg':1}}
    D['core']['lots']={'a1':{'pid':'pA','qty':100,'exp':'2099-01-01'},'e1':{'pid':'pE','qty':100,'exp':'2099-01-01'}};REQS.clear();FAIL.update(patch='',n=0,get=0)
GABA=lambda ea:{'n':'Gabapentin 100mg','ea':ea}
Q=lambda i:D['core']['lots'][i]['qty']
two()
def t_cut(used,d):
    FAIL.update(patch='before',n=2);b=json.dumps(D,sort_keys=True);s,j=used('x1:100',[CEPH(7),GABA(3)])
    check('보내는 중 끊기면 실패로 답하고 하나도 안 빠져요',s==502 and json.dumps(D,sort_keys=True)==b)
    s,j=used('x1:100',[CEPH(7),GABA(3)]);check('다시 누르면 딱 한 번만 빠져요(앞쪽 약도 두 번 안 빠짐)',s==200 and j.get('n')==2 and Q('a1')==93 and Q('e1')==97)
    FAIL.update(patch='before',n=1);s,j=used('x2:101',[CEPH(1)]);check('한 번 끊긴 건 스스로 다시 보내요',s==200 and Q('a1')==92)
    FAIL.update(patch='after',n=1);s,j=used('x3:102',[CEPH(2),GABA(2)]);check('들어갔는데 대답만 못 받으면 확인하고 다시 안 보내요',s==200 and Q('a1')==90 and Q('e1')==95)
    FAIL.update(patch='after',n=1,get=1);s,j=used('x4:103',[CEPH(7),GABA(5)]);check('확인도 못 하면 실패로 답해요(실제로는 빠져 있음)',s==502 and Q('a1')==83 and Q('e1')==90)
    s,j=used('x4:103',[CEPH(7),GABA(5)]);check('  다시 누르면 이미 빠진 걸 알고 두 번 안 빼요',s==200 and j.get('dup')==1 and Q('a1')==83 and Q('e1')==90)
    s,j=used('y4:103',[CEPH(14),GABA(5)]);check('  그 처방을 고친 것도 늘어난 만큼만',s==200 and j.get('less')==1 and j.get('same')==1 and Q('a1')==76 and Q('e1')==90)
    FAIL.update(patch='after',n=1,get=1);s,j=used('x5:104',[CEPH(6)]);check('끊긴 채로 프로그램이 꺼져도',s==502 and Q('a1')==70)
ad=run(18465,{'room':ROOM},t_cut)
def t_re(used,d):
    s,j=used('x5:104',[CEPH(6)]);check('  껐다 켠 뒤 다시 눌러도 두 번 안 빼요',s==200 and j.get('dup')==1 and Q('a1')==70)
    check('여러 칸을 한 번에 써요(약마다 따로 안 씀)',not [r for r in REQS if r[0]!='GET' and '/expiry/' in r[1] and '/expiry/%s.json'%ROOM not in r[1]])
run(18466,{'room':ROOM},t_re,ad)
# 6) 고쳐서 다시 뽑은 처방: 같은 환축 번호 · 3시간 안 → 늘어난 만큼만
two()
def t_fix(used,d):
    s,j=used('c1:200',[CEPH(7)]);check('처음 처방 7알',Q('a1')==93 and j.get('less')==0 and j.get('same')==0)
    s,j=used('c2:200',[CEPH(14)]);check('14알로 고친 처방: 늘어난 7알만(예전엔 14알이 또 빠져 21알)',Q('a1')==86 and j.get('less')==1 and j.get('n')==1)
    lg=sorted(D['logs'].values(),key=lambda x:x['t'])[-1];check('  기록에는 이번에 뺀 7알',lg['d']==-7 and lg['rxU']==700)
    s,j=used('c1:200',[CEPH(7)]);check('  옛 처방을 또 눌러도 안 빠져요',Q('a1')==86 and j.get('dup')==1)
    s,j=used('c3:200',[CEPH(14)]);check('같은 내용을 다시 뽑은 처방: 더 안 빼요',Q('a1')==86 and j.get('same')==1 and j.get('n')==0)
    s,j=used('c4:200',[CEPH(5),GABA(2)]);check('줄인 약은 그대로 두고 새로 넣은 약만 빼요(도로 넣지 않음)',Q('a1')==86 and Q('e1')==98 and j.get('same')==1 and j.get('n')==1)
    s,j=used('c5:201',[CEPH(3)]);check('다른 환축은 전부 빼요',Q('a1')==83 and j.get('less')==0)
    s,j=used('c6:200',[CEPH(1.5),{'n':'Cephalexin 500mg','ea':14.5}]);check('같은 약이 두 줄이면 합쳐서(16알 → 2알만 더)',Q('a1')==81)
    s,j=used('c7',[CEPH(4)]);s2,j2=used('c8',[CEPH(4)]);check('환축 번호가 없으면 견주지 않고 전부 빼요',Q('a1')==73)
    f=os.path.join(d,'rx-given.json');g=json.load(open(f,encoding='utf-8-sig'));check('지은 기록은 번호와 약·알 수만(이름 없음)',set(g)=={'200','201'} and set(g['200'])=={'t','u'})
    g['200']['t']-=3*3600*1000+5000;json.dump(g,open(f,'w',encoding='utf-8'));s,j=used('c9:200',[CEPH(10)]);check('3시간이 지난 뒤에는 새 처방으로 보고 전부 빼요',Q('a1')==63 and j.get('less')==0)
    s,j=used('d1:300',[GABA(1.6),{'n':'Neurontin 100mg','ea':1.6}]);check('처방 이름 두 개가 한 약에 붙어 있어도 소수 알이 이어져요(1.6+1.6=3.2 → 3알, 0.2 남음)',Q('e1')==95 and D['core']['products']['pE']['rxAcc']==20)
run(18467,{'room':ROOM},t_fix)
two()
def t_nofix(used,d):
    used('c1:200',[CEPH(7)]);s,j=used('c2:200',[CEPH(14)]);check('fix:0 이면 처방마다 전부 빼요',Q('a1')==79)
run(18468,{'room':ROOM,'fix':0},t_nofix)
# 7) 재고가 0일 때도 기록이 남아 취소할 수 있어요
two();D['core']['lots']={}
def t_zero(used,d):
    s,j=used('z1:1',[CEPH(3)]);lg=list(D['logs'].values());check('재고가 하나도 없어도 기록은 남겨요',j.get('short')==1 and len(lg)==1 and lg[0]['lid']=='' and lg[0]['d']==0 and lg[0]['rxS']==3 and lg[0]['rxE']==99 and D['core']['products']['pA']['rxAcc']==99)
run(18469,{'room':ROOM},t_zero)
# 8) 시험 모드: 고친 처방·EA 뜻 확인이 로그에만
two()
def t_dry2(used,d):
    b=json.dumps(D,sort_keys=True);it=lambda n,q,ea,dy=2,tt=14:{'n':n,'u':'mg/kg','q':q,'qt':1,'ea':ea,'dy':dy,'tt':tt,'rt':'PO'}
    used.rx({'id':'e1','no':'7','bw':5,'days':7,'items':[it('Cephalexin 500mg',20,2.8),it('Gabapentin 100mg',10,0.5),it('Famotidine 20mg',.5,3.5),it('Mystery',1,3)]})
    s,j=used('e1:7',[CEPH(2.8)]);used('e2:7',[CEPH(5)])
    lg=open(os.path.join(d,'recv-log.txt'),encoding='utf-8-sig').read()
    check('EA 뜻 확인: 전체 1줄 · 1회분 1줄 · 모름 2줄','이번 처방 전체 알 수 1줄 · 하루치 0줄 · 1회분 1줄 · 모름 2줄' in lg)
    check('시험 로그에도 늘어난 만큼만','아까 지은 2.8알 빼고 2.2알만' in lg)
    check('한꺼번에 쓰기를 받아 주는지 한 번 확인',lg.count('한꺼번에 빼기 확인')==1)
    check('시험 모드에선 아무것도 안 바뀌어요',json.dumps(D,sort_keys=True)==b and not os.path.exists(os.path.join(d,'rx-given.json')))
run(18470,{'room':ROOM,'dry':True},t_dry2)
print('ALL OK' if ok else 'SOME FAIL');sys.exit(0 if ok else 1)
