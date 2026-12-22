# 📭 카드가 없는 번호의 검사기 결과를 목록으로 보여주고, 카드가 생기면 목록에서 빠지고 그 카드에 결과가 붙는지
# python3 -m http.server 8123 (index.html 있는 폴더) 후 실행
import re,asyncio
from playwright.async_api import async_playwright
bad=[]
def chk(l,c):
    print('OK ' if c else 'BAD',l)
    if not c: bad.append(l)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':1180,'height':1000})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://'),lambda r:r.abort())
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(1500)
        await pg.evaluate("""()=>{S.code='orph';S.p.checkup=[{id:'c1',name:'있는아이',chartNo:'2934',species:'dog',category:'검진'}];S.p.care=[];S.dis=[];S.live={checkup:true,care:true,dis:true};
          const n=Date.now();ST.config={v:{lab:{mode:'use'}},got:true};
          ST.labv={got:true,v:{'2934':{URINE:{t:n-60000,u:'fluidlab',items:{USG:'1.030'}}},'7995':{URINE:{t:n-120000,u:'fluidlab',items:{USG:'1.020'}}},'1111':{URINE:{t:n-60*3600000,u:'fluidlab',items:{USG:'1.010'}}}}}}""")
        r=await pg.evaluate("labOrphans().map(o=>o.id)")
        print('  주인 없는 번호',r)
        chk('카드 없는 7995만 목록에 있음',r==['7995'])
        chk('카드 있는 2934는 목록에 없음',await pg.evaluate("!labOrphans().some(o=>o.id==='2934')"))
        chk('48시간 지난 결과(1111)는 목록에 없음',await pg.evaluate("!labOrphans().some(o=>o.id==='1111')"))
        h=await pg.evaluate("labHtml()")
        chk('화면 글에 7995와 안내가 있음','#7995' in h and '카드가 없는 번호' in h and '#2934' in h.split('카드가 없는 번호')[0])
        # 7995 카드를 만들면: 목록에서 빠지고, 그 카드에서 결과가 보임
        await pg.evaluate("S.p.checkup.push({id:'c2',name:'나중카드',chartNo:'007995',species:'cat',category:'검진'})")
        chk('카드를 만들면 목록에서 빠짐(앞 0 있는 번호도 같은 번호로)',await pg.evaluate("labOrphans().length===0"))
        chk('만든 카드에서 그 결과가 바로 보임',await pg.evaluate("uaList(S.p.checkup[1]).length===1"))
        h=await pg.evaluate("labHtml()");chk('주인 없는 결과가 없으면 안내 제목이 사라짐','카드가 없는 번호' not in h)
        # 검진 화면을 안 열어도(S.p.checkup이 빈 채) 방에서 받은 검진 카드와 비교하는지 · 지운 카드·48시간 지난 퇴원은 빼는지
        r=await pg.evaluate("""()=>{const n=Date.now(),u={NX700:{t:n-3600000,u:'x',items:{ALB:'2.7'}}},c=(id,no,k)=>({id,name:'카드'+no,chartNo:no,species:'dog',...k});stopAll();
          S.p.care=[];S.dis=[];S.p.checkup=[c('old','500')];SO.checkup={old:c('old','500')};
          ST.care_patients={got:true,v:{a:c('a','100')}};ST.checkup_patients={got:true,v:{k:c('k','0200')}};
          ST.discharged_patients={got:true,v:{d:c('d','300',{dischargedTs:n-3600000}),e:c('e','400',{dischargedTs:n-49*3600000})}};
          ST.labv={got:true,v:{'100':u,'200':u,'300':u,'400':u,'500':u,'600':u}};
          const r1=labOrphans().map(o=>o.id).sort();S.p.checkup.push(c('new','600'));return [r1,labOrphans().map(o=>o.id).sort()]}""")
        print('  검진 화면 안 연 상태',r)
        chk('검진 화면을 안 열어도 카드 있는 번호(100·200·300)는 목록에 없음',r[0]==['400','500','600'])
        chk('아직 못 올린 새 카드(600)도 카드로 봄',r[1]==['400','500'])
        # 요검사 도착 알림도 검진 화면을 안 연 상태에서 뜨고, [보기]가 그 검진 카드를 여는지
        r=await pg.evaluate("""()=>{const n=Date.now();S.room='care';S.p.checkup=[];SO.checkup={};localStorage.setItem(UASK(),'{}');UAW.told={};UAW.base=true;
          ST.labv.v={'200':{URINE:{t:n-60000,u:'fluidlab',items:{USG:'1.030'}}}};let msg='',act=null;const t0=window.toast;window.toast=(m,o)=>{msg=m;act=o};
          uaWatch();window.toast=t0;RSgot=true;if(act)act.fn();return [msg,S.room,S.sel.checkup,S.oCat,!!uaSeen()['200']]}""")
        print('  요검사 알림',r)
        chk('요검사 도착 알림이 뜸','카드0200' in r[0])
        chk('[보기]가 검진 카드의 요검사 탭을 열고 본 것으로 표시',r[1:]==['checkup','k','Urinalysis',True])
        print('errors',errs,'bad',len(bad));await b.close()
asyncio.run(main())
