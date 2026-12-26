# 💊 약물 설정의 참고 범위와 처방 용량 경고: 설정에서 저장만 눌러도(미리 채워진 기본 글) 경고 기준이 안 바뀌는지 · 직접 고친 범위만 쓰는지 · 고양이/먹는 약 기준은 지키는지 · 🐱 고양이 멜록시캄 3일치부터 ⚠
# 옛 앱과 견줄 때: APP=http://localhost:8123/<옛 파일>.html python3 tests/rxhosp_t.py
import json,re,asyncio,os,sys,time
sys.argv=[sys.argv[0]]
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'rxscan_t.py'),encoding='utf-8').read().split('\nasync def main():')[0]
exec(src)
APP=os.environ.get('APP','http://localhost:8123/index.html')
NAMES=["cefazolin","cefotaxime","amoxicillin","clavamox","ampicillin","enrofloxacin","metronidazole","famotidine","metoclopramide","maropitant","ondansetron","tramadol","meloxicam","butorphanol","dexamethasone","prednisolone","vitamin k1"]
DOSES=[.02,.04,.05,.1,.15,.2,.3,.4,.5,.7,1,1.5,2,2.5,3,4,5,6,8,10,12.5,15,20,25,30,40,60,90]
GRID="""([N,D])=>{const o={};for(const n of N)for(const cat of [false,true])for(const rt of ['PO','IV','SC',''])for(const d of D){const j=rxsJudge({name:n,line:n,unit:'mg/kg',d,st:50,fq:1,days:3,tot:1,dq:String(d),tq:'1',route:rt},5,cat);o[[cat?'고양이':'개',n,rt||'경로 못 읽음',d].join(' ')]=j.lv+' '+j.msg}return o}"""
J="""([n,d,rt,cat,fq,u])=>{const j=rxsJudge({name:n,line:n,unit:u||'mg/kg',d,st:50,fq:fq||1,days:1,tot:1,dq:String(d),tq:'1',route:rt},5,!!cat);return [j.lv,j.msg]}"""
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장 PC","ok":True}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=(__import__('glob').glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0],args=['--no-sandbox']);errs=[]
        ctx=await b.new_context(viewport={"width":1280,"height":760});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await pg.route(re.compile(r'^https://'),handle)
        async def load():
            await pg.goto(APP,wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        async def j(*a): return await pg.evaluate(J,list(a))
        await load();room=lambda:DB.setdefault('rooms',{}).setdefault(code,{});code=await pg.evaluate("S.code")
        # ---- 1) 저장한 적 없는 병원 = 기준
        ok('저장한 적 없음: 설정이 비어 있음',await pg.evaluate("!rxCfg().ok"))
        base=await pg.evaluate(GRID,[NAMES,DOSES]);ok('16개 약이 모두 기준표에 있음(판정됨)',not any('기준 범위가 없어' in v for v in base.values()),len(base))
        shown=await pg.evaluate("RX_DEF.map(x=>rgOf(x))")
        # ---- 2) 옛 앱에서 그냥 [확인하고 저장]만 누른 병원: 기본 글이 범위 칸에 저장돼 있음
        room()['drugs']=await pg.evaluate("()=>({list:RX_DEF.map(x=>({...x,rg:(RX_RG[x.n]||'').slice(0,60)})),ok:true,by:'원장 PC',at:Date.now(),seen:RX_DEF.map(x=>x.n),log:[]})")
        await load()
        ok('기본 글이 저장된 설정을 읽음(16개)',await pg.evaluate("rxCfg().ok&&rxCfg().list.filter(x=>x.rg).length")==16)
        sv=await pg.evaluate(GRID,[NAMES,DOSES]);df=[k for k in base if base[k]!=sv[k]]
        ok('저장만 한 병원 = 저장한 적 없는 병원 (모든 약·동물·경로·용량)',not df,f'{len(base)}가지 중 다름 {len(df)} · '+' / '.join(f'{k}: {base[k][:26]} → {sv[k][:26]}' for k in df[:3]))
        r=[await j('tramadol',4,'PO',True,2),await j('enrofloxacin',20,'PO',True),await j('maropitant',2,'PO'),await j('meloxicam',.3,'SC',True),await j('prednisolone',2,'PO')]
        ok('고양이 트라마돌 4 → ⚠ · 고양이 엔로플록사신 20 → ⛔ · 먹는 마로피탄트 2 / 고양이 멜록시캄 0.3 / 프레드니솔론 2 → 정상',[x[0] for x in r]==[1,2,0,0,0],r)
        lv=await pg.evaluate("""()=>rxnInfo({id:'q',no:'1',nm:'나비',ow:'',t:Date.now(),sp:'cat',bw:4,days:3,v:1,items:[{n:'Tramadol 50mg',u:'mg/kg',q:4,qt:0.96,ea:2,dy:3,tt:6,rt:'PO'}]}).lv""") if await pg.evaluate("typeof rxnInfo==='function'") else None
        ok('🔔 처방 알림 쪽도 같은 판정(고양이 트라마돌 4 → 🟠)',lv==1,lv)
        # ---- 3) 새 앱에서 진짜 저장 버튼: 안 고친 기본 글은 저장하지 않음
        room().pop('drugs');await load();await pg.evaluate("rxCfgOpen()");await pg.wait_for_timeout(300)
        ok('설정 창에 안내 한 줄',await pg.evaluate("/고양이 1–2/.test(document.querySelector('#rxS').innerText)"))
        ok('참고 범위 칸은 그대로 기본 글로 채워져 보임',await pg.evaluate("[...document.querySelectorAll('#rxRows [data-rxf=rg]')].map(e=>e.value)")==shown)
        await pg.click('#rxS [data-act=rxcfgsave]');await pg.wait_for_timeout(700);d=room().get('drugs') or {}
        ok('저장됨 · 안 고친 범위 글은 비어 있음',len(d.get('list',[]))==16 and not [x for x in d['list'] if x.get('rg')],[x.get('rg') for x in d.get('list',[])][:3])
        ok('용량·농도·간격·경로는 그대로 저장',[[x[k] for k in 'ndcfr'] for x in d.get('list',[])]==await pg.evaluate("RX_DEF.map(x=>[x.n,x.d,x.c,x.f,x.r])"))
        ok('주사 처방 화면의 참고 범위 글은 그대로 보임',await pg.evaluate("rxCfg().list.map(x=>rgOf(x))")==shown)
        await load();ok('저장 뒤 새로 열어도 경고 기준이 같음',await pg.evaluate(GRID,[NAMES,DOSES])==base)
        # ---- 4) 직접 고친 범위는 그대로 씀
        await pg.evaluate("rxCfgOpen()");await pg.wait_for_timeout(300)
        async def put(n,f,v): await pg.fill(f'#rxRows [data-rxr="{await pg.evaluate("n=>rxCfg().list.findIndex(x=>x.n===n)",n)}"] [data-rxf={f}]',v)
        await put('트라마돌','rg','3–4 mg/kg q12h · 고양이 0.5–1 q12h');await put('엔로플록사신','rg','5–10 mg/kg q24h');await put('파모티딘','rg','0.5–0.8 mg/kg q12h');await put('세레니아(마로피탄트)','rg','1–1.5 mg/kg q24h');await put('세파졸린','c','50')
        await pg.click('#rxS [data-act=rxcfgsave]');await pg.wait_for_timeout(700);d=room()['drugs']
        ok('고친 네 약만 범위 글이 저장됨',sorted(x['n'] for x in d['list'] if x.get('rg'))==sorted(['트라마돌','엔로플록사신','파모티딘','세레니아(마로피탄트)']))
        ok('변경 기록에 바뀐 다섯 가지만',len(d['log'][-1]['chg'])==5 and any('트라마돌 참고 범위' in c for c in d['log'][-1]['chg']),d['log'][-1]['chg'])
        await load()
        r=await j('tramadol',5,'PO');ok('개 트라마돌 5: 병원 범위 3~4로 봄',r[0]==1 and '3~4' in r[1] and '병원 설정' in r[1],r)
        r=await j('tramadol',1.5,'PO',True);ok('고양이 트라마돌 1.5: "고양이 0.5–1"로 봄',r[0]==1 and '0.5~1' in r[1] and '병원 설정' in r[1],r)
        r=await j('enrofloxacin',8,'PO',True);ok('고양이 글을 안 적으면 기준표의 고양이 범위를 지킴(엔로플록사신 8 → ⚠ · 2.5~5)',r[0]==1 and '병원 설정' not in r[1],r)
        r=await j('enrofloxacin',15,'PO');ok('개 엔로플록사신 15: 병원 범위 5~10으로 봄',r[0]==1 and '병원 설정' in r[1],r)
        r=await j('famotidine',1,'PO');ok('먹는 약 기준이 따로 없는 약은 먹는 약 처방에도 고친 범위를 씀(파모티딘 1)',r[0]==1 and '병원 설정' in r[1],r)
        r=[await j('maropitant',4,'PO'),await j('maropitant',2,'SC')];ok('주사로 고친 범위는 기준표에 먹는 약 범위가 따로 있으면(마로피탄트) 주사에만',r[0][0]==0 and '병원 설정' not in r[0][1] and r[1][0]==1 and '병원 설정' in r[1][1],r)
        r=await j('cefazolin',5,'IV',False,1,'ml');ok('mL 처방은 설정의 농도(50 mg/mL)로 계산: 5mL×50÷5kg = 50 mg/kg',r[0]==1,r)
        # ---- 5) 그 밖의 글
        SET="L=>{ST.drugs={v:{list:L,ok:true,by:'원장 PC',at:1,seen:RX_DEF.map(x=>x.n),log:[]},got:true}}"
        X=lambda n,rg,r='IV':{"n":n,"d":1,"c":10,"f":"BID","r":r,"i":0,"rg":rg}
        await pg.evaluate(SET,[X('세레니아','1 mg/kg q24h · 최대 5일','SC'),X('PDS(프레드니솔론)','0.5–2 mg/kg q24h'),X('비타민 K1','2.5–5 mg/kg q12h','SC')])
        r=[await j('maropitant',2,'SC'),await j('prednisolone',.2,'PO'),await j('vitamin k1',3,'SC')];ok('약 이름만 바꾼 줄·예전 기본 글도 안 고친 것으로 봄',not any('병원 설정' in x[1] for x in r),r)
        await pg.evaluate(SET,[X('세레니아(마로피탄트)','1 mg/kg q24h · 최대 5일','SC'),X('세레니아 정','1.5–3 mg/kg q24h','PO')])
        r=[await j('maropitant',4,'PO'),await j('maropitant',2,'SC')];ok('먹는 약으로 따로 적은 줄은 먹는 약 처방에만 (주사는 기준표 1~2 그대로)',r[0][0]==1 and '1.5~3' in r[0][1] and r[1][0]==0 and '1~2' in r[1][1] and '병원 설정' not in r[1][1],r)
        await pg.evaluate(SET,[X('엔로플록사신','5–20 mg/kg q24h · 고양이 2 이하'),X('메트로니다졸','10–15 mg/kg q12h · 고양이 62.5 mg/cat')])
        r=[await j('enrofloxacin',3,'PO',True),await j('enrofloxacin',1,'PO',True),await j('metronidazole',12,'PO',True)];ok('"고양이 2 이하" = 0~2 · 마리당(mg/cat) 글은 mg/kg으로 안 읽음',r[0][0]==1 and '0~2' in r[0][1] and r[1][0]==0 and r[2][0]==0,r)
        # ---- 6) 🐱 고양이 멜록시캄은 3일치부터 용량과 상관없이 ⚠ (12/27 코드맨 "고양이 3일")
        await pg.evaluate("()=>{ST.drugs={v:null,got:true};RXV.cache.clear()}")
        D="([o,sp])=>{const r=rxsJudge({name:'meloxicam',line:'',unit:'mg/kg',d:.05,st:1.5,fq:1,days:1,tot:1,dq:'0.05',tq:'1',route:'PO',...o},4,sp!=='dog');return [r.lv,r.msg]}"
        async def m(o,sp='cat'): return await pg.evaluate(D,[o,sp])
        r=[await m({'days':n}) for n in (1,2,3,5,0)];ok('고양이 멜록시캄 0.05: 1·2일 조용 · 3·5일 ⚠ · 일수를 모르면 조용',[x[0] for x in r]==[0,0,1,1,0] and '고양이에게 3일치예요' in r[2][1] and '기준' in r[2][1],r)
        r=[await m({'d':.1,'days':7},'dog'),await m({'name':'carprofen','d':2,'days':7})];ok('개 멜록시캄 7일·고양이의 다른 약은 그대로',[x[0] for x in r]==[0,0],r)
        r=[await m({'d':.9,'days':5}),await m({'d':.4,'days':1}),await m({'d':.4,'days':5})];ok('용량도 많으면 더 높은 쪽으로(⛔는 ⛔ 그대로, 두 가지를 다 적음)',[x[0] for x in r]==[2,1,1] and all('일치예요' in x[1] and ('배예요' in x[1] or '많아요' in x[1]) for x in (r[0],r[2])),r)
        r=[await m({'unit':'ml/kg','days':5}),await m({'unit':'ml/kg','days':2}),await m({'unit':'mg/cat','days':5})];ok('용량을 못 보는 줄(mL/kg·mg/cat)도 3일치부터 ⚠',[x[0] for x in r]==[1,-1,1],r)
        V="""([o,i])=>{const r={id:'m'+Math.random(),no:'1',nm:'나비',ow:'',t:Date.now(),sp:'cat',bw:4,days:5,v:1,items:[{n:'Meloxicam 1.5mg/ml',q:.05,u:'mg/kg',dy:1,tt:5,rt:'PO',qt:1,ea:1,...i}],...o};return [rxvRows(r)[0].days,rxvJudge(r)[0].lv,rxnInfo(r).all.some(t=>/일치예요/.test(t))]}"""
        r=[await pg.evaluate(V,[o,i]) for o,i in (({},{}),({'days':7},{'tt':1}),({},{'tt':None}),({'days':2},{'tt':2}),({'sp':'dog'},{}))]
        ok('처방 화면·🔔 알림도 같음 · 며칠치는 그 약의 총 횟수÷하루 횟수로(7일 처방 속 1회짜리는 1일치), 없으면 처방 일수',r==[[5,1,True],[1,0,False],[5,1,True],[2,0,False],[5,0,False]],r)
        print('\n'.join(LOG));print('errors',errs);await b.close()
asyncio.run(main())
if any(x.startswith('FAIL') for x in LOG): sys.exit(1)  # 실패하면 자동 테스트도 빨갛게
