# 🧪 SDMA·proBNP 오더는 AniKo, CRP는 NX700(혈청화학과 한 번에) 결과를 기다림 · 키트를 2가지 이상 의뢰하면 그 수만큼 와야 자동 완료 · 화면·알림 글자
#    1) 앱에서 실제로 눌러 보낸 오더(가짜 Firebase) → 2) 그 오더를 서버 PC 프로그램(lis/sb-lis.ps1 의 Handle, 고치지 않은 원본)에 그대로 넣어 완료되는 때 확인
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/aniko_t.py  (2번은 pwsh 필요, 없으면 건너뜀) · 번호·이름은 모두 지어낸 것
import json,re,asyncio,time,sys,os,shutil,subprocess,tempfile,threading
from urllib.parse import unquote
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from playwright.async_api import async_playwright
ROOM='songpa-baro-care';NOW=lambda:int(time.time()*1000)
def stamp(v): return NOW() if isinstance(v,dict) and v.get('.sv')=='timestamp' else {k:stamp(x) for k,x in v.items()} if isinstance(v,dict) else v
pt=lambda n,no:{"name":n,"species":"cat","room":"1","chartNo":no,"status":"입원","ts":NOW()}
DB={"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"1진료실 PC","ok":True}},"rooms":{ROOM:{"care_patients":{"pa":pt("초코","111")},"orders":{}}}}
def get(path):
    o=DB
    for k in [x for x in path.split('/') if x]:
        if not isinstance(o,dict) or k not in o: return None
        o=o[k]
    return o
def setp(path,v,patch=False):
    ks=[x for x in path.split('/') if x];o=DB
    for k in ks[:-1]: o=o.setdefault(k,{})
    if v is None: o.pop(ks[-1],None)
    elif patch: o.setdefault(ks[-1],{}).update(stamp(v))
    else: o[ks[-1]]=stamp(v)
SEQ=[0]
def post(path,v): SEQ[0]+=1;k='-N%06d'%SEQ[0];setp(path+'/'+k,v);return {'name':k}
async def handle(route):
    r=route.request;u=r.url
    if 'accounts:signUp' in u: return await route.fulfill(json={"localId":"UIDtest99ZZ","idToken":"T","refreshToken":"R","expiresIn":"3600"})
    if 'securetoken' in u: return await route.fulfill(json={"user_id":"UIDtest99ZZ","id_token":"T","refresh_token":"R","expires_in":"3600"})
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if not m: return await route.abort()
    path=unquote(m.group(1))
    if r.method=='GET':
        if r.headers.get('accept')=='text/event-stream':
            return await route.fulfill(status=200,headers={"Content-Type":"text/event-stream"},body="event: put\ndata: "+json.dumps({"path":"/","data":get(path)})+"\n\n")
        return await route.fulfill(content_type='application/json',body=json.dumps(get(path)))
    v=json.loads(r.post_data) if r.post_data else None
    if r.method=='POST': return await route.fulfill(json=post(path,v))
    setp(path,v if r.method!='DELETE' else None,patch=r.method=='PATCH');return await route.fulfill(json=v)
ok=True
def check(n,c,x=''):
    global ok
    print(('PASS ' if c else 'FAIL ')+n+('' if c else '  ← '+str(x)[:700]))
    if not c: ok=False
ORD=lambda:DB['rooms'][ROOM]['orders']
def of(no): return [(k,o) for k,o in ORD().items() if str(o.get('chart'))==str(no)]
# ---------- 서버 PC 프로그램 쪽: 같은 가짜 DB를 HTTP로 보여 주고, 프로그램 전체 대신 결과 처리 함수만 꺼내 돌려요 ----------
class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def _go(self):
        path=unquote(self.path.split('?')[0])[:-5];n=int(self.headers.get('Content-Length') or 0);v=json.loads(self.rfile.read(n)) if n else None
        if self.command=='GET': v=get(path)
        elif self.command=='POST': v=post(path,v)
        else: setp(path,v if self.command!='DELETE' else None,patch=self.command=='PATCH')
        b=json.dumps(v).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    do_GET=do_PUT=do_PATCH=do_POST=do_DELETE=_go
HARN='''param([string]$Src,[string]$WorkDir,[string]$Fake,[string]$Seq)
$ErrorActionPreference='Stop'
$DIR=$WorkDir;$LOGF=Join-Path $DIR 'log.txt';$Diag=$false;$ROOM='%s';$DB=$Fake
$ast=[System.Management.Automation.Language.Parser]::ParseFile($Src,[ref]$null,[ref]$null)
foreach($f in $ast.FindAll({param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst]},$false)){ if($f.Name -in @('Log','NowMs','UnitKey','ErrTxt','Fb','Ev','NoKey','PetName','Handle')){ . ([scriptblock]::Create($f.Extent.Text)) } }
foreach($s in $ast.EndBlock.Statements){ if($s -is [System.Management.Automation.Language.AssignmentStatementAst] -and $s.Left.Extent.Text -eq '$UN'){ . ([scriptblock]::Create($s.Extent.Text)) } }
function Get-Tok { return 'TOK' }
foreach($e in ($Seq -split ';')){ $a=$e -split '\\|'
  if($script:RECENT){ foreach($k in @($script:RECENT.Keys)){ $script:RECENT[$k]=$script:RECENT[$k].AddSeconds(-[int]$a[2]) } }   # 앞 결과가 a[2]초 전에 온 것처럼
  Handle $a[0] $a[1] }
'''%ROOM
AU='FDC IMMUNO AU10V';AN='TTAniKoReader';NX='FDC_NX700'
pw='/tmp/pwsh7/pwsh' if os.path.exists('/tmp/pwsh7/pwsh') else shutil.which('pwsh')
def lis(no,*steps):
    """steps: (기계 이름, 앞 결과 뒤 지난 초) → 결과가 차례로 도착한 것처럼 돌리고 (오더, 알림) 을 돌려줘요"""
    r=subprocess.run([pw,'-NoProfile','-File',W+'/h.ps1','-Src',os.path.abspath('lis/sb-lis.ps1'),'-WorkDir',W,'-Fake','http://127.0.0.1:18471','-Seq',';'.join('%s|%s|%d'%(u,no,s) for u,s in steps)],capture_output=True,text=True,timeout=120)
    if r.returncode or r.stderr.strip(): check('프로그램이 오류 없이 끝나요',False,r.stderr or r.stdout)
    return of(no)[0][1],DB['rooms'][ROOM].get('lis',{}).get('ev',{})
done=lambda o:o['parts']['lab']['s']=='done'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await b.new_page(viewport={'width':1400,'height':900});pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await pg.route('**/*',lambda r:handle(r) if not r.request.url.startswith('http://localhost') else r.continue_())
        await pg.goto('http://localhost:8123/index.html');await pg.wait_for_timeout(2500);ev=pg.evaluate
        async def pick(ts):
            for t in ts: await pg.click('#qom [data-act=%s][data-v="%s"]'%('qpanel' if '종' in t else 'qtest',t))
        async def send(no,ts):
            await ev("no=>qomOpen({pid:'',name:'환축'+no,room:'',chart:String(no)})",no);await pick(ts);await pg.click('[data-act=qosend]')
            await pg.wait_for_function("()=>!document.getElementById('qom').classList.contains('open')");o=of(no)
            return o[-1][1] if o else {}
        async def sync(no): await ev("([k,o])=>rsEv({path:'/orders/'+k,data:o},false)",list(of(no)[-1]))
        g=lambda o:(o.get('an'),o.get('need'),o.get('man'))
        # 1) 오더를 보내면 어느 기계를 몇 번 기다리는지
        for i,(ts,an,need) in enumerate([
            (['SDMA'],['ANIKO'],None),(['proBNP'],['ANIKO'],None),(['췌장염 키트'],['ANIKO'],None),
            (['T4','SDMA'],['AU10V','ANIKO'],None),(['T4'],['AU10V'],None),(['종합 10종','CBC'],['NX700','BC2800'],None),
            (['SDMA','proBNP'],['ANIKO'],{'ANIKO':2}),(['SDMA','proBNP','췌장염 키트'],['ANIKO'],{'ANIKO':3}),
            (['LDDST'],['AU10V'],{'AU10V':3}),(['ACTH 자극검사','SDMA','proBNP'],['AU10V','ANIKO'],{'AU10V':2,'ANIKO':2}),
            (['CRP'],['NX700'],None),(['종합 10종','CRP'],['NX700'],None),(['T4','CRP'],['AU10V','NX700'],None)]):
            o=await send(500+i,ts);check(' + '.join(ts)+' → '+' · '.join(an)+(' '+json.dumps(need) if need else ''),sorted(o.get('an',[]))==sorted(an) and o.get('need')==need and not o.get('man'),g(o))
        o=await send(520,['SDMA','파보']);check('기계로 안 들어오는 키트가 섞이면 지금처럼 손으로 완료',o.get('an')==['ANIKO'] and o.get('man') is True,g(o))
        # 접수 전 오더에 합치기 · 고치기에서도 횟수가 맞게 바뀜
        await send(530,['SDMA']);await sync(530);o=await send(530,['proBNP'])
        check('접수 전 오더에 proBNP를 더하면 2번 기다림',len(of(530))==1 and sorted(o['tests'])==['SDMA','proBNP'] and o.get('need')=={'ANIKO':2},(len(of(530)),o.get('tests'),g(o)))
        await sync(530);await ev("k=>qEditOpen(k)",of(530)[0][0]);await pick(['proBNP']);await pg.click('[data-act=qedsave]');await pg.wait_for_timeout(500);o=of(530)[0][1]
        check('proBNP를 빼면 다시 1번만',o['tests']==['SDMA'] and o.get('an')==['ANIKO'] and 'need' not in o,(o.get('tests'),g(o)))
        # 2) 화면 글자
        t=NOW();rc=lambda o:ev("o=>{const d=document.createElement('div');d.innerHTML=qRcv(o);return d.innerText.trim()}",o)
        x=await rc({'an':['ANIKO'],'need':{'ANIKO':2},'recv':{'ANIKO':t},'rcnt':{'ANIKO':1}});check('AniKo는 "AniKo 1/2"',x.startswith('⏳ AniKo 1/2') and '코르티솔' not in x,x)
        x=await rc({'an':['ANIKO'],'need':{'ANIKO':2},'recv':{'ANIKO':t},'rcnt':{'ANIKO':2}});check('다 오면 📥 2/2',x.startswith('📥 AniKo 2/2'),x)
        x=await rc({'an':['AU10V'],'need':{'AU10V':3},'recv':{'AU10V':t},'rcnt':{'AU10V':2}});check('LDDST 글자는 그대로',x.startswith('⏳ AU10V 코르티솔 2/3'),x)
        # 오더를 못 찾은 결과를 손으로 붙일 때도 횟수를 셈
        no=506;k=of(no)[0][0];await sync(no)
        for n in (1,2):
            DB['rooms'][ROOM].setdefault('lis',{})['un']={'u1':{'t':NOW(),'uk':'ANIKO','id':str(no),'nm':''}}
            await ev("([k,un])=>{ST.lis={v:{un}};const s=document.createElement('select');s.id='lu-u1';s.innerHTML='<option value=\"'+k+'\" selected></option>';document.body.appendChild(s);return lisUnAttach('u1').then(()=>s.remove())}",[k,{'u1':{'t':NOW(),'uk':'ANIKO','id':str(no),'nm':''}}])
            check('결과를 손으로 붙이기 %d번째 → %s'%(n,'아직' if n==1 else '완료'),done(of(no)[0][1])==(n==2),of(no)[0][1])
        # 3) 서버 PC 프로그램(원본 그대로)에 위 오더를 넣어 언제 완료되는지
        if pw:
            srv=ThreadingHTTPServer(('127.0.0.1',18471),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
            o,e=lis(503,(AU,0));check('T4+SDMA: T4만 나오면 끝나지 않음',not done(o) and 'AU10V' in o['recv'],o);check('알림에 남은 기계가 보임','남은 기계: ANIKO' in e.get('body',''),e)
            o,e=lis(503,(AN,0));check('T4+SDMA: SDMA까지 나오면 완료',done(o) and o['parts']['lab'].get('auto') is True,o)
            o,e=lis(500,(AN,0));check('SDMA만: AniKo 결과에서 완료',done(o),o)
            o,e=lis(501,(AN,0));check('proBNP만: AniKo 결과에서 완료',done(o),o)
            o,e=lis(502,(AN,0));check('췌장염 키트만: 지금처럼 완료',done(o),o)
            k,o0=of(507)[0];o,e=lis(507,(AN,0),(AN,300));check('키트 3가지: 결과 2개까지는 기다림',not done(o) and o['rcnt']['ANIKO']==2,o)
            # 서버가 적은 알림이 앱에서는 어떻게 보이는지
            await ev("()=>{Q.lisT=0;ST.lis={v:{}};window._n=[];sbNote=(i,t,b)=>_n.push(t+' / '+b);window.Notification=class{static permission='granted'};return 1}")
            await ev("e=>{ST.lis.v.ev=e;lisOn()}",{**e,'t':NOW()});x=await ev("()=>_n.join('|')");check('서버 글: 코르티솔 2/3회 도착','코르티솔 2/3회 도착' in e.get('body',''),e)
            check('앱 알림: AniKo는 "2/3회 도착"으로만','AniKo 키트 결과 도착 · 2/3회 도착' in x and '코르티솔' not in x,x)
            x=await ev("()=>[...document.querySelectorAll('.toast,#toast')].map(t=>t.textContent).join('|')");check('화면 아래 글도 같게','2/3회 도착' in x and '코르티솔' not in x,x)
            await ev("e=>{_n.length=0;ST.lis.v.ev=e;lisOn()}",{'t':NOW()+5,'kind':'recv','title':'📥 결과 도착 · 환축508 #508','body':'AU10V 면역 결과 도착 · 코르티솔 1/3회 도착'})
            x=await ev("()=>_n.join('|')");check('코르티솔 알림 글자는 그대로','AU10V 면역 결과 도착 · 코르티솔 1/3회 도착' in x,x)
            o,e=lis(507,(AN,0));check('키트 3가지: 3개가 다 오면 완료',done(o) and o['rcnt']['ANIKO']==3,o)
            o,e=lis(509,(AN,0),(AN,300),(AU,0));check('ACTH+키트 2가지: 코르티솔이 1번이면 기다림',not done(o),o)
            o,e=lis(509,(AU,0));check('ACTH+키트 2가지: 코르티솔 2번째에서 완료',done(o),o)
            o,e=lis(510,(NX,0));check('CRP만: NX700 결과에서 완료',done(o),o)
            o,e=lis(511,(NX,0));check('혈청화학+CRP: 한 번에 나온 NX700 결과에서 완료',done(o),o)
            o,e=lis(512,(AU,0));check('T4+CRP: T4만 나오면 끝나지 않음',not done(o) and '남은 기계: NX700' in e.get('body',''),(o,e))
            o,e=lis(512,(NX,0));check('T4+CRP: CRP까지 나오면 완료',done(o),o)
            await send(540,['SDMA','proBNP']);o,e=lis(540,(AN,0),(AN,60));check('같은 번호 결과가 3분 안에 이어 오면 서버는 1개로 셈 → 끝내지 않고 기다림(손으로 완료)',not done(o) and o['rcnt']['ANIKO']==1,o)
            srv.shutdown()
        else: print('SKIP pwsh 없음 (서버 PC 프로그램 쪽)')
        print('errors',errs);await b.close()
        if errs: check('errors []',False,errs)
W=tempfile.mkdtemp();open(W+'/h.ps1','w',encoding='utf-8-sig').write(HARN)
asyncio.run(main())
sys.exit(0 if ok else 1)
