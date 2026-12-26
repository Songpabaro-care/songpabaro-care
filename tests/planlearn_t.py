# 🧠 인투벳 Plan 기억하기: 앱이 못 맞춘 줄을 한 번 알려 주면, 하루 종일 켜 둔 다른 PC도 새로고침 없이 그다음부터 저절로 고름 · 잊기 · 앱 규칙이 먼저 · 비슷한 글자는 짐작 안 함
#    기억하면 안 되는 줄(이름 앞부분만 읽힌 줄·한 줄에 검사 여러 개·앱이 일부러 안 고르는 키트) · 강아지/고양이 키트 따로 · 저장이 안 되면 분명히 알림
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/planlearn_t.py (실시간으로 밀어 주는 가짜 서버는 lagsync_t.py 것을 씀)
import json,re,asyncio,time,sys
src=open('tests/lagsync_t.py',encoding='utf-8').read().split('\nasync def 연달아')[0];exec(src)
class LW(World):
    st=200
    async def handle(s,route,who):
        r=route.request
        if r.method in('PUT','PATCH','DELETE') and '/config/' in r.url:
            s.W.append((r.method,r.url.split('?')[0].split('/songpa-baro-care')[-1],json.loads(r.post_data or 'null')))
            if s.st!=200: return await (route.abort() if s.st==0 else route.fulfill(status=s.st,headers=H,json={'error':'Permission denied'}))
        return await super().handle(route,who)
A,B,C="검사-일역-코르E졸","검사-초음파-간이(단일장기)","검사-키트-ㅁㅁ.[Ag]/#1$ 50%"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');w=LW(b);w.W=[]
        w.DB['rooms']['songpa-baro-care']={"care_patients":{"h1":{"id":"h1","name":"두부","chartNo":"7001","species":"dog","category":"입원"},"h2":{"id":"h2","name":"나비","chartNo":"7002","species":"cat","category":"입원"}},"config":{"sync":{"mode":"lis"}}}
        g,h=await w.open(2)
        for x in (g,h): x.set_default_timeout(6000);await x.evaluate("window.__loaded=1")
        PM=lambda:w.get(ROOM+'/config/planm') or {}
        # rows = 이름 글자, 또는 칸 여러 개 [(x,글자),…] · qx = 수량 칸 자리(없으면 0)
        async def plan(g,rows,pet='두부',no='7001',qx=500):
            await g.evaluate("""([N,pet,no,qx])=>{S.planWait=Date.now();planHandle('SBPLAN:'+JSON.stringify({v:2,t:Date.now(),qx,pet,nums:[no],rows:N.map((n,i)=>({y:40+i*20,c:[...(Array.isArray(n)?n.map(([x,t])=>({x,t})):[{x:120,t:n}]),{x:330,t:'회'},{x:500,t:'1'},{x:640,t:'35,000'},{x:760,t:'김수의'}]}))}))}""",[rows,pet,no,qx]);await g.wait_for_timeout(120)
        T=lambda g:g.evaluate("$('.qplr').textContent");sel=lambda g:g.evaluate("[...Q.sel]");toast=lambda g:g.evaluate("$('#toast').textContent");cnt=lambda g:g.evaluate("$('#qCnt').textContent")
        can=lambda g:g.evaluate("[...document.querySelectorAll('[data-act=plmteach]')].map(b=>b.parentElement.textContent.replace('(못 맞춤) ','').replace(' 🧠 알려 주기',''))")
        chip=lambda g,v:g.click(f'#qTests [data-act=qtest][data-v="{v}"]')
        async def teach(g,v,i=0): await g.click(f'#qTests [data-act=plmteach] >> nth={i}');await chip(g,v);await g.wait_for_timeout(450)
        # ── 어떤 줄에 단추가 나오나
        await plan(g,["진찰비(~10kg)",A,B,"검사-혈액-SDMA","검사-일역-이상한것 1 35,000 원장"]);t=await T(g);x=await can(g)
        ok('못 맞춘 줄에만 알려 주기 단추 (부위 확인 줄·맞춘 줄·가격까지 붙어 읽힌 줄에는 없음)',x==[A] and '못 맞춘 줄 2개' in t,(x,t))
        no=["검사-키트-CPV Ag+CCV Ag+Giardia Ag,강아지트리플","검사-키트-트리플","검사-키트-항체가(파보,홍역)","검사-PCV","검사-혈액-","검사-혈액","검사-일역(털청)-","검사-요검사","검사-혈액-종합 10종","검사-호르몬"]
        await plan(g,no);x=await can(g);t=await T(g);ok('기억하면 안 되는 줄에는 단추가 없음 (강아지 3종·항체가·PCV·이름 앞부분만 읽힌 줄·종합)',x==[] and f'못 맞춘 줄 {len(no)}개' in t,(x,t))
        await plan(g,[A],qx=0);x=await can(g);ok('수량 칸을 못 찾은 화면에서는 이름이 어디까지인지 몰라 쉼',x==[],x)
        # ── 알려 주기
        await plan(g,["진찰비(~10kg)",A,B,"검사-혈액-SDMA"]);await g.click('[data-act=plmteach]');x=await cnt(g);ok('누르면 무엇을 해야 하는지 위에 보임',A in x and '아래에서 하나 누르면' in x,x)
        await chip(g,'ALT');await g.click('#qTests [data-act=qpanel]');x=(await toast(g),await sel(g));ok('혈청화학·묶음은 기억 대상이 아니라고 알리고 아무것도 안 바뀜','묶음은 기억할 수 없어요' in x[0] and x[1]==['SDMA'] and not w.W and await g.evaluate("Q.teach===0"),x)
        await g.click('#qCnt [data-act=plmteach]');await chip(g,'CRP');ok('그만을 누르면 평소처럼 고르기만',await sel(g)==['SDMA','CRP'] and not w.W and await cnt(g)=='',await sel(g));await chip(g,'CRP')
        await teach(g,'코르티솔');x=w.W[0] if len(w.W)==1 else w.W
        ok('이 줄 하나만 저장 (다른 설정은 안 건드림)',len(w.W)==1 and x[0]=='PATCH' and x[1]=='/config/planm.json' and list(x[2])==['검사-혈액-코르e졸'] and {k:v for k,v in x[2]['검사-혈액-코르e졸'].items() if k in 'xv'}=={'x':A,'v':'코르티솔'} and w.get(ROOM+'/config/sync')=={'mode':'lis'},x)
        t=await T(g);ok('그 검사가 골라지고 줄에 표시 · 알림',await sel(g)==['SDMA','코르티솔'] and f'코르티솔 ← {A} 🧠 기억한 이름 잊기' in t and '🧠 기억한 이름 1개' in t and '기억했어요' in await toast(g),t)
        await g.click('[data-act=qosend]');await g.wait_for_timeout(500);o=w.get(ROOM+'/orders') or {};ok('오더에도 들어감',set(o.get('tests') or [])=={'SDMA','코르티솔'},o)
        # ── 아침부터 켜 둔 다른 PC (새로고침 안 함)
        await plan(h,["검사-털 역 - 코르 E졸","검사-일역-코르E줄"]);t=await T(h);ok('켜 둔 다른 PC에서도 저절로 맞춤 (띄어쓰기·"혈액" 깨진 모양이 달라도) · 한 글자라도 다르면 짐작하지 않음',await sel(h)==['코르티솔'] and '못 맞춘 줄 1개' in t and '🧠 기억한 이름 1개' in t,t)
        await plan(h,[A,"검사-혈액-SDMA"]);ok('다 맞췄어도 기억한 이름을 썼으면 목록을 펼쳐 둠 (잘못된 기억과 [잊기]가 바로 보이게)',await h.evaluate("$('.qplr').open") and await h.is_visible('[data-act=plmdel]'));await plan(h,["검사-혈액-SDMA"]);ok('앱 규칙만으로 다 맞춘 때는 예전처럼 접혀 있음',await h.evaluate("!$('.qplr').open"))
        # ── 이름이 두 칸으로 나뉘어 읽힌 줄
        P=[[(90,"검사-혈액-"),(190,"고르디솔")],[(90,"검사-혈액-"),(190,"다른글자")]];await plan(g,P);x=await can(g);ok('두 칸으로 나뉜 이름은 이어 붙여 보여 줌',x==["검사-혈액-고르디솔","검사-혈액-다른글자"],x)
        await teach(g,'코르티솔');t=await T(g);ok('나뉜 줄을 알려 줘도 다른 혈액 검사 줄은 그대로 못 맞춤',await sel(g)==['코르티솔'] and '못 맞춘 줄 1개' in t and '검사-혈액-고르디솔' in PM() and '검사-혈액-' not in PM(),(t,list(PM())))
        await plan(h,P+[[(90,"검사-혈액-")]]);t=await T(h);ok('다른 PC에서도 그 줄만 맞춤 (앞부분만 읽힌 줄도 안 맞춤)',await sel(h)==['코르티솔'] and '못 맞춘 줄 2개' in t,t)
        await plan(h,[[(90,"검사-조직"),(190,"뷁셿")],"검사-조직"]);x=await can(h);ok('줄표 없이 나뉜 이름도 뒤 칸까지 보여 줌',x==["검사-조직 뷁셿","검사-조직"],x)
        await plan(h,[[(190,"T4"),(90,"검사-혈액-")],[(90,"검사-키트-"),(190,"CPV Ag")],[(90,"검사-혈액(혈청)-"),(200,"Chemistry(항목당)")]]);x=await h.evaluate("[[...Q.sel],Q.chemN]");ok('나뉜 이름도 앱 규칙으로 맞춤 (T4·파보·혈청화학)',x==[['T4','파보'],1],x)
        # ── 앱 규칙이 먼저 · 없어진 검사
        w.write(ROOM+'/config/planm/검사-혈액-sdma',{"x":"검사-혈액-SDMA","v":"CRP"});w.write(ROOM+'/config/planm/검사-낡은기억',{"x":"검사-낡은 기억","v":"없어진 검사"});await h.wait_for_timeout(400)
        await plan(h,["검사-혈액-SDMA","검사-낡은 기억"]);t=await T(h);ok('앱이 아는 이름은 기억보다 먼저 · 없어진 검사는 안 씀',await sel(h)==['SDMA'] and '기억한 이름' not in t and '못 맞춘 줄 1개' in t,t)
        # ── 전염병 키트
        await plan(h,[C,C],'나비','7002');await teach(h,'고양이 트리플');t=await T(h);x=[k for k in PM() if k.endswith('|cat')];ok('같은 글자의 줄은 같이 맞춤 · 못 쓰는 글자(. [ ] / # $ %)도 저장됨',t.count('고양이 트리플 ← ')==2 and x==['검사-키트-ㅁㅁ%2E%5Bag%5D%2F%231%2450%25|cat'] and '고양이일 때' in await toast(h),(t,x))
        await plan(g,[C],'나비','7002');x=await sel(g);await plan(g,[C]);ok('고양이 키트로 알려 준 것은 강아지에게 안 씀 (켜 둔 다른 PC)',x==['고양이 트리플'] and await sel(g)==[] and '못 맞춘 줄 1개' in await T(g),x)
        await teach(g,'파보');await plan(h,[C],'나비','7002');x=await sel(h);await plan(h,[C]);ok('강아지·고양이를 따로 기억',x==['고양이 트리플'] and await sel(h)==['파보'],x)
        M="검사-키트-Fxx Ag+Fyy Ab";n=len(PM());await plan(g,[M],'나비','7002');await teach(g,'범백');x=(await toast(g),await sel(g));ok('A+B처럼 여러 개인 줄을 검사 하나로는 기억하지 않음 · 이번 오더에만 고름','여러 개라 기억하지 않아요' in x[0] and x[1]==['범백'] and len(PM())==n and '못 맞춘 줄 1개' in await T(g),x)
        await teach(g,'FeLV/FIV');await plan(h,[M],'나비','7002');ok('여러 병을 한 번에 보는 칸으로는 기억함',await sel(h)==['FeLV/FIV'],await sel(h))
        # ── 잊기
        await plan(h,[A,"검사-혈액-SDMA"]);await h.click('[data-act=plmdel]');await h.wait_for_timeout(450);t=await T(h);ok('잊기: 다시 못 맞춤 · 고른 것도 빠짐 · 서버에서도 지움',await sel(h)==['SDMA'] and '못 맞춘 줄 1개' in t and '검사-혈액-코르e졸' not in PM(),t)
        await plan(g,[A]);ok('켜 둔 다른 PC도 바로 잊음',await sel(g)==[],await sel(g))
        w.write(ROOM+'/config/planm/검사-혈액-에스디엠',{"x":"검사-혈액-에스디엠","v":"SDMA"});await g.wait_for_timeout(400);await plan(g,["검사-혈액-에스디엠","검사-혈액-SDMA"]);x=await T(g);await g.click('[data-act=plmdel]');await g.wait_for_timeout(450);ok('잊어도 다른 줄이 고른 같은 검사는 안 빠짐','기억한 이름 1개' in x and await sel(g)==['SDMA'] and '못 맞춘 줄 1개' in await T(g),x)
        # ── 저장이 안 될 때
        for st,why in ((0,'인터넷'),(401,'막혀')):
            w.st=st;await plan(h,[A]);await teach(h,'코르티솔');t=await toast(h);ok(f'저장이 안 되면({why}) 이유를 알리고 이번 오더에는 골라 둠 · 기억한 척하지 않음','기억하지 못했어요' in t and why in t and await sel(h)==['코르티솔'] and '못 맞춘 줄 1개' in await T(h) and await h.evaluate("Object.keys(plm()).every(k=>!k.includes('코르'))"),t)
        w.st=200;await h.click('[data-act=plmteach]');await h.evaluate("$('#qom').classList.remove('open');qomOpen(null)");ok('창을 닫았다 열면 알려 주기는 끝남',await h.evaluate("Q.teach===null&&$('#qCnt').textContent===''"))
        ok('두 PC 모두 처음부터 끝까지 새로고침 없이',[await x.evaluate("window.__loaded") for x in (g,h)]==[1,1]);await w.close();await b.close()
    print('\n'.join(OUT));bad=[x for x in OUT if x.startswith('FAIL')];print(f'{len(OUT)-len(bad)}/{len(OUT)} 통과');print('errors',w.errs);sys.exit(1 if bad or w.errs else 0)
asyncio.run(main())
