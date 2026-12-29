# 📥 인투벳 엑셀 불러오기: 엑셀 읽기(글자 저장 방식 여러 가지)·개인정보 안 보내기·서버 PC 저장(/iv)·되돌리기·만성 관리에 합치기·입원/호텔 견주기
# `python3 -m http.server 8123` 후 실행 (자료는 모두 가짜 · 서버 PC 프로그램은 PowerShell 7로 진짜 띄워요) · 화면을 저장하려면 뒤에 폴더 이름
import asyncio,re,sys,json,datetime,os,zipfile,shutil,subprocess,time,urllib.request,urllib.error,base64,tempfile
from xml.sax.saxutils import escape
os.environ['TZ']='Asia/Seoul'
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main(')[0];exec(src)
OUT=sys.argv[1] if len(sys.argv)>1 else ''
KST=datetime.timezone(datetime.timedelta(hours=9));NOW=datetime.datetime.now(KST)
D=lambda n:(NOW-datetime.timedelta(days=n)).strftime('%Y-%m-%d')
def ts(n,h=9,m=0): return int((NOW-datetime.timedelta(days=n)).replace(hour=h,minute=m,second=0,microsecond=0).timestamp()*1000)
TMP=tempfile.mkdtemp()
def col(i):
    s=''
    i+=1
    while i: i,r=divmod(i-1,26);s=chr(65+r)+s
    return s
def xlsx(name,rows,mode='shared',skip_blank=False):
    ss=[];X=[]
    for y,r in enumerate(rows,1):
        c=''
        for x,v in enumerate(r):
            ref=f' r="{col(x)}{y}"' if mode!='noref' else ''
            if v=='' and skip_blank: continue
            if v=='': c+=f'<c{ref} s="1"/>';continue
            if isinstance(v,(int,float)): c+=f'<c{ref}><v>{v}</v></c>';continue
            if mode=='inline' or mode=='noref': c+=f'<c{ref} t="inlineStr"><is><t xml:space="preserve">{escape(v)}</t></is></c>'
            else:
                if v not in ss: ss.append(v)
                c+=f'<c{ref} t="s"><v>{ss.index(v)}</v></c>'
        X.append(f'<row r="{y}">{c}</row>')
    X.append(f'<row r="{len(rows)+1}"/>')
    f=os.path.join(TMP,name)
    with zipfile.ZipFile(f,'w',zipfile.ZIP_STORED if mode=='noref' else zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml','<Types/>')
        z.writestr('xl/worksheets/sheet1.xml','<?xml version="1.0"?><worksheet><cols><col min="1" max="2" width="5"/></cols><sheetData>'+''.join(X)+'</sheetData></worksheet>')
        if ss: z.writestr('xl/sharedStrings.xml','<sst>'+''.join(f'<si><t>{escape(v)}</t></si>' for v in ss)+'</sst>')
    return f
OWN='홍길동가짜';TEL='010-0000-1234';VET='가짜담당'
LH=['선택','고객번호','고객명','고객전화번호','동물번호','동물명','나이','성별','종','품종','검사일자','검사시간','장비명','검사명','결과','Unit','Min','Max','Sign','상태']
def L(no,nm,cn,d,t,dv,n,v,u='',a='',b='',sp='Canine'): return ['False',cn,OWN,TEL,no,nm,'9년1월','Male',sp,'푸들',d,t,dv,n,v,u,a,b,'','정상']
RH=['선택','고객번호','고객명','고객전화번호','동물번호','동물명','나이','성별','종','품종','작성일자','작성시간','RX','Qty','QtyT','Unit','Unit_QTY','EA','Dy','Tt','Rt','Price/1','Total Price','Sign','상태']
def X(no,nm,cn,d,t,n,q,qt,u,ea,dy,tt,rt,sp='Canine'): return ['False',cn,OWN,TEL,no,nm,'9년1월','Male',sp,'푸들',d,t,n,q,qt,u,'0',ea,dy,tt,rt,'0','',VET,'정상']
NX='FDC_NX700'
LAB=xlsx('lab.xlsx',[LH,
 L('700','초코','51',D(400),'10:00:00',NX,'Creatinine','2.1','mg/dL','0.5','1.8'),L('700','초코','51',D(400),'10:00:00',NX,'Phosphorus-Inorganic','5.5','mg/dL','2.6','6'),L('700','초코','51',D(400),'10:00:00',NX,'Albumin','3.1','g/dL','2.6','4.0'),
 L('700','초코','51',D(400),'10:00:00',NX,'Calcium[Ca++]','10.2','mg/dL','9.3','12.1'),L('700','초코','51',D(400),'10:05:00','I-Smart300Vet','Ca','1.28','mg/dL','1.1','1.4'),L('700','초코','51',D(400),'10:06:00','BC-2800VET','Hematocrit[Hct]','33','%','39','56'),L('700','초코','51',D(400),'10:06:00','BC-2800VET','PCT','0.***','%'),L('700','초코','51',D(400),'10:06:00','BC-2800VET','Platelet','0.***','10x9/L'),
 L('700','초코','51',D(400),'11:00:00',NX,'BUN','16','mmol/L'),L('700','초코','51',D(20),'09:03:00',NX,'Creatinine','9.9','mg/dL'),L('700','초코','51',D(20),'09:03:00','AU10V','Cortisol','2.2','ug/dL'),L('700','초코','51',D(300),'09:00:00','AU10V','Cortisol','1.5','ug/dL'),L('700','초코','51',D(300),'10:00:00','AU10V','Cortisol','8.1','ug/dL'),
 L('701','나비','52',D(30),'09:00:00',NX,'Creatinine','1.7','mg/dL',sp='Feline'),L('','','',D(30),'09:00:00',NX,'ALT','50'),L('702','구름','53','날짜아님','09:00:00',NX,'ALT','50')]+[['']*20])
RX=xlsx('rx.xlsx',[RH,
 X('700','초코','51',D(400),'10:20:00','Telmisartan 40mg','1','1,400','mg/kg','1','1','140','PO'),X('700','초코','51',D(400),'10:20:00','*Famotidine 10mg','0.5','140','mg/kg','14','2','28','PO'),X('700','초코','51',D(400),'10:20:00','내복약-가루약','0','0','mg','0','1','1',''),X('700','초코','51',D(400),'10:20:00','피하수액-120cc','0','0','mg','0','1','1',''),X('700','초코','51',D(400),'10:20:00','Potassium bromide','0','0','40 mg/kg SID','0','1','1',''),
 X('700','초코','51',D(20),'00:00:00','Telmisartan 40mg','3','300','mg/kg','1','1','10','PO'),X('700','초코','51',D(20),'00:00:00','Maropitant Inj.','1','10','mg/kg','1','1','1','SC'),
 X('703','보리','54',D(9),'12:00:00','Famotidine 10mg','0.5','25','mg/kg','2.5','2','10','PO')],mode='inline',skip_blank=True)
def ros(n=0): return [['고객번호','','동물명','일자','시간','기간','퇴원예정일','내역','Sign'],['-','입원','','','','','','',''],['','51','초코',D(3),'09:00:00',f'{3-n}일째','','',VET],['-','호텔','','','','','','',''],['','52','나비',D(1),'09:00:00',f'{1-n}일째','','',VET],['','54','보리',D(1),'09:00:00',f'{1-n}일째','','',VET],['','99','몽실',D(2),'09:00:00',f'{2-n}일째','','',VET],['','53','두리',D(2),'09:00:00',f'{2-n}일째','','',VET]]
ROS=xlsx('ros.xlsx',ros());ROSOLD=xlsx('rosold.xlsx',ros(1))
SER=(datetime.date.fromisoformat(D(50))-datetime.date(1899,12,30)).days
NUM=xlsx('num.xlsx',[['차트검색'],[],[h for h in LH if h not in('고객번호','고객명','고객전화번호')],['False',700,'초코','9년','Male','Canine','푸들',SER,0.5,NX,'BUN',44.5,'mg/dL',9,29,'','정상']],mode='noref')
BADF=xlsx('bad.xlsx',[['이름','전화','주소','메모'],['홍길동가짜','010','서울','1']]);NOH=xlsx('noh.xlsx',[['홍길동가짜','010-0','서울','1']])
TH=['선택','고객번호','고객명','고객전화번호','동물번호','동물명','종','처치일자','처치시간','처치명','수량','Rt','금액','Sign','상태']
def TT(d,n,ea='1',rt='',no='700',st='정상',tm='10:00:00'): return ['False','51',OWN,TEL,no,'초코','Canine',d,tm,n,ea,rt,'10000',VET,st]
TXR=[TT(D(390),'피하수액','150'),TT(D(390),'피하수액','150'),TT(D(385),'피하수액-120cc'),TT(D(20),'Maropitant Inj.','1','SC'),TT(D(380),'다베포이에틴 주사'),TT(D(380),'피하주사료'),TT(D(380),'주사기 3cc'),TT(D(380),'덱사메타손 억제검사'),TT(D(380),'스케일링'),TT(D(380),'종합백신 주사'),TT(D(379),'푸로세미드 주사',st='취소'),TT(D(378),'푸로세미드 주사','-1'),TT(D(377),OWN+' 보호자 전화 '+TEL+' 상담'),TT('날짜아님','피하수액')]
TXX=xlsx('tx.xlsx',[TH]+TXR);IH=['선택','고객번호','','','동물번호','동물명','나이','성별','종','품종','작성일자','작성시간','TX','Qty','Unit','Price/1','Total Price','Sign','상태']
def IT(d,n,q='1'): return ['False','4','','','700','초코','10년8월','Castrated Male','Canine','푸들',d,'13:31:08',n,q,'회','9,000','7,200',VET,'정상']
TXI=xlsx('txi.xlsx',[IH,IT(D(360),'진찰비(10kg~20kg)'),IT(D(360),'내복약-1일(10kg~20kg)','3'),IT(D(360),'주사-피하/근육주사(10kg~20kg)'),IT(D(360),'외용제-소독제,연고'),IT(D(360),'피하수액(~10kg)','12'),IT(D(359),'진찰비(~10kg)'),IT(D(358),'처치-피하수액'),IT(D(358),'처방-피하수액(자택)'),IT(D(358),'주사-항구토제(5~10kg)'),IT(D(358),'주사-진통소염제'),IT(D(358),'마취-주사'),IT(D(358),'고부가약-Cobalaplex(B12)-1T'),IT(D(358),'주사-Darbepoetin'),IT(D(358),'주사-면역조절주사(사이토포인트, 30ml, 9.2~13.6kg)')])
TXB=xlsx('txb.xlsx',[['환축번호','일자','Treatment'],['700',D(370)+' 11:20','에포카인 주사']]);TXN=xlsx('txn.xlsx',[['동물번호','일자','수납항목','금액'],['700',D(3),'피하수액','1']])
OLD=os.path.join(TMP,'old.xls');open(OLD,'wb').write(b'\xd0\xcf\x11\xe0'+b'0'*600)
pw='/tmp/pwsh7/pwsh' if os.path.exists('/tmp/pwsh7/pwsh') else shutil.which('pwsh')
HOMED='/tmp/sbhome_iv';U='http://127.0.0.1:18461'
ok=True
def check(n,c,x=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+('' if c else ' → '+str(x)[:700]),flush=True)
    if not c: ok=False
def jwt(uid):
    e=lambda d:base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip('=')
    return e({'alg':'none'})+'.'+e({'user_id':uid})+'.'+'x'*60+'TESTOK'
def rq(m,path,body=None,tok=True):
    r=urllib.request.Request(U+path,data=body.encode() if isinstance(body,str) else body,method=m,headers={'X-SB-Token':jwt('UID1234567890')} if tok else {})
    try: x=urllib.request.urlopen(r,timeout=20);return x.status,x.read().decode()
    except urllib.error.HTTPError as e: return e.code,e.read().decode()
async def main():
    shutil.rmtree(HOMED,ignore_errors=True);os.makedirs(HOMED+'/data');os.makedirs(HOMED+'/rx-history');os.makedirs(HOMED+'/chronic')
    json.dump({f'NX700@{ts(20)}':{'t':ts(20),'u':NX,'items':{'CRE-PS':'2.4','CORT':'2.0'}}},open(HOMED+'/data/700.json','w'))
    open(HOMED+'/rx-history/700.jsonl','w').write(json.dumps({'id':'r1','no':'700','t':D(20)+' 18:00','at':ts(20,18),'sp':'Canine','bw':10,'days':10,'items':[{'n':'Telmisartan 40mg','u':'mg/kg','q':2,'qt':200,'ea':1,'dy':1,'tt':10,'rt':'PO'}]})+'\n')
    open(HOMED+'/chronic/700.jsonl','w').write(json.dumps({'id':'h1xx','k':'sc','f':D(400),'to':'','n':'','q':'100','w':'','at':1})+'\n')
    boot=lambda:subprocess.Popen([pw,'-NoProfile','-File','lab/sb-recv.ps1','-Prefix',U+'/','-Origin','https://songpabaro-care.github.io','-RxKey','S','-MaxSec','200','-NoUpdate','-TestHome',HOMED,'-TestAuth'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    pr=boot()
    for _ in range(160):   # 이 프로그램은 한 번에 하나만 켜져요. 다른 테스트가 쓰는 중이면 끝날 때까지 다시 켜 봐요
        try: urllib.request.urlopen(U+'/ping',timeout=1);break
        except Exception:
            time.sleep(.5)
            if pr.poll() is not None: pr=boot()
    try: await run()
    finally: pr.terminate()
async def run():
    G='\t'.join(['lab','00705',D(5),'09:00:00','NX','ALT|50|U/L|1|2'])
    check('서버: 승인 안 된 기기는 401',rq('POST','/iv?b=test1',G,False)[0]==401 and rq('GET','/iv',None,False)[0]==401)
    s,b=rq('POST','/iv?b=test1',G+'\n'+G.replace('00705','../x')+'\n'+G.replace('|1|2','|1')+'\n'+G.replace('lab','zzz'));check('서버: 모양이 다른 줄은 안 받고 받은 수를 알려요',s==200 and json.loads(b)['n']==1,b)
    check('서버: 묶음 이름이 이상하면 400',rq('POST','/iv?b=../a',G)[0]==400 and rq('POST','/iv?b=test1&act=done&f=x&to=y&lab=1&rx=1','d')[0]==400)
    check('서버: 앞의 0을 뗀 번호 파일에만 써요',sorted(os.listdir(HOMED+'/iv-import'))==['705.jsonl'],os.listdir(HOMED+'/iv-import'))
    DB.clear();DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"간호폰","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{"p1":{"id":"p1","name":"초코","chartNo":"00700","species":"dog","category":"호텔","logs":[]},"p2":{"id":"p2","name":"나비","chartNo":"701","species":"cat","category":"호텔","logs":[]},"p3":{"id":"p3","name":"두리","chartNo":"799","species":"dog","category":"외래","logs":[]},"p4":{"id":"p4","name":"만두","chartNo":"710","species":"dog","category":"입원","logs":[]}}}}})
    errs=[];SENT=[];SV={'old':False,'fail':-1};loop=asyncio.get_event_loop()
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        async def op(w,h,dark=False):
            ctx=await b.new_context(viewport={'width':w,'height':h},timezone_id='Asia/Seoul',has_touch=w<761,device_scale_factor=2 if OUT else 1);pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
            await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2);H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'}
            async def sv(route):
                r=route.request
                if r.method=='OPTIONS': return await route.fulfill(status=204,headers=H)
                q=r.url.split(':8443')[1]
                if r.method=='POST' and q.startswith('/iv'):
                    SENT.append((q,r.post_data))
                    if SV['fail']==len(SENT)-1: return await route.fulfill(status=500,json={'ok':0},headers=H)
                if SV['old'] and q.startswith('/iv'): return await route.fulfill(status=404,json={'ok':0},headers=H)
                s,t=await loop.run_in_executor(None,lambda:rq(r.method,q,r.post_data))
                await route.fulfill(status=s,body=t,headers={**H,'Content-Type':'application/json'})
            await pg.route(re.compile(r'https://photo\.baroah\.co\.kr:8443/.*'),sv)
            await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_function("typeof OKD!=='undefined'&&OKD&&S.p.care.length>3",timeout=20000)
            if dark: await pg.evaluate("document.documentElement.dataset.theme='dark'")
            return pg
        pg=await op(1280,950);txt=lambda:pg.evaluate("document.querySelector('#cmS').innerText")
        async def pick(*f): await pg.set_input_files('#xlF',list(f));await pg.wait_for_function("!XL.busy",timeout=20000)
        async def go(): await pg.click('[data-act=xlgo]');await pg.wait_for_function("!XL.busy&&(XL.msg||XL.err)",timeout=30000);await pg.wait_for_timeout(400)
        build=lambda no,sp='false':pg.evaluate(f"async()=>{{const r=await cmReq('?no={no}');const b=cmBuild(r,{sp},['ckd']);b.hid=[];return b}}")
        # 만성 관리 목록의 단추로 열기
        await pg.evaluate("S.room='ord';S.ordF='cm';S.sel.ord=null;render()");await pg.click('[data-act=xlopen]');await pg.wait_for_function("XL.b");check('만성 관리 목록의 단추로 열려요','인투벳 엑셀 불러오기' in await txt() and '아직 없어요' in await txt(),await txt())
        async with pg.expect_file_chooser() as fc: await pg.click('[data-act=xlpick]')
        check('단추를 누르면 파일 고르는 창이 떠요(여러 개)',(await fc.value).is_multiple())
        # 모르는 파일은 멈춤
        await pick(OLD);t=await txt();check('옛 .xls는 저장 방법을 알려 줘요','.xlsx' in t and '다른 이름으로 저장' in t and not SENT,t)
        await pick(BADF);t=await txt();check('다른 엑셀은 멈추고 칸 제목만 보여요','이름 · 전화 · 주소 · 메모' in t and '홍길동가짜' not in t,t)
        await pick(LAB,NOH);t=await txt();check('제목 줄이 없으면 내용을 안 보여 줘요 · 하나라도 모르면 아무것도 안 넣어요','홍길동가짜' not in t and await pg.locator('[data-act=xlgo]').count()==0,t)
        # LAB + RX 미리보기 → 넣기
        await pick(LAB,RX,LAB);t=await txt();check('미리보기: 마리 수·기간·안 그리는 것','3마리' in t and D(400) in t and '못 읽은' in t,t)
        L0=await pg.evaluate("[Object.keys(XL.o.ck.L),Object.keys(XL.o.ck.R)]");check('이온화 칼슘·깨진 숫자·단위가 다른 것·경로 없는 약은 안 그린다고 알려요',set(L0[0])=={'Ca','PCT','Platelet','BUN'} and L0[1]==['Potassium bromide'],L0)
        if OUT: await pg.screenshot(path=OUT+'/ivxls_preview.png')
        await go();check('넣었다고 알려요','✅ 3마리' in await txt(),await txt())
        body='\n'.join(x[0]+x[1] for x in SENT);check('고객 이름·전화·동물 이름·담당자는 안 보내요',not any(w in body for w in(OWN,TEL,VET,'초코','나비','보리','푸들','정상')),body[:300])
        disk=''.join(open(os.path.join(HOMED,'iv-import',f),encoding='utf-8').read() for f in os.listdir(HOMED+'/iv-import'));check('서버 PC 파일에도 없어요 · 원래 기록은 그대로',not any(w in disk for w in(OWN,TEL,VET,'초코')) and len(open(HOMED+'/rx-history/700.jsonl').read().splitlines())==1)
        B=await build(700);M={k:{x['d']:x for x in v} for k,v in B['M'].items()};d=D(400)
        check('지난 검사가 그래프로 · 인투벳 이름도 알아봐요',M['crea'][d]['v']==2.1 and M['phos'][d]['v']==5.5 and M['alb'][d]['v']==3.1 and M['hct'][d]['v']==33 and '인투벳 엑셀' in M['crea'][d]['src'],M)
        check('총칼슘에 이온화 칼슘이 안 섞여요',M['ca'][d]['v']==10.2,M['ca'])
        check('같은 날이면 검사 장비 값이 먼저',M['crea'][D(20)]['v']==2.4,M['crea'])
        check('코르티솔: 장비 기록이 있는 날은 엑셀 값을 안 더해요',M['cort'][D(20)]['v']==2 and D(20) not in M['cort2'] and M['cort'][D(300)]['v']==1.5 and M['cort2'][D(300)]['v']==8.1,[M['cort'],M['cort2']])
        check('체중은 총량으로 셈하고 CCECAI에는 안 써요',M['wt'][d]['v']==10 and M['wt'][d]['p']<1.5,M['wt'])
        R={x['n']:{s['d']:s for s in x['s']} for x in B['R']};check('지난 처방: 용량·일수 · 같은 날은 처방전이 먼저',R['텔미사르탄'][d]['v']==1 and R['텔미사르탄'][d]['days']==140 and R['파모티딘'][d]['v']==1 and R['텔미사르탄'][D(20)]['v']==2,R)
        J={x['n']:{e['d']:e for e in x['ev']} for x in B['J']};fl=J['피하수액'][d];check('피하수액은 손으로 넣은 양이 먼저 · 1회',fl['cc']==100 and fl['c']==1 and fl['src'].startswith('손') and '엑셀' in fl['src'],fl)
        mj=[v for k,v in J.items() if k!='피하수액'][0][D(20)];check('주사는 이름과 날짜만(용량 안 적음)',mj['tx']=='' and mj['src']=='인투벳 엑셀',mj)
        # 또 넣어도 그대로 → 되돌리기
        await pick(LAB,RX);await go();B2=await build(700);check('같은 엑셀을 또 넣어도 그대로예요',json.dumps(B2['M'])==json.dumps(B['M']) and json.dumps(B2['R'])==json.dumps(B['R']) and json.dumps(B2['J'])==json.dumps(B['J']))
        await pick(NUM);await go();B3=await build(700);check('숫자·날짜 번호로 저장된 엑셀, 칸 주소가 없는 엑셀도 읽어요',{x['d']:x['v'] for x in B3['M']['bun']}.get(D(50))==44.5,B3['M'].get('bun'))
        SV['fail']=len(SENT)+0;await pick(xlsx('one.xlsx',[LH,L('700','초코','51',D(77),'09:00:00',NX,'ALT','61','U/L')]));await go();check('넣다가 실패하면 알려요','⚠' in await txt() and '다시 눌러' in await txt(),await txt())
        rq('POST','/iv?b=half1','\t'.join(['lab','700',D(77),'09:00:00','NX','ALT|61|U/L|1|2']));B4=await build(700);check('끝까지 안 간 묶음은 안 보여요','alt' not in B4['M'],B4['M'].get('alt'));SV['fail']=-1
        while await pg.locator('[data-act=xlundo]').count():
            n=await pg.locator('[data-act=xlundo]').count();await pg.locator('[data-act=xlundo]').first.click();await pg.wait_for_function(f"!XL.busy&&document.querySelectorAll('[data-act=xlundo]').length<{n}",timeout=15000)
        B5=await build(700);check('모두 되돌리면 원래 기록만 남아요',list(B5['M'])and D(400) not in {x['d'] for x in B5['M'].get('crea',[])} and {x['d'] for x in B5['M']['crea']}=={D(20)},B5['M'])
        await pick(LAB,RX);await go();check('되돌린 뒤 다시 넣어도 보여요',D(400) in {x['d'] for x in (await build(700))['M']['crea']})
        # 처치내역
        n0=len(SENT);await pick(TXX,TXX);t=await txt();tx=await pg.evaluate("[XL.o.tx1,XL.o.tx0,XL.o.can,XL.o.bad]")
        check('처치내역: 주사·수액만 고르고 주사료·주사기·검사·백신·상담은 안 넣어요',set(tx[0])=={'피하수액','피하수액-120cc','Maropitant Inj.','다베포이에틴 주사'} and {'피하주사료','주사기 3cc','덱사메타손 억제검사','스케일링','종합백신 주사'}<=set(tx[1]) and tx[2]==4 and tx[3]==2,tx)
        check('어느 칸을 읽었는지 보여 줘요','번호=동물번호 · 날짜=처치일자 · 처치=처치명 · 수량=수량 · 경로=Rt' in t,t)
        if OUT: await pg.screenshot(path=OUT+'/ivxls_tx.png')
        await go();body='\n'.join(x[0]+x[1] for x in SENT[n0:]);check('처치도 고객·동물·담당자와 안 넣는 줄은 안 보내요','tx\t700' in body and not any(w in body for w in(OWN,TEL,VET,'초코','스케일링','상담','10000')),body)
        B6=await build(700);J={x['n']:{e['d']:e for e in x['ev']} for x in B6['J']};f=J['피하수액'];check('하루 두 번 한 수액은 2회 300cc · 같은 파일을 두 번 골라도 그대로 · 양은 지어내지 않아요',f[D(390)]['c']==2 and f[D(390)]['cc']==300 and f[D(385)]['cc'] is None and f[D(385)]['tx']=='양 모름',f)
        mj=[v for k,v in J.items() if D(20) in v and k!='피하수액'];check('처방 엑셀에도 있는 주사는 한 번으로 세요',len(mj)==1 and mj[0][D(20)]['c']==1 and '인투벳 처치' in mj[0][D(20)]['src'] and '인투벳 엑셀' in mj[0][D(20)]['src'],mj)
        check('조혈 주사도 들어와요',any(D(380) in v for k,v in J.items() if '다베' in k),J);check('넣은 기록에 처치 줄 수','처치 5줄' in await txt(),await txt())
        await pick(TXB);await go();B7=await build(700);check('칸 이름이 달라도(환축번호·일자·Treatment) 읽어요',any(e['d']==D(370) for x in B7['J'] for e in x['ev']),B7['J'])
        await pick(TXI);tx=await pg.evaluate("[XL.o.tx1,XL.o.tx0]");check('인투벳 모양(TX·Qty·Unit): 약 이름 없는 주사 항목은 비용이라 빼고 체중 구간은 떼요',tx==[{'피하수액':1,'처치-피하수액':1,'주사-Darbepoetin':1,'주사-면역조절주사(사이토포인트, 30ml, 9.2~13.6kg)':1},{'진찰비':2,'내복약-1일':1,'주사-피하/근육주사':1,'외용제-소독제,연고':1,'처방-피하수액(자택)':1,'주사-항구토제':1,'주사-진통소염제':1,'마취-주사':1,'고부가약-Cobalaplex(B12)-1T':1}],tx)
        await go();B8=await build(700);e=[e for x in B8['J'] if x['n']=='피하수액' for e in x['ev'] if e['d']==D(360)];check('수량 단위가 회면 cc로 읽지 않아요',len(e)==1 and e[0]['cc'] is None and e[0]['tx']=='양 모름 · 수량 12회',e)
        JN={x['n'] for x in B8['J'] if any(e['d']==D(358) for e in x['ev'])};check('앞의 분류 말을 떼고 같은 약으로 모아요',JN=={'피하수액','다베포이에틴','사이토포인트'},JN)
        big=os.path.join(TMP,'big.xlsx');BR=[IH]+[IT(D(350),'진찰비(~10kg)')]*65533+[IT(D(350),'처치-피하수액')];await pick(xlsx('big.xlsx',BR,mode='inline'));t=await txt();check('6만 5천 줄에서 끝난 파일은 잘렸을 수 있다고 알려요','잘렸을 수 있어요' in t and 'big.xlsx' in t,t)
        await pick(TXN);t=await txt();check('수납 엑셀은 처치로 안 봐요 · 칸 제목을 보여 줘요','수납항목' in t and '아무것도 넣지 않았어요' in t and await pg.locator('[data-act=xlgo]').count()==0,t)
        # 화면: 자동으로 들어온 약·주사에 출처
        await pg.evaluate("cmClose();ST.chronic={v:{'700':{nm:'초코',sp:'dog',dz:'ckd'}}};cmOpen('700')");await pg.wait_for_function("CM.D");check('자동 기록 목록에 인투벳 엑셀이라고 적혀요','인투벳 엑셀' in await pg.evaluate("document.querySelector('#cmE').textContent"))
        if OUT: await pg.screenshot(path=OUT+'/ivxls_chronic.png')
        await pg.evaluate("cmClose()")
        # 입원/호텔
        await pg.evaluate("xlOpen()");await pick(ROS,LAB,RX);t=await pg.inner_text('#xlR')
        check('견주기: 같은 아이는 빼고 다른 것만','초코' in t and '나비' not in t and '카드와 같은 아이 1마리' in t,t)
        check('이름만 맞은 아이는 확인하라고 · 번호 모르는 아이는 못 만들어요','두리' in t and '이름만 맞춰' in t and '몽실' in t and '몰라요' in t and await pg.locator('#xlR [data-act=xladd]').count()==1,t)
        check('케어 노트에만 있는 카드는 보여 주기만','만두' in t and '명단에 없어요' in t)
        if OUT: await pg.locator('#xlR').scroll_into_view_if_needed();await pg.screenshot(path=OUT+'/ivxls_roster.png')
        await pg.click('#xlR [data-act=xlcat][data-id=p1]');await pg.wait_for_timeout(300);await pg.click('#xlR [data-act=xladd]');await pg.wait_for_timeout(600)
        C={x['name']:x for x in await pg.evaluate("S.p.care")};check('누르면 구분이 바뀌고 카드가 생겨요 · 다른 카드는 그대로',C['초코']['category']=='입원' and C['보리']['category']=='호텔' and C['보리']['chartNo']=='703' and C['두리']['category']=='외래' and '만두' in C and len(C)==5,C)
        await pick(ROSOLD,LAB,RX);t=await pg.inner_text('#xlR');check('어제 저장한 명단은 보기만','보기만' in t and await pg.locator('#xlR [data-act=xlcat],#xlR [data-act=xladd]').count()==0,t)
        # 고객번호로 맞추기 (동물번호가 없는 명단만 있을 때)
        cu=await pg.evaluate('''()=>{const K=S.p.care,T=todayStr(),c=(id,name,category,cust)=>({id,name,category,cust,chartNo:"9"+id.replace(/\\D/g,""),species:"dog",logs:[]});
          S.p.care=[c("c1","초코","외래","11"),c("c2","초코","외래","22"),c("c3","보리","외래",""),c("c4","두리","외래","44"),c("c5","콩이(2)","외래","55"),c("c6","밤이","외래","66"),c("c7","별이","외래","77")];
          const R=(cn,nm,q)=>({cn,nm,q,d:T,x:T}),o={id:{},ros:[R("0011","초코","입원"),R("33","보리","호텔"),R("99","두리","입원"),R("55","콩이","호텔"),R("66","달이","입원"),R("77","별이","외래x")],rosF:1},
          L=xlCmp(o).L.map(r=>[r.nm,r.p?r.p.id:"",r.sure,!!r.diff,r.near,!!r.many]);o.ros=[R("77","별이","입원"),R("77","별이","호텔")];const tw=xlCmp(o).L.map(r=>[r.sure,r.many]);
          o.ros=[R("11","초코","입원"),R("99","두리","외래")];const h=xlRos(o);S.p.care=K;return{L,tw,h}}''')
        W={x[0]:x[1:] for x in cu['L']};check('이름이 같은 두 마리도 고객번호로 맞는 카드를 찾아요',W['초코']==['c1',True,False,False,False],W)
        check('고객번호가 없으면 이름만 · 다르면 다른 아이일 수 있다고',W['보리']==['c3',False,False,False,False] and W['두리'][:3]==['c4',False,True],W)
        check('이름이 조금 다르면 물어보고, 같은 고객의 다른 아이는 안 이어요',W['콩이']==['c5',False,False,True,False] and W['달이'][0]=='',W)
        check('같은 고객·같은 이름이 두 줄이면 고르지 않아요',cu['tw']==[[False,True],[False,True]],cu['tw'])
        check('화면에는 번호로 확인했다고만 · 고객번호가 다른 줄은 버튼 없음','✓ 번호로 확인' in cu['h'] and '고객번호가 달라요' in cu['h'] and cu['h'].count('data-act="xlcat"')==1,cu['h'])
        SV['old']=True;await pg.evaluate("xlOpen()");await pg.wait_for_function("XL.no");check('서버 PC가 옛 버전이면 알려요','새 버전이 아니에요' in await txt(),await txt());SV['old']=False
        m=await op(390,844,True);await m.evaluate("xlOpen()");await m.set_input_files('#xlF',[LAB,RX,ROS]);await m.wait_for_function("!XL.busy&&XL.o");w=await m.evaluate("[document.querySelector('#cmS').scrollWidth-document.querySelector('#cmS').clientWidth,document.documentElement.scrollWidth-innerWidth]");check('폰에서 옆으로 안 넘쳐요',max(w)<=1,w)
        if OUT: await m.screenshot(path=OUT+'/ivxls_phone.png')
        await b.close()
    check('화면 오류 없음',not errs,errs);print('errors',errs)
    print('ALL OK' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
if not pw: print('SKIP pwsh 없음');sys.exit(0)
asyncio.run(main())
