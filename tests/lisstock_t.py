# 🧪 검사 결과가 오면 재고 앱에서 시약·키트 빼기(lis/sb-lis.ps1 의 Stk-*): 장비 원문 흉내 + 가짜 재고 앱 DB로
#    꺼짐·시험 모드·항목마다 1(계산값 제외, Na·K·Cl 한 장)·동물번호 없는 결과·같은 원문 두 번·i-Smart 카트리지 번호·CBC·AniKo·새 키트 알림·인터넷 끊김
# 실행: 저장소 폴더에서 python3 tests/lisstock_t.py  (pwsh 필요, 없으면 건너뜀) · 원문의 번호·값은 모두 지어낸 것
import subprocess,time,json,os,sys,shutil,tempfile,threading
from urllib.parse import unquote
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
pw='/tmp/pwsh7/pwsh' if os.path.exists('/tmp/pwsh7/pwsh') else shutil.which('pwsh')
ok=True
def check(n,c,x=''):
    global ok
    print(('PASS ' if c else 'FAIL ')+n+('' if c else '  ← '+str(x)[:900]))
    if not c: ok=False
if not pw: print('SKIP pwsh 없음'); sys.exit(0)
ROOM='testroom';NOW=lambda:int(time.time()*1000)
def fresh():
    return {'core':{'products':{
        'kB':{'name':'BUN 슬라이드','kit':True,'per':24,'lis':{'NX700|BUN-PS':1}},
        'kN':{'name':'전해질 슬라이드','kit':True,'per':24,'lis':{'NX700|Na-PS':1}},
        'kT':{'name':'T4 키트','kit':True,'per':10,'lis':{'AU10V|v-T4':1}},
        'kG':{'name':'혈액가스 카트리지','kit':True,'per':100,'packDays':21,'openAt':NOW()-10*86400000,'openLot':'LOTA-1','lis':{'ISMART|run':1}},
        'kC':{'name':'CBC 시약','kit':True,'per':100,'lis':{'BC2800|run':1}},
        'kP':{'name':'고양이 NT-proBNP','kit':True,'per':10,'lis':{'ANIKO|feline_fNT-proBNP':1}}},
      'lots':{'b1':{'pid':'kB','qty':1,'exp':'2098-01-01'},'b2':{'pid':'kB','qty':10,'exp':'2099-01-01'},'b0':{'pid':'kB','qty':9,'exp':'2001-01-01'},
        'n1':{'pid':'kN','qty':5,'exp':'2099-01-01'},'t1':{'pid':'kT','qty':3,'exp':'2099-01-01'},'g1':{'pid':'kG','qty':268,'exp':'2099-01-01'},'c1':{'pid':'kC','qty':50,'exp':'2099-01-01'},'p1':{'pid':'kP','qty':2,'exp':'2099-01-01'}}},'logs':{}}
D=fresh();REQS=[];FAIL={'n':0,'path':''}
class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def _j(self,o,code=200):
        b=json.dumps(o).encode();self.send_response(code);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def _body(self):
        n=int(self.headers.get('Content-Length') or 0);return self.rfile.read(n) if n else b''
    def _path(self):
        p=unquote(self.path.split('?')[0]);pre='/expiry/%s/'%ROOM
        return p[len(pre):-5].split('/') if p.startswith(pre) and p.endswith('.json') else None
    def _no(self,q):
        if FAIL['n']>0 and FAIL['path'] in '/'.join(q): FAIL['n']-=1;self._j({'error':'down'},500);return True
    def do_GET(self):
        q=self._path();REQS.append(('GET','/'.join(q or [])))
        if not q: return self._j({},404)
        if self._no(q): return
        o=D
        for k in q: o=o.get(k) if isinstance(o,dict) else None
        self._j(o)
    def do_PATCH(self):
        q=self._path();body=json.loads(self._body() or b'{}');REQS.append(('PATCH','/'.join(q or []),body))
        if not q: return self._j({},404)
        if self._no(q): return
        o=D
        for k in q: o=o.setdefault(k,{})
        for k,v in body.items():
            if isinstance(v,dict) and '.sv' in v: sv=v['.sv'];o[k]=(o.get(k) or 0)+sv['increment'] if isinstance(sv,dict) else NOW()
            elif v is None: o.pop(k,None)
            else: o[k]=v
        self._j(body)
    def do_PUT(self):
        q=self._path();body=json.loads(self._body() or b'{}');REQS.append(('PUT','/'.join(q or [])))
        if not q: return self._j({},404)
        if self._no(q): return
        o=D
        for k in q[:-1]: o=o.setdefault(k,{})
        o[q[-1]]=body;self._j(body)
srv=ThreadingHTTPServer(('127.0.0.1',18470),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
# 프로그램 전체를 켜지 않고 재고 부분의 함수·값만 뽑아서 돌려요(LIS 창·케어 노트에는 안 닿아요)
HARN='''param([string]$Src,[string]$WorkDir,[string]$Fake,[string]$Txt,[int]$Ticks=3,[int]$Wait=0)
$ErrorActionPreference='Stop'
$DIR=$WorkDir;$LOGF=Join-Path $DIR 'log.txt';$Diag=$false
$ast=[System.Management.Automation.Language.Parser]::ParseFile($Src,[ref]$null,[ref]$null)
foreach($f in $ast.FindAll({param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst]},$false)){ if($f.Name -in @('Log','NowMs','UnitKey','ErrTxt','Parse-LogText') -or $f.Name -like 'Stk-*'){ . ([scriptblock]::Create($f.Extent.Text)) } }
foreach($s in $ast.EndBlock.Statements){ if($s -is [System.Management.Automation.Language.AssignmentStatementAst] -and $s.Left.Extent.Text -match '^\\$(script:)?(STK|LUNIT|IDRX|LRX)'){ . ([scriptblock]::Create($s.Extent.Text)) } }
$STKDB=$Fake
function Stk-Tok { return 'TOK' }
function Lab-Feed { }
if($Txt){ [void]@(Parse-LogText 'p1' ([IO.File]::ReadAllText($Txt,[Text.Encoding]::UTF8))) }
for($i=0;$i -lt $Ticks;$i++){ Stk-Drain; if($Wait){ Start-Sleep -Seconds $Wait } }
'''
W=tempfile.mkdtemp();open(W+'/h.ps1','w',encoding='utf-8-sig').write(HARN)
def newdir(cfg):
    d=tempfile.mkdtemp()
    if cfg is not None: open(d+'/stock.json','w',encoding='utf-8').write(json.dumps(cfg))
    return d
def feed(d,recs,ticks=3,wait=0):
    """recs: (기계 이름, 원문) 목록 → LIS 기록 파일 모양(기계 이름 줄 + 16진수 줄)으로 만들어 한 번 돌리고 log.txt 에 새로 생긴 글을 돌려줘요"""
    t=''.join('[2026-12-24 09:00:00] [%s]\r\n[2026-12-24 09:00:00] [ %s ]\r\n'%(u,' '.join('%02X'%b for b in x.encode('ascii'))) for u,x in recs)
    open(d+'/in.txt','w',encoding='utf-8',newline='').write(t);L=d+'/log.txt';n0=len(open(L,encoding='utf-8-sig').read()) if os.path.exists(L) else 0
    r=subprocess.run([pw,'-NoProfile','-File',W+'/h.ps1','-Src',os.path.abspath('lis/sb-lis.ps1'),'-WorkDir',d,'-Fake','http://127.0.0.1:18470','-Txt',d+'/in.txt' if recs else '','-Ticks',str(ticks),'-Wait',str(wait)],capture_output=True,text=True,timeout=120)
    if r.returncode or r.stderr.strip(): check('프로그램이 오류 없이 끝나요',False,r.stderr or r.stdout)
    return open(L,encoding='utf-8-sig').read()[n0:] if os.path.exists(L) else ''
def reset(): D.clear();D.update(fresh());REQS.clear();FAIL.update(n=0,path='')
Q=lambda k:D['core']['lots'][k]['qty']
NX='FDC_NX700';AU='FDC IMMUNO AU10V';IS='I-Smart300Vet';BC='BC-2800VET';AN='TTAniKoReader'
def nx(items,no='1234',tm='09:10',unit=NX):
    head='R,NORMAL ,2026-12-24,%s,%-13s,%-13s,             ,17,9,123,03,%02d,'%(tm,no,no,len(items))
    return unit,('\x02' if unit==NX else '')+head+','.join('%-8s,%s,%-8s mg/dl ,01,1.0  ,9.0  ,           '%(n,'=',v) for n,v in items)+',\x03'
def ism(cart,tm,no='1234'):
    return [(IS,'\x021H|\\^&|||i-Smart 300 VET^G12345^-^2.2.1||||||||LIS2-A2|%s\r\x03B9\r\n'%tm),(IS,'\x022P|1||%s||^|||||||||||||||||||||||||||||\r\x0389\r\n'%no),(IS,'\x023O|1||%s||||||||||||Canine|||||||||||||||\r\x03C7\r\n'%cart),(IS,'\x024R|1|^^^pH^M|7.4|| 7.3^7.5^Ref. Range|^N^||F|||||%s\r\x0375\r\n'%tm),(IS,'\x025L|1|N\r\x03F8\r\n')]
cbc=lambda n,star=False:(BC,'\x02A'+'%08d'%n+('123456789012'+'*'*25 if star else '1'*37)+'5'*2400+'\x03')
ani=lambda sp,it,tm='20:15:29':(AN,'\x02,123,20261224 %s,%s,%s,<=50,pmol/L,,,,,Normal,,,\x03'%(tm,sp,it))
# 1) 설정 파일이 없으면 아무것도 안 해요
d=newdir(None);feed(d,[nx([('BUN-PS','20')])]);check('stock.json 이 없으면 재고 앱을 건드리지 않아요',not REQS,REQS)
# 2) 시험 모드: 기록만 남기고 안 빼요
reset();d=newdir({'room':ROOM,'dry':True})
lg=feed(d,[nx([('BUN-PS','20'),('CRE-PS','1.0'),('BUN/CRE','20'),('GLOB','3'),('ALB/GLB','1'),('Na-PS','150'),('K-PS','4'),('Cl-PS','110'),('Na/K','37')])]+ism('260824-2-104-S32','20261224091000')+[cbc(7),ani('feline','fNT-proBNP')])
check('시험 모드: 실제로는 하나도 안 빼요',not [r for r in REQS if r[0]!='GET'] and Q('b1')==1,REQS)
check('시험 모드: 빼려던 것이 기록에 남아요','빼려던 것: BUN 슬라이드 −1 (NX700|BUN-PS)' in lg and '전해질 슬라이드 −1' in lg and '고양이 NT-proBNP −1' in lg and 'CBC 시약 −1' in lg,lg)
check('i-Smart 는 카트리지 번호와 몇 번째인지도 남아요','혈액가스 카트리지 −1 (ISMART|run · 카트리지 260824-2-104 S32)' in lg,lg)
check('계산값은 안 세고 Na·K·Cl 은 한 장으로 세요',not any(x in lg for x in ('BUN/CRE','BUN_CRE','GLOB','GLB','K-PS','Cl-PS','Na_K')) and lg.count('NX700|')==3,lg)
# 3) 실제로 빼기: 기한 빠른 것부터, 지난 것은 건너뜀, 연결 안 된 항목은 새 키트 알림
reset();d=newdir({'room':ROOM});lg=feed(d,[nx([('BUN-PS','20'),('CRE-PS','1.0')]),nx([('BUN-PS','21')],no='77',tm='09:20'),nx([('v-T4','2.8')],unit=AU)])
check('기한 빠른 것부터 빼요(기한 지난 것은 안 건드림)',Q('b1')==0 and Q('b2')==9 and Q('b0')==9,D['core']['lots']);check('AU10V 도 한 검사에 1개',Q('t1')==2,D['core']['lots'])
check('연결 안 된 항목은 새 키트 알림으로',D['core'].get('kitunk',{}).get('NX700|CRE-PS',{}).get('n')==1,D['core'].get('kitunk'))
g=[v for v in D['logs'].values()];check('재고 앱 기록에 "LIS 자동"으로 남아요',len(g)==3 and all(v['by']=='LIS 자동' and v['type']=='open' and v['d']==-1 for v in g),g)
check('로트 목록은 한 번만 받아요(트래픽)',len([r for r in REQS if r[:2]==('GET','core/lots')])==1,[r[:2] for r in REQS])
feed(d,[nx([('BUN-PS','21')],no='77',tm='09:20')]);check('같은 원문이 또 와도 두 번 안 빼요(껐다 켜도)',Q('b2')==9,Q('b2'))
feed(d,[nx([('BUN-PS','22')],no='',tm='09:30')]);check('동물번호를 안 넣은 결과도 빼요',Q('b2')==8,Q('b2'))
# 4) i-Smart: 번호 차이로 놓친 실행까지, 같은 번호는 안 빼고, 새 카트리지면 앞 팩 폐기 + 21일 시작
reset();d=newdir({'room':ROOM});feed(d,ism('LOTA-1-19-S5','20261224090000'));check('처음 보는 카트리지는 1번만',Q('g1')==267,Q('g1'))
feed(d,ism('LOTA-1-19-S6','20261224091000')+ism('LOTA-1-19-S8','20261224092000'));check('S6 → S8: 놓친 S7 까지 3번',Q('g1')==264,Q('g1'))
lg=feed(d,ism('LOTA-1-19-S8','20261224093000'));check('같은 검사 번호가 또 오면 안 빼요',Q('g1')==264 and '같은 검사 번호' in lg,(Q('g1'),lg))
lg=feed(d,ism('LOTB-2-104-S1','20261224100000'));p=D['core']['products']['kG'];check('새 카트리지: 앞 팩 남은 64개 폐기 + 1번 사용',Q('g1')==199,(Q('g1'),lg))
check('  21일 계산을 지금부터, 카트리지 번호 기억',NOW()-p['openAt']<120000 and p['openLot']=='LOTB-2-104',p);check('  폐기도 기록에 남아요(재고 앱에서 취소 가능)',[v['d'] for v in D['logs'].values() if v['type']=='dis']==[-64],D['logs'])
D['core']['lots']['g1']['qty']=150;D['core']['products']['kG']['openAt']=NOW()-3600000;feed(d,ism('LOTC-1-7-S1','20261224110000'));check('재고 앱에서 이미 새 팩 열기를 했으면 폐기하지 않고 1번만',Q('g1')==149,Q('g1'))
# 5) CBC(못 잰 칸이 *여도)·AniKo
reset();d=newdir({'room':ROOM});feed(d,[cbc(1),cbc(2,True),ani('feline','fNT-proBNP')]);check('CBC 두 번 −2, AniKo −1',Q('c1')==48 and Q('p1')==1,D['core']['lots'])
# 6) 인터넷이 끊기면 대기열에 남았다가 이어서, 한 번만
reset();d=newdir({'room':ROOM});FAIL.update(n=1,path='core/lots/b2');r1=nx([('BUN-PS','20')],tm='10:01');r2=nx([('BUN-PS','21')],tm='10:02');lg=feed(d,[r1,r2],ticks=2)
check('끊기면 대기열 파일에 남겨요',Q('b1')==0 and Q('b2')==10 and os.path.exists(d+'/stock-queue.json') and '나중에 다시' in lg,(D['core']['lots'],lg));lg=feed(d,[]);check('  다시 켜면 이어서 한 번만 빼요',Q('b2')==9 and not os.path.exists(d+'/stock-queue.json'),(Q('b2'),lg))
srv.shutdown();print('ALL OK' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
