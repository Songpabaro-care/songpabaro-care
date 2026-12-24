# 💧 수액 속도를 바꾸거나 새 백을 걸면: 기록이 남고(수의 처치 쪽) 처치 이름의 속도도 같이 바뀌는지 · 백에 섞은 CRI 용량·K 주입 속도 확인 · 남은 양만 고치면 기록 없음
import asyncio,re,json,time
src=open('/home/claude/songpabaro-care/tests/lis_t.py',encoding='utf-8').read()
exec(src[:src.index('async def main():')])
from playwright.async_api import async_playwright
errs=[]
def ck(n,c,x=''):
    print(('PASS ' if c else 'FAIL ')+n+('' if c else f'  ← {x}'))
    if not c: errs.append(n)
# crV 50=시린지 CRI, 500=수액백에 섞기 · ask=확인창마다 할 대답(기본값 확인창은 늘 '예')
RUN="""({crV,kcl,to,left,ask,bw})=>{const p=find('care','h1');p.logs=[];p.tasks=[];p.bw=bw||'5';S.rxBw={};S.tkId='h1';const Q=[];window.confirm=m=>{if(/기본값/.test(m))return true;Q.push(m);return ask!==false};
 S.fx={t:0,b:500,rate:"",mlh:"",add:{3:!!kcl},adv:kcl?{3:String(kcl)}:{},cri:{1:true},crv:{},mix:false,mx:{},crV};fxGo(p);const f=()=>find('care','h1'),t=()=>f().tasks.find(x=>x.fl),n0=f().logs.length;let a=[String(left==null?320:left),String(to)];window.prompt=()=>a.shift();
 const act=(k,o)=>{const b=document.createElement('button');b.dataset.act=k;b.dataset.id='h1';b.dataset.t=t().id;document.body.appendChild(b);b.click();b.remove()};act('fxfix');const q=f(),r={q:Q,n:q.logs.length-n0,log:q.logs[0].text,kind:logKind(q.logs[0]),fx:t().name,cri:(q.tasks.find(x=>x.fxi!=null)||{}).name,mlh:t().fl.mlh,left:t().fl.left};
 a=['500'];act('fxbag');r.bag=f().logs[0].text;r.bagk=logKind(f().logs[0]);r.first=f().logs[f().logs.length-1].text;r.firstk=logKind(f().logs[f().logs.length-1]);tDone(f(),t().id);r.chk=f().logs[0].text;r.chkk=logKind(f().logs[0]);r.vet=careChart(f(),careRows(f(),'all','vet'),'vet');return r}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        DB.clear();DB.update({"admins":{},"devices":{"UIDtest99ZZ":{"name":"처치실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"푸스","species":"dog","category":"입원","chartNo":"8985","bw":"5","logs":[]}}}}})
        ctx=await b.new_context(viewport={'width':1300,'height':900},locale='ko-KR',timezone_id='Asia/Seoul');pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/songpabaro-care/index.html?screen=clinic',wait_until='domcontentloaded');await pg.wait_for_timeout(2300)
        run=lambda **k:pg.evaluate(RUN,k)
        r=await run(crV=50,to=20)
        ck('속도를 바꾸면 "12.5 → 20mL/h" 기록이 남음',r['n']==1 and r['log'].startswith('✓ 💧 수액 속도 12.5 → 20mL/h (남은 양 320mL) · 처치: ') and r['mlh']==20 and r['left']==320,r)
        ck('처치 이름의 속도도 같이 → 다음 수액 확인 기록이 새 속도로 들어감','500mL 20mL/h' in r['fx'] and '500mL 20mL/h' in r['chk'] and '12.5' not in r['chk'],r)
        ck('시린지로 거는 CRI는 그대로 · 묻지 않음','CRI 3mL/h (5mcg/kg/min' in r['cri'] and r['q']==[],r)
        ck('건 것·속도 바꾼 것·새 백은 수의 처치, 수액 확인은 간호 기록',[r['firstk'],r['kind'],r['bagk'],r['chkk']]==['vet','vet','vet','nurse'] and '새 수액 백 500mL 걸음 (20mL/h)' in r['bag'],r)
        ck('수의사 몫으로 복사하면 처방 → 속도 바꿈 → 새 백이 모두 있고 확인은 없음',all(x in r['vet'] for x in ['수액 처방 (체중 5kg)','도부타민 CRI 3mL/h','수액 속도 12.5 → 20mL/h','새 수액 백 500mL']) and '수액 확인' not in r['vet'],r['vet'])
        r=await run(crV=50,to=12.5,left=300);ck('남은 양만 고치면 기록도 이름도 그대로',r['n']==0 and r['left']==300 and '500mL 12.5mL/h' in r['fx'],r)
        r=await run(crV=500,to=20)
        ck('백에 섞은 CRI가 있으면 바뀌는 용량을 보여 주고 물어봄',len(r['q'])==1 and '도부타민 5 → 8mcg/kg/min' in r['q'][0] and '12.5 → 20mL/h' in r['q'][0],r['q'])
        ck('CRI 이름의 속도·용량도 같이 바뀌고 기록에 남음','CRI 20mL/h (8mcg/kg/min · 0.12mg/mL' in r['cri'] and '섞은 CRI 도부타민 5 → 8mcg/kg/min' in r['log'],r)
        r=await run(crV=500,to=20,ask=False);ck("'취소'를 누르면 아무것도 안 바뀜",r['n']==0 and r['mlh']==12.5 and 'CRI 12.5mL/h (5mcg/kg/min' in r['cri'],r)
        r=await run(crV=50,to=50,kcl=60);ck('백에 KCl이 있고 K 주입이 0.5 mEq/kg/h를 넘으면 물어봄',len(r['q'])==1 and '0.6 mEq/kg/h' in r['q'][0] and r['n']==1,r)
        r=await run(crV=50,to=20,kcl=20);ck('넘지 않으면 묻지 않음',r['q']==[] and r['n']==1,r)
        # 여럿이 쓰는 기기: 기록에 이름이 남으므로 먼저 누가 했는지 물음 (새 백 걸음과 같게)
        ck('여럿이 쓰는 기기에서는 이름부터 고름',await pg.evaluate("()=>WHO_ACTS.has('fxfix')&&WHO_ACTS.has('fxbag')"))
        await b.close()
    print('errors',errs)
asyncio.run(main())
