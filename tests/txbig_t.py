# 🪟 큰 처치 창 + 현황판 칸 보기 왼쪽 동물 카드 (현황판·처치 태블릿을 하나로, 12/27)
#    · 처치 창은 처치 태블릿(옆에 붙는 창)이 아니면 어디서 열든 화면 가득 뜨고, 닫으면 보던 화면·자리 그대로 · 어디서 열든(폰·현황판 카드 보기 [열기] 포함) 📋 처치표 만들기부터
#    · 처치표 만들기: 1시간 넘게 지난 처치는 맨 앞 칸에 빨갛게 당겨 보여서 바로 완료
#    · 현황판 칸 보기: 넓은 화면은 왼쪽이 동물 카드(처치 태블릿 왼쪽 카드와 같은 모양), 좁은 화면은 이름 + 분류 색
#    · 현황판이 기본 화면인 기기(벽 모니터 등)는 큰 창을 5분 동안 안 만지면 닫힘
# `python3 -m http.server 8123` 후 실행 (자료는 모두 가짜) · 화면을 저장하려면 뒤에 폴더 이름
import asyncio,re,sys,time,json
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main(')[0];exec(src)
OUT=sys.argv[1] if len(sys.argv)>1 else ''
NOW=lambda:int(time.time()*1000)
def T(i,n,due,every,**k): return dict({"id":"t%d"%i,"name":n,"due":NOW()+int(due*60000),"every":every,"c":NOW()-36e5*30},**k)
def P(id,nm,sp,c,dx,ts,**k): return dict({"id":id,"name":nm,"chartNo":"10"+id[1:],"species":sp,"breed":"믹스","bw":"3.4","category":c,"dx":dx,"adm":time.strftime("%Y-%m-%d",time.localtime(time.time()-2*86400)),"logs":[],"tasks":ts},**k)
def seed():
    DB.clear();DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"처치실 태블릿","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
     "h1":P("h1","초코","dog","입원","췌장염",[T(1,"세파졸린 IV 0.3mL (22mg/kg SID)",-200,24),T(2,"심박수 측정",-200,4),T(3,"귀 세정",40,24)]),
     "h2":P("h2","나비","cat","입원","당뇨",[T(4,"드레싱",-20,24),T(5,"체온 측정",100,6)]),
     "h3":P("h3","보리","dog","입원","슬개골 수술 후",[T(6,"냉찜질",90,8),T(8,"수액 속도 확인",-300,4,off=True)]),
     "h4":P("h4","두부","dog","호텔","",[T(7,"산책",120,12)]),
     "h5":P("h5","콩이","cat","호텔","",[]),
     "h6":P("h6","하늘","dog","외래","피부염",[])}}}})
INIT=r"""(()=>{try{const o=%s;Object.keys(o).forEach(k=>{if(localStorage.getItem(k)===null)localStorage.setItem(k,o[k])})}catch(e){}})()"""
async def main():
    seed();ok=True;errs=[]
    def check(n,c,x=''):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n+('' if c else ' → '+str(x)[:520]))
        if not c: ok=False
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        async def op(w=1180,h=820,ls={},dark=False):
            ctx=await b.new_context(viewport={'width':w,'height':h},has_touch=w<1300);pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.W=[]
            await pg.add_init_script(INIT%json.dumps({'themeMode':'dark' if dark else 'light',**ls}))
            async def fb(route):
                r=route.request
                if r.method!='GET' and 'firebasedatabase' in r.url and '/devices/' not in r.url: pg.W.append(r.method+' '+re.sub(r'^https://[^/]+','',r.url)[:80])
                return await handle2(route)
            await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),fb);await pg.route(re.compile(r'https://photo\.baroah.*'),lambda r:r.abort())
            await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_function("typeof OKD!=='undefined'&&OKD&&(S.p.care||[]).length>3",timeout=20000);await pg.wait_for_timeout(300);return pg
        async def until(pg,js,ms=6000):
            try: await pg.wait_for_function(js,timeout=ms);await pg.wait_for_timeout(120);return True
            except Exception: return False
        BIG="(()=>{const s=document.querySelector('#tk .sheet').getBoundingClientRect(),c=document.body.classList;return {big:c.contains('tkbig'),full:c.contains('tkfull'),dock:c.contains('tkdock'),open:$('#tk').classList.contains('open'),fill:s.left<=1&&s.top<=1&&s.width>=innerWidth-2&&s.height>=innerHeight-2,tab:S.tkTab,sub:S.tkSub,id:S.tkId}})()"
        grid=lambda pg: pg.evaluate("(()=>{qls('txgrid','1');scrOpen('tx',true)})()")
        # ① 현황판 칸 보기 → 동물 카드를 누르면 화면 가득, 닫으면 보던 자리 그대로
        async def a_grid():
            pg=await op();await grid(pg);await pg.wait_for_timeout(600);await pg.evaluate("(()=>{const w=$('#scr .txgw');w.scrollLeft+=222;window._sl=w.scrollLeft;Q.txgSel=null})()")
            await pg.locator('#scr .txg td.nm button').first.click();await pg.wait_for_timeout(500);r=await pg.evaluate(BIG)
            check('현황판 칸 보기에서 동물 카드를 누르면 처치 창이 화면 가득 떠요(넓은 화면 배치 · 📋 처치표 만들기부터)',r['big'] and r['full'] and r['fill'] and r['tab']=='plan' and r['id']=='h1' and not r['dock'],r)
            x=await pg.evaluate("(()=>{const b=document.querySelector('#tk .tkx'),r=b.getBoundingClientRect();return [b.innerText.replace(/\\s+/g,' ').trim(),r.width>=60&&r.right<=innerWidth&&r.top>=0,!!document.querySelector('#tk .tkseg'),!!document.querySelector('#tk .bwpill'),!!document.querySelector('#tk .tknav')]})()")
            check('큰 창 머리줄: [✕ 닫기]가 글자로 보이고, 처치하기·처치표 만들기 탭과 체중 확인, ◀▶ 다음 환축이 있어요',x==['✕ 닫기',True,True,True,True],x)
            if OUT: await pg.screenshot(path=OUT+'/big_plan_1180.png')
            await pg.locator('#tk .tkseg [data-v=do]').click();await pg.wait_for_timeout(350);x=await pg.evaluate("(()=>{const g=document.querySelector('#tk table.grid .gc'),w=document.querySelector('#tk .gwrap'),r=g&&g.getBoundingClientRect();return [S.tkTab,r?Math.round(r.width):0,r?Math.round(r.height):0,w?getComputedStyle(w).overflowX:'',document.documentElement.scrollWidth<=innerWidth]})()")
            check('큰 창의 ✅ 처치하기 표도 처치 태블릿과 같은 큰 칸(52×42)이고 옆으로 안 넘쳐요',x==['do',52,42,'visible',True],x);await pg.locator('#tk .tkseg [data-v=plan]').click();await pg.wait_for_timeout(300)
            await pg.locator('#tk .tknav button').last.click();await pg.wait_for_timeout(400);r=await pg.evaluate(BIG);check('◀▶로 다음 환축으로 넘어가도 큰 창 그대로예요',r['big'] and r['fill'] and r['id']!='h1' and r['tab']=='plan',r)
            await pg.locator('#tk .tkx').click();await pg.wait_for_timeout(300)
            r=await pg.evaluate("[document.body.classList.contains('tkbig'),document.body.classList.contains('tkfull'),$('#tk').classList.contains('open'),Q.view,qls('txgrid'),Math.abs($('#scr .txgw').scrollLeft-_sl)<2,!!document.querySelector('#scr .txg td.nm .tabi')]")
            check('[닫기]를 누르면 현황판 칸 보기로 돌아오고, 옆으로 밀어 둔 시간 자리도 그대로예요',r==[False,False,False,'tx','1',True,True],r)
            await pg.locator('#scr .txg td.nm button').nth(1).click();await pg.wait_for_timeout(400);await pg.evaluate("history.back()");await pg.wait_for_timeout(500);r=await pg.evaluate("[$('#tk').classList.contains('open'),document.body.classList.contains('tkbig'),Q.view,$('#scr').classList.contains('open')]")
            check('뒤로가기는 큰 처치 창만 닫아요(현황판은 그대로)',r==[False,False,'tx',True],r)
            # 카드 보기 [열기] → 큰 창 · 라운딩부터(예전 그대로)
            await pg.evaluate("(()=>{qls('txgrid','0');qRender()})()");await pg.wait_for_timeout(300);await pg.locator('#scr .txc [data-act=tkopen]').first.click();await pg.wait_for_timeout(500);r=await pg.evaluate(BIG)
            check('현황판 카드 보기의 [열기]도 화면 가득 떠요 · 여기서도 📋 처치표 만들기부터(12/27 코드맨, 전에는 👀 라운딩부터)',r['big'] and r['full'] and r['fill'] and r['tab']=='plan' and r['sub']=='all' and await pg.evaluate("!!document.querySelector('#tk .sht')&&!$('#tk').classList.contains('rnd')"),r)
            await pg.locator('#tk .tkseg [data-v=do]').click();await pg.wait_for_timeout(350);x=await pg.evaluate("[S.tkTab,S.tkSub,$('#tk').classList.contains('rnd')]");check('거기서 ✅ 처치하기로 넘어가면 👀 라운딩이 먼저 보여요',x==['do','all',True],x)
            if OUT: await pg.screenshot(path=OUT+'/big_round_1180.png')
            await pg.evaluate("document.querySelector('#tk .tkx').click()");check('열고 닫는 동안 저장(Firebase 쓰기)은 한 번도 안 나가요',pg.W==[],pg.W[:3]);await pg.context.close()
        # ② 케어 노트 동물 카드 · 폰 · 세로 태블릿 · 진료실 PC · 돌리기
        async def b_card():
            pg=await op();await pg.evaluate("S.sel.care='h1';render()");await pg.wait_for_timeout(400);await pg.locator('[data-draftmemo=h1]').first.fill('구토 두 번, 지금은 잘 먹음');y=await pg.evaluate("scrollY")
            await pg.locator('#list [data-act=tkopen]').first.click();await pg.wait_for_timeout(500);r=await pg.evaluate(BIG);check('케어 노트 동물 카드의 [⏰ 처치]: 넓은 화면은 화면 가득 + 📋 처치표 만들기부터',r['big'] and r['full'] and r['fill'] and r['tab']=='plan',r)
            await pg.locator('#tk .tkx').click();await pg.wait_for_timeout(300);r=await pg.evaluate("[S.sel.care,document.querySelector('[data-draftmemo=h1]').value,document.body.classList.contains('tkbig'),!!Q.view]");check('닫으면 보던 동물 카드 그대로(쓰던 메모도 그대로)',r==['h1','구토 두 번, 지금은 잘 먹음',False,False] and abs(await pg.evaluate("scrollY")-y)<3,r)
            await pg.evaluate("tkOpen('h5')");await pg.wait_for_timeout(300);r=await pg.evaluate(BIG);check('처치가 없는 아이도 큰 창 · 처치표 만들기',r['big'] and r['tab']=='plan',r);await pg.evaluate("$('#tk').classList.remove('open')");await pg.wait_for_timeout(100);check('닫기 단추가 아닌 길로 닫혀도 큰 창 표시가 남지 않아요',await pg.evaluate("!document.body.classList.contains('tkbig')&&!document.body.classList.contains('tkfull')"))
            CART="(()=>{const p=find('care','h5');tkOpen('h5');S.tkTab='plan';cartPut(p,{key:'tx:발톱 깎기',kind:'tx',name:'발톱 깎기',every:0});cartGo(p);const r=[S.tkTab,(p.tasks||[]).some(t=>t.name==='발톱 깎기'),document.body.classList.contains('tkfull')];$('#tk').classList.remove('open');return r})()"
            x=await pg.evaluate(CART);check('큰 창(넓은 화면)에서 처치를 담아 넣은 뒤에도 📋 처치표 만들기에 그대로 있어요(처치 태블릿과 같게)',x==['plan',True,True],x);await pg.context.close()
            pg=await op(390,780);await pg.evaluate("S.sel.care='h1';render()");await pg.wait_for_timeout(400);await pg.locator('#list [data-act=tkopen]').first.click();await pg.wait_for_timeout(500);r=await pg.evaluate(BIG)
            check('폰: 화면 가득(위아래 끝까지) · 배치는 예전 그대로 · 첫 탭은 폰에서도 📋 처치표 만들기(12/27 코드맨)',r['big'] and not r['full'] and r['fill'] and r['tab']=='plan' and await pg.evaluate("!!document.querySelector('#tk .sht')"),r)
            x=await pg.evaluate("(()=>{tkOpen('h1','rx');const a=[S.tkTab,!!document.querySelector('#tk .sht')];document.querySelector('#tk [data-act=tktab][data-v=do]').click();return [a,S.tkTab,S.tkSub]})()");check('폰: 카드의 💊 단추로 열어도 처치표 만들기부터 · ✅ 처치하기로 넘어가면 약물 및 처치 칸',x==[['plan',True],'do','rx'],x);await pg.evaluate("tkOpen('h1')");x=await pg.evaluate("(()=>{const e=document.querySelector('#tk .tkx'),b=e.getBoundingClientRect();return [b.right<=innerWidth&&b.top>=0&&b.width>=36&&b.width<=52,e.innerText.trim()==='✕',!document.querySelector('#tk .tkseg'),document.documentElement.scrollWidth<=innerWidth]})()");check('폰: 닫기는 예전처럼 ✕ 하나(글자 없음)이고 화면 안에 있어요 · 옆으로 안 넘쳐요',all(x),x)
            if OUT: await pg.screenshot(path=OUT+'/big_phone.png')
            await pg.locator('#tk .tkx').click();await pg.wait_for_timeout(200);check('폰: 닫으면 카드로',await pg.evaluate("S.sel.care==='h1'&&!document.body.classList.contains('tkbig')"))
            x=await pg.evaluate(CART);check('폰: 담아 넣은 뒤에는 예전처럼 ✅ 처치하기로',x==['do',True,False],x);await pg.context.close()
            pg=await op(820,1180);await grid(pg);await pg.wait_for_timeout(500);await pg.locator('#scr .txg td.nm button').first.click();await pg.wait_for_timeout(500);r=await pg.evaluate(BIG);check('세로 태블릿(820px): 화면 가득 + 넓은 배치 + 처치표 만들기',r['big'] and r['full'] and r['fill'] and r['tab']=='plan',r)
            if OUT: await pg.screenshot(path=OUT+'/big_plan_820.png')
            await pg.set_viewport_size({'width':600,'height':900});await until(pg,"!document.body.classList.contains('tkfull')&&!document.querySelector('#tk .tkseg')");r=await pg.evaluate(BIG);x=await pg.evaluate("!document.querySelector('#tk .tkseg')");check('창을 좁히면(돌리면) 좁은 배치로 바뀌어요 · 여전히 화면 가득',r['big'] and not r['full'] and r['fill'] and x,(r,x))
            await pg.set_viewport_size({'width':1180,'height':820});await until(pg,"document.body.classList.contains('tkfull')&&!!document.querySelector('#tk .tkseg')");r=await pg.evaluate(BIG);x=await pg.evaluate("!!document.querySelector('#tk .tkseg')");check('다시 넓히면 넓은 배치로',r['full'] and r['fill'] and x,(r,x));await pg.context.close()
            pg=await op(1600,900,{'screen':'clinic','use':'clinic'});await pg.evaluate("S.sel.care='h1';render()");await pg.wait_for_timeout(400);await pg.locator('#list [data-act=tkopen]').first.click();await pg.wait_for_timeout(500);r=await pg.evaluate(BIG);x=await pg.evaluate("document.body.classList.contains('pcmode')")
            check('진료실 PC(왼쪽 케어 노트 + 오른쪽 차트 보드): 차트 보드까지 덮어 화면 가득',x and r['big'] and r['full'] and r['fill'] and r['tab']=='plan',(x,r))
            MK="(()=>{const m=[...document.querySelectorAll('.mask.open')].find(x=>x.id!=='tk');if(!m)return null;const r=m.getBoundingClientRect(),s=(m.querySelector('.sheet')||m.firstElementChild).getBoundingClientRect();return [m.id,Math.round(r.width)===innerWidth,Math.abs((s.left+s.right)/2-innerWidth/2)<30]})()"
            await pg.locator('#tk .sht tr.shadd td.shp').nth(2).click();await until(pg,"[...document.querySelectorAll('.mask.open')].some(x=>x.id!=='tk')");m=await pg.evaluate(MK);check('진료실 PC: 큰 창 위에 뜨는 팝업(약 고르기)도 화면 가운데에 떠요(왼쪽 케어 노트 폭에 갇히지 않음)',bool(m) and m[1:]==[True,True],m);await pg.evaluate("document.querySelectorAll('.mask.open').forEach(m=>{if(m.id!=='tk')m.classList.remove('open')})")
            await pg.locator('#tk .tkx').click();await pg.wait_for_timeout(200);m=await pg.evaluate("(()=>{$('#qs').classList.add('open');const w=Math.round($('#qs').getBoundingClientRect().width);$('#qs').classList.remove('open');return [w<innerWidth*.5,w>=500]})()");check('진료실 PC: 큰 창을 닫은 뒤의 팝업은 예전처럼 왼쪽 케어 노트 폭 안에 떠요',m==[True,True],m);check('진료실 PC: 닫으면 차트 보드와 카드 그대로',await pg.evaluate("document.body.classList.contains('pcmode')&&S.sel.care==='h1'&&!document.body.classList.contains('tkbig')"));await pg.context.close()
        # ③ 처치 태블릿(옆에 붙는 창)은 그대로
        async def c_dock():
            pg=await op();await pg.evaluate("scrOpen('tab',true)");await pg.wait_for_timeout(800);r=await pg.evaluate(BIG);x=await pg.evaluate("(()=>{const s=document.querySelector('#tk .sheet').getBoundingClientRect(),c=getComputedStyle(document.querySelector('#tk .tkx')).display;return [s.left>140,c]})()")
            check('처치 태블릿은 예전 그대로: 왼쪽 목록 옆에 붙고(화면 가득 아님), 닫기 단추 없음, 처치표 만들기부터',r['dock'] and not r['big'] and not r['full'] and r['open'] and r['tab']=='plan' and x==[True,'none'],(r,x))
            await pg.evaluate("document.querySelector('#scr [data-act=scrsw][data-v=tx]').click()");await pg.wait_for_timeout(400);await pg.evaluate("(()=>{qls('txgrid','1');qRender()})()");await pg.wait_for_timeout(300);await pg.locator('#scr .txg td.nm button').first.click();await pg.wait_for_timeout(400);r=await pg.evaluate(BIG);check('처치 태블릿 → 현황판으로 바꾼 뒤에는 큰 창으로 떠요',r['big'] and r['full'] and not r['dock'],r)
            await pg.evaluate("scrOpen('tab',true)");await pg.wait_for_timeout(700);r=await pg.evaluate(BIG);check('큰 창이 뜬 채 처치 태블릿 화면이 되면 옆에 붙는 창으로 돌아가요(큰 창 표시 없음)',r['dock'] and not r['big'] and not r['full'],r);await pg.context.close()
        # ④ 처치표 만들기: 1시간 넘게 지난 처치는 맨 앞 칸에 당겨 보임
        async def d_pin():
            pg=await op();await pg.evaluate("tkOpen('h1','plan')");await pg.wait_for_timeout(500)
            PIN="[...document.querySelectorAll('#tk .sht td.pin')].map(e=>[e.dataset.t,e.cellIndex,e.classList.contains('late'),e.querySelector('small').textContent,+e.dataset.x])"
            r=await pg.evaluate(PIN);due=await pg.evaluate("S.p.care.find(p=>p.id==='h1').tasks.map(t=>[t.id,t.due,hhmm(t.due)])");D={x[0]:x for x in due}
            check('3시간 20분 지난 처치 2개가 맨 앞 칸에 빨갛게 보이고, 작은 글씨가 원래 시각이에요',sorted(x[0] for x in r)==['t1','t2'] and all(x[1]==1 and x[2] and x[3]==D[x[0]][2] and x[4]==D[x[0]][1] for x in r),(r,due))
            check('표 아래에 "맨 앞 칸의 빨간 ●는 지난 처치예요"라고 알려 줘요',await pg.evaluate("/맨 앞 칸의 빨간 ●는 지난 처치예요/.test($('#tk').innerText)"))
            if OUT: await pg.screenshot(path=OUT+'/pin_1180.png')
            await pg.evaluate("document.querySelector('#tk .sht td.pin[data-t=t1]').click()");await pg.wait_for_timeout(500);r=await pg.evaluate("(()=>{const t=S.p.care.find(p=>p.id==='h1').tasks.find(t=>t.id==='t1');return [(t.h||[]).filter(h=>!h.skip).length,t.due>Date.now(),!!document.querySelector('#tk .sht td.pin[data-t=t1]'),document.querySelectorAll('#tk .sht td.pin').length]})()")
            check('당겨 보인 칸을 누르면 바로 완료되고(기록 1건, 다음 시각으로 넘어감) 그 칸은 사라져요',r==[1,True,False,1],r)
            await pg.evaluate("document.querySelector('#tk .sht td.pin[data-t=t2]').click()");await pg.wait_for_timeout(500);r=await pg.evaluate("[[...document.querySelectorAll('.mask.open')].filter(m=>m.id!=='tk').length,(S.p.care.find(p=>p.id==='h1').tasks.find(t=>t.id==='t2').h||[]).length]");check('값이 필요한 처치(심박수)는 당겨 보인 칸을 눌러도 숫자 넣는 창이 떠요(그냥 완료 안 됨)',r==[1,0],r);await pg.evaluate("document.querySelectorAll('.mask.open').forEach(m=>{if(m.id!=='tk')m.classList.remove('open')})")
            await pg.evaluate("document.querySelector('#tk [data-act=shnav][data-v=\"-6\"]').click()");await pg.wait_for_timeout(400);r=await pg.evaluate("[document.querySelectorAll('#tk .sht td.pin').length,[...document.querySelectorAll('#tk .sht td.on.late[data-t=t2]')].map(e=>e.cellIndex>1).join()]");check('[‹ 6시간]으로 그 시간이 표 안에 들어오면 제자리에 보여요(당겨 보이지 않음)',r==[0,'true'],r)
            await pg.evaluate("document.querySelector('#tk [data-act=shnav][data-v=\"0\"]').click()");await pg.wait_for_timeout(300);await pg.evaluate("document.querySelector('#tk [data-act=shnav][data-v=\"6\"]').click()");await pg.wait_for_timeout(400);check('앞 시간([6시간 ›])을 볼 때는 당겨 보이지 않아요',await pg.evaluate("document.querySelectorAll('#tk .sht td.pin').length")==0)
            await pg.evaluate("tkOpen('h2','plan')");await pg.wait_for_timeout(400);check('20분 지난 처치(아직 표 안에 있음)는 당겨 보이지 않아요',await pg.evaluate("document.querySelectorAll('#tk .sht td.pin').length")==0 and not await pg.evaluate("/맨 앞 칸의 빨간/.test($('#tk').innerText)"))
            await pg.evaluate("tkOpen('h3','plan')");await pg.wait_for_timeout(400);r=await pg.evaluate("[document.querySelectorAll('#tk .sht td.pin').length,[...document.querySelectorAll('#tk .sht .shn')].filter(e=>/수액 속도/.test(e.textContent)).length]");check('멈춘 처치(5시간 지난 채 멈춤)는 줄은 있어도 당겨 보이지 않아요',r==[0,1],r);await pg.context.close()
            pg=await op(390,780);await pg.evaluate("tkOpen('h1','plan')");await pg.wait_for_timeout(500);r=await pg.evaluate("(()=>{const e=document.querySelector('#tk .sht td.pin'),r=e.getBoundingClientRect(),s=e.querySelector('small').getBoundingClientRect();return [r.left>=0&&r.right<=innerWidth,s.left>=r.left-1&&s.right<=r.right+1,r.width]})()");check('폰: 당겨 보인 칸과 시각 글씨가 칸 안에 들어가요',r[0] and r[1],r)
            if OUT: await pg.screenshot(path=OUT+'/pin_phone.png')
            await pg.context.close()
        # ⑤ 현황판 칸 보기 왼쪽 동물 카드
        async def e_cards(w,h,dark=False):
            pg=await op(w,h,dark=dark);await grid(pg);await pg.wait_for_timeout(600);tag=f'{w}px'+('·밤' if dark else '')
            r=await pg.evaluate("(()=>{const t=document.querySelector('#scr .txg'),N=[...t.querySelectorAll('td.nm')];return {n:N.length,card:N.filter(e=>e.querySelector('button.tabi.txn')).length,w:Math.round(N[0].getBoundingClientRect().width),kd:Math.round(t.querySelector('td.kd').getBoundingClientRect().left-N[0].getBoundingClientRect().left),tw:t.offsetWidth,cw:+t.dataset.cw,txt:N.map(e=>e.innerText.replace(/\\s+/g,' ').trim()),cls:N.map(e=>[...e.querySelector('button').classList].filter(c=>/^(c-.|late|soon)$/.test(c)).join(' ')),hs:N.map(e=>Math.round(e.getBoundingClientRect().height)),over:document.documentElement.scrollWidth-innerWidth}})()")
            if w>900:
                check(f'{tag}: 왼쪽이 동물 카드예요(5마리 모두 · 폭 190px · 💊🍽🩺 칸은 그 옆에 붙어요)',r['n']==5 and r['card']==5 and r['w']==190 and 190<=r['kd']<=198 and r['tw']==190+28+60*(r['cw']+2),r)
                t=r['txt'][0];check(f'{tag}: 카드에 이름·입원 며칠째·번호·체중·병명·"⚠ 처치 2건 지남"이 보여요',all(x in t for x in ('초코','입원 3일차','101','3.4kg','췌장염','⚠ 처치 2건 지남')) and '다음' in r['txt'][2] and '호텔 3일차' in r['txt'][3],r['txt'])
                check(f'{tag}: 분류 색(입원·호텔)과 지남·곧 표시가 처치 태블릿 카드와 같은 이름이에요',r['cls']==['c-i late','c-i soon','c-i','c-h','c-h'],r['cls'])
                check(f'{tag}: 카드가 들어가도 줄 높이는 그대로(약 줄이 있는 아이 126px 이하), 옆으로 안 넘쳐요',all(x<=126 for x in r['hs'][:3]) and all(x<=100 for x in r['hs'][3:]) and r['over']<=0,(r['hs'],r['over']))
                x=await pg.evaluate("(()=>{const w=$('#scr .txgw');w.scrollLeft+=400;const c=document.querySelector('#scr .txg td.nm').getBoundingClientRect(),k=document.querySelector('#scr .txg td.kd').getBoundingClientRect(),W=w.getBoundingClientRect();return [Math.round(c.left-W.left),Math.round(k.left-W.left)]})()");check(f'{tag}: 옆으로 밀어도 카드와 💊🍽🩺 칸은 왼쪽에 붙어 있어요',0<=x[0]<=6 and 190<=x[1]<=200,x)
                await pg.evaluate("document.querySelector('#scr .txg td.nm [data-act=phopen]').click()");await pg.wait_for_timeout(300);x=await pg.evaluate("[$('#tk').classList.contains('open'),!!(PH&&PH.cur)||document.body.classList.contains('phcam')||!!document.querySelector('.mask.open')]");check(f'{tag}: 카드의 📷는 사진 찍기로 가요(처치 창이 안 떠요)',x[0]==False and x[1],x);await pg.evaluate("(()=>{try{phCamClose()}catch(e){}document.querySelectorAll('.mask.open').forEach(m=>m.classList.remove('open'));try{PH.cur=null}catch(e){}})()")
                await pg.evaluate("document.querySelector('#scr .txg td.nm [data-act=pmore]').click()");await pg.wait_for_timeout(300);x=await pg.evaluate("[$('#tk').classList.contains('open'),!!document.querySelector('#pmM.open')]");check(f'{tag}: 카드의 ⋯는 더보기(체중·성별·CPR…)가 떠요',x==[False,True],x);await pg.evaluate("pmClose()")
                if dark:
                    c=await pg.evaluate("(()=>{const L=x=>{const m=x.match(/[\\d.]+/g).map(Number),f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(m[0])+.7152*f(m[1])+.0722*f(m[2])},bg=e=>{for(;e;e=e.parentElement){const b=getComputedStyle(e).backgroundColor;if(b&&!/rgba\\(.*, 0\\)|transparent/.test(b))return b}return 'rgb(0,0,0)'};return [...document.querySelectorAll('#scr .txg td.nm .tbh b,#scr .txg td.nm .txn-m span,#scr .txg td.nm .tbdx,#scr .txg td.nm .tbn,#scr .txg td.nm .tbc')].map(e=>{const a=L(getComputedStyle(e).color),b=L(bg(e));return [e.textContent.trim().slice(0,10),Math.round((Math.max(a,b)+.05)/(Math.min(a,b)+.05)*10)/10]}).filter(x=>x[1]<3)})()");check(f'{tag}: 밤 화면에서도 카드 글자가 다 읽혀요(대비 3 이상)',c==[],c)
            else:
                check(f'{tag}: 좁은 화면은 예전처럼 이름만(폭 96px) + 왼쪽에 분류 색 줄',r['n']==5 and r['card']==0 and r['w']==96 and 96<=r['kd']<=104 and r['tw']==96+28+60*(r['cw']+2) and r['cls'][0].startswith('c-i') and r['cls'][3].startswith('c-h'),r)
                check(f'{tag}: 지난 처치가 있으면 이름 아래에 "⚠ 2건 지남"',('⚠ 2건 지남' in r['txt'][0]) and ('지남' not in r['txt'][2]) and r['over']<=0,r['txt'])
            if OUT: await pg.screenshot(path=f"{OUT}/grid_{w}{'d' if dark else ''}.png")
            await pg.context.close()
        # ⑤-2 돌리기: 카드 ↔ 이름만이 바뀌어도 보던 시간 자리는 그대로
        async def e_turn():
            pg=await op();await grid(pg);await pg.wait_for_timeout(600);HR="(()=>{const w=$('#scr .txgw'),t=$('#scr .txg');return [Math.round(w.scrollLeft/(+t.dataset.cw+2)*10)/10,t.classList.contains('txgb'),+t.dataset.cw]})()"
            TB="$('#scr .txg').classList.contains('txgb')";await pg.evaluate("$('#scr .txgw').scrollLeft+=3*74");a=await pg.evaluate(HR);await pg.set_viewport_size({'width':820,'height':1180});await until(pg,"!"+TB,2500);c=await pg.evaluate(HR);await pg.set_viewport_size({'width':1180,'height':820});await until(pg,TB,2500);d=await pg.evaluate(HR)
            check('태블릿을 세로로 돌리면 왼쪽이 이름만으로 바뀌고, 다시 가로면 카드로 · 보던 시간 자리는 그대로',a[1] and not c[1] and d[1] and abs(a[0]-c[0])<=.2 and abs(a[0]-d[0])<=.2 and c[2]==56 and d[2]==72,(a,c,d))
            # 누르는 중: 시계에 기대지 않게, 앱이 걸어 두는 타이머를 가로채서 그 자리에서 돌려 봐요(30초마다 도는 새로 그리기와 겹쳐도 흔들리지 않게)
            await pg.evaluate("RXA.down=1");await pg.set_viewport_size({'width':820,'height':1180});await pg.wait_for_timeout(400)
            a=await pg.evaluate("""(()=>{const st=window.setTimeout,qr=window.qRender;let cb=[],n=0;window.setTimeout=f=>{cb.push(f);return 0};window.qRender=()=>{n++};
              try{RXA.down=1;txgRefit();const k=cb.length,f=cb.pop();if(f)f();const dn=[$('#scr .txg').classList.contains('txgb'),k,n,cb.length];RXA.down=0;const g=cb.pop();if(g)g();return [dn,n]}finally{window.setTimeout=st;window.qRender=qr;RXA.down=1}})()""")
            c=await pg.evaluate("""(()=>{const st=window.setTimeout;let seen=[];window.setTimeout=(f,...x)=>{seen.push(f);return st(f,...x)};try{qRender()}finally{window.setTimeout=st}return [$('#scr .txg').classList.contains('txgb'),seen.includes(txgRefit)]})()""")
            await pg.evaluate("RXA.down=0");await until(pg,"!"+TB,8000);d=await pg.evaluate(TB)
            check('손가락으로 누르고 있는 동안에는 다시 그리지 않고(다른 일로 다시 그려져도 배치는 그대로 · 나중에 다시 살피게 걸어 둠), 손을 떼면 바뀌어요',a==[[True,1,0,1],1] and c==[True,True] and not d,(a,c,d));await pg.context.close()
        # ⑥ 현황판이 기본 화면인 기기(벽 모니터 등): 5분 동안 안 만지면 닫힘
        async def f_idle():
            pg=await op(1366,768,{'screen':'tx','use':'tx','txgrid':'1'});await pg.wait_for_timeout(500);await pg.locator('#scr .txg td.nm button').first.click();await pg.wait_for_timeout(400);r=await pg.evaluate(BIG)
            a=await pg.evaluate("tkIdle()");await pg.evaluate("RXA.act=Date.now()-298000");c=await pg.evaluate("tkIdle()");await pg.evaluate("RXA.act=Date.now()-301000");d=await pg.evaluate("tkIdle()");await pg.wait_for_timeout(200)
            x=await pg.evaluate("[$('#tk').classList.contains('open'),document.body.classList.contains('tkbig'),Q.view,/5분 동안 안 만져서 현황판으로 돌아왔어요/.test($('#toast').textContent)]");check('현황판이 기본 화면인 기기(벽 모니터 등): 큰 창을 5분 동안 안 만지면 닫히고 현황판이 다시 보여요(5분 전에는 그대로)',r['big'] and [a,c,d]==[False,False,True] and x==[False,False,'tx',True],(r,a,c,d,x))
            await pg.locator('#scr .txg td.nm button').first.click();await pg.wait_for_timeout(300);await pg.evaluate("(()=>{const i=document.createElement('input');i.id='zz';document.querySelector('#tkBody').appendChild(i);i.focus();RXA.act=Date.now()-300000})()");a=await pg.evaluate("tkIdle()");await pg.evaluate("(()=>{$('#zz').remove();$('#qs').classList.add('open');RXA.act=Date.now()-300000})()");c=await pg.evaluate("tkIdle()");await pg.evaluate("$('#qs').classList.remove('open')");d=await pg.evaluate("(()=>{Q.hold={};RXA.act=Date.now()-600000;const r=tkIdle();Q.hold=null;return r})()")
            check('쓰는 중이거나 그 위에 다른 창(처방 화면 포함)이 떠 있으면 안 닫아요',[a,c,d]==[False,False,False] and await pg.evaluate("$('#tk').classList.contains('open')"),(a,c,d))
            e=await pg.evaluate("(()=>{RXA.act=Date.now()-600000;let m=$('#rcM');if(!m){m=document.createElement('div');m.id='rcM';document.body.appendChild(m)}m.classList.add('open');const a=tkIdle();m.classList.remove('open');const o=PHC.rec;PHC.rec={};const b=tkIdle();PHC.rec=o;return [a,b]})()")
            await pg.mouse.move(600,400);await pg.mouse.wheel(0,120);await pg.wait_for_timeout(200);g=await pg.evaluate("(()=>{RXA.act=Date.now()-600000;const r=[tkWheel>Date.now()-5000,tkIdle()];tkWheel=0;return r})()")
            check('CPR 중·동영상 녹화 중에는 안 닫고, 마우스 휠로 넘겨 가며 읽는 것도 쓰는 중으로 봐요',e==[False,False] and g==[True,False] and await pg.evaluate("$('#tk').classList.contains('open')"),(e,g))
            await pg.evaluate("RXA.act=Date.now()-301000");w=True
            try: await pg.wait_for_function("!$('#tk').classList.contains('open')&&!document.body.classList.contains('tkbig')",timeout=20000)
            except Exception: w=False
            check('따로 부르지 않아도 앱이 스스로 살펴서(15초마다) 닫아요',w);await pg.context.close()
            pg=await op();await grid(pg);await pg.wait_for_timeout(400);await pg.locator('#scr .txg td.nm button').first.click();await pg.wait_for_timeout(300);a=await pg.evaluate("(()=>{RXA.act=Date.now()-900000;return [Q.view,Q.temp,tkIdle()]})()");c=await pg.evaluate("(()=>{document.querySelector('#tk .tkx').click();scrClose();Q.temp=false;S.sel.care='h1';render();tkOpen('h1');RXA.act=Date.now()-900000;return [Q.view,Q.temp,document.body.classList.contains('tkbig'),tkIdle()]})()")
            check('잠깐 띄워 본 현황판이나 케어 노트 카드에서 연 창은 저절로 안 닫혀요',a==['tx',True,False] and c==[None,False,True,False] and await pg.evaluate("$('#tk').classList.contains('open')"),(a,c));await pg.context.close()
        # ⑦ 글씨 크기: 현황판에서 키워 둔 기기는 큰 창도 같이 · 줄인 것은 안 따라감
        async def g_zoom():
            Z="(()=>{const s=document.querySelector('#tk .sheet');return +getComputedStyle(s).zoom})()"
            pg=await op(1180,820,{'txz':'1.3'});await grid(pg);await pg.wait_for_timeout(500);await pg.locator('#scr .txg td.nm button').first.click();await pg.wait_for_timeout(500);r=await pg.evaluate(BIG);z=await pg.evaluate(Z)
            check('현황판 글씨를 키워 둔 기기(130%)는 큰 창 글씨도 같이 커져요 · 그래도 화면 가득',z==1.3 and r['full'] and r['fill'],(z,r))
            await pg.evaluate("document.querySelector('#tk .tkx').click();scrClose();S.sel.care='h1';render();tkOpen('h1')");await pg.wait_for_timeout(300);z=await pg.evaluate(Z);check('케어 노트 카드에서 연 큰 창은 현황판 글씨 크기를 안 따라가요(100%)',z==1,z);await pg.context.close()
            pg=await op(1180,820,{'txz':'0.8'});await grid(pg);await pg.wait_for_timeout(500);await pg.locator('#scr .txg td.nm button').first.click();await pg.wait_for_timeout(500);r=await pg.evaluate(BIG);z=await pg.evaluate(Z)
            check('현황판 글씨를 줄여 둔 기기(80%)는 큰 창이 같이 작아지지 않아요(100%)',z==1 and r['fill'],(z,r));await pg.context.close()
            pg=await op(1180,820,{'tabz':'1.2','txz':'0.9'});await grid(pg);await pg.wait_for_timeout(500);await pg.locator('#scr .txg td.nm button').first.click();await pg.wait_for_timeout(500);r=await pg.evaluate(BIG);z=await pg.evaluate(Z)
            check('처치 태블릿 글씨를 키워 둔 기기(120%)는 큰 창도 그 크기예요',z==1.2 and r['fill'],(z,r));await pg.context.close()
        # ⑧ 💧 교대 전 수액 확인 띠(화면 맨 위 고정)가 떠 있을 때: 큰 창은 그 아래에서 시작(띠가 이름·닫기를 가리지 않게)
        async def h_fxw(w,h):
            pg=await op(w,h);tag=f'{w}px';await pg.evaluate("S.sel.care='h1';render()");await pg.wait_for_timeout(300)
            await pg.evaluate("(()=>{S.p.care.find(p=>p.id==='h3').tasks.push({id:'tf',name:'수액 확인',due:Date.now()+3600000,every:4,c:Date.now()-36e5,fl:{bag:500,mlh:60,st:Date.now()-8*3600000,left:500}});fxWarnTick()})()");has=await pg.evaluate("!!$('#fxWarn')")
            FX="(()=>{const W=$('#fxWarn');if(!W)return null;const w=W.getBoundingClientRect(),x=document.querySelector('#tk .tkx'),b=x.getBoundingClientRect(),s=document.querySelector('#tk .sheet').getBoundingClientRect(),e=document.elementFromPoint(b.left+b.width/2,b.top+b.height/2);return [Math.round(s.top)>=Math.round(w.bottom),e===x||x.contains(e),Math.round(s.bottom)>=innerHeight-2,S.tkId]})()"
            await pg.evaluate("tkOpen('h1')");await pg.wait_for_timeout(400);r=await pg.evaluate(FX);check(f'{tag}: 교대 전 수액 확인 띠가 떠 있으면 큰 창이 그 아래에서 시작해요(띠가 이름·닫기를 가리지 않고, 아래는 화면 끝까지)',has and r==[True,True,True,'h1'],(has,r))
            await pg.locator('#fxWarn [data-act=fxack]').click();await pg.wait_for_timeout(250);r=await pg.evaluate(BIG);check(f'{tag}: [확인함]으로 띠를 없애면 큰 창이 다시 화면 가득',r['fill'] and r['big'] and not await pg.evaluate("!!$('#fxWarn')"),r)
            await pg.evaluate("qls('fxAck','');fxWarnTick()");await pg.wait_for_timeout(200);r=await pg.evaluate(FX);check(f'{tag}: 큰 창이 떠 있는 동안 띠가 새로 떠도 그 아래로 내려가요',bool(r) and r[:3]==[True,True,True],r)
            await pg.locator('#fxWarn [data-act=tkopen]').first.click();await pg.wait_for_timeout(400);r=await pg.evaluate(FX);check(f'{tag}: 띠의 [열기]로 그 환축을 열어도 큰 창은 띠 아래예요',bool(r) and r==[True,True,True,'h3'],r)
            await pg.locator('#tk .tkx').click();await pg.wait_for_timeout(200);check(f'{tag}: 닫으면 맞춰 둔 여백이 남지 않아요',await pg.evaluate("$('#tk').style.paddingTop===''&&!document.body.classList.contains('tkbig')"))
            if w>900:
                await pg.evaluate("scrOpen('tab',true)");await until(pg,"document.body.classList.contains('tkdock')&&$('#tk').classList.contains('open')");r=await pg.evaluate("[!!$('#fxWarn'),document.body.classList.contains('tkdock'),$('#tk').classList.contains('open'),$('#tk').style.paddingTop]");check(f'{tag}: 처치 태블릿(옆에 붙는 창)은 띠가 떠 있어도 예전 자리 그대로예요',r==[True,True,True,''],r)
            await pg.context.close()
        await asyncio.gather(a_grid(),b_card(),c_dock(),d_pin(),g_zoom(),h_fxw(390,780),h_fxw(1180,820));seed();await asyncio.gather(e_cards(1180,820),e_cards(1366,768),e_cards(1180,820,True),e_cards(820,1180),e_cards(390,780),e_turn(),f_idle());await b.close()
    print('errors',errs);print('ALL OK' if ok and not errs else 'SOME FAILED');sys.exit(0 if ok and not errs else 1)
asyncio.run(main())
