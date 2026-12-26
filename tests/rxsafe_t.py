# 💊 약 안전 확인: 처치표 확정 전 확인 창(용량 2배·NSAID+스테로이드·약 알레르기·MDR1·고양이 금기) · 🐱 고양이 범위(넣기 직전·약 고르기 창·CRI) · 📏 빨간 표시가 뜨는 용량이면 넣을 때·✏ 용량 고칠 때·수액 칸 CRI 모두 확인을 눌러야 넘어감(메토클로프라마이드만 소수점 실수·완전 과량일 때만) · 이유 기록 · 👥 위험 약 두 번째 확인자 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/rxsafe_t.py
import json,re,asyncio,time,sys
exec(open('tests/vitalert_t.py',encoding='utf-8').read().split('now=int(time.time()*1000)')[0].split('\n',2)[2])
now=int(time.time()*1000);H=3600000
DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"처치실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
 "h1":{"id":"h1","name":"초코","chartNo":"1","species":"dog","breed":"토이푸들","bw":"3.42","category":"입원","alerts":["페니실린 알레르기"],"logs":[],"tasks":[
   {"id":"t1","name":"덱사메타손 IV 0.07mL (0.1mg/kg SID)","due":now+5*H,"every":24,"c":now-10*H}]},
 "h2":{"id":"h2","name":"해피","chartNo":"2","species":"dog","breed":"셸티","bw":"10","category":"입원","logs":[],"tasks":[]},
 "h3":{"id":"h3","name":"나비","chartNo":"3","species":"cat","breed":"코숏","bw":"4","category":"입원","logs":[],"tasks":[
   {"id":"t9","name":"인슐린 1U SC","due":now-10*60000,"every":12,"c":now-10*H}]},
 "h4":{"id":"h4","name":"구름","chartNo":"4","species":"cat","breed":"코숏","bw":"4","category":"입원","logs":[],"tasks":[]},
 "h5":{"id":"h5","name":"보리","chartNo":"5","species":"dog","breed":"비글","bw":"10","category":"입원","logs":[],"tasks":[]},
 "h6":{"id":"h6","name":"콩이","chartNo":"6","species":"dog","breed":"비글","bw":"10","category":"입원","logs":[],"tasks":[
   {"id":"e1","name":"트라마돌 IV 0.4mL (2mg/kg BID)","due":now+5*H,"every":12,"c":now-10*H,"rx":{"n":"트라마돌","d":2,"c":50,"f":"BID","i":0,"r":"IV"}},
   {"id":"e2","name":"세레니아(마로피탄트) SC 1mL (1mg/kg SID)","due":now+5*H,"every":24,"c":now-10*H,"rx":{"n":"세레니아(마로피탄트)","d":1,"c":10,"f":"SID","i":0,"r":"SC"}},
   {"id":"e3","name":"파모티딘 IV 0.5mL (0.5mg/kg BID)","due":now+5*H,"every":12,"c":now-10*H,"rx":{"n":"파모티딘","d":0.5,"c":10,"f":"BID","i":0,"r":"IV"}},
   {"id":"e4","name":"메토클로프라마이드 IV 0.6mL (0.3mg/kg TID)","due":now+5*H,"every":8,"c":now-10*H,"rx":{"n":"메토클로프라마이드","d":0.3,"c":5,"f":"TID","i":0,"r":"IV"}}]}}}}})
ok=True
def check(n,c,info=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1280,'height':900})
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        put="(id,L)=>{const p=find('care',id);tkOpen(id);S.cart[id]=[];L.forEach(([n,d])=>{const x={...rxCfg().list.find(x=>x.n===n),d};cartRx(p,x)});S.cartOpen=true;cartGo(p)}"
        await pg.evaluate(f"({put})('h1',[['멜록시캄',2],['암피실린',22]])");await pg.wait_for_timeout(500)
        W=await pg.evaluate("[...document.querySelectorAll('#rsS .rsw')].map(e=>(e.classList.contains('r')?'R:':'Y:')+e.querySelector('b').textContent)")
        check('확인 창이 뜸', await pg.evaluate("document.getElementById('rsM').classList.contains('open')"))
        check('멜록시캄 2mg/kg 빨강', any(w.startswith('R:멜록시캄 2 mg/kg') for w in W), W)
        check('NSAID+스테로이드(이미 걸린 덱사) 노랑', 'Y:NSAID + 스테로이드 함께' in W, W)
        check('페니실린 알레르기 → 암피실린 노랑', 'Y:약 알레르기 표시 · 암피실린' in W, W)
        n0=await pg.evaluate("find('care','h1').tasks.length")
        await pg.click('#rsS [data-act=rsok]');await pg.wait_for_timeout(300)
        check('빨간 항목이면 이유 없이는 안 넣음', await pg.evaluate("find('care','h1').tasks.length")==n0)
        await pg.click('#rsS [data-act=rsback]');await pg.wait_for_timeout(300)
        check('돌아가서 고치기: 창 닫히고 담은 것 그대로', await pg.evaluate("!document.getElementById('rsM').classList.contains('open')&&S.cart.h1.length===2"))
        await pg.evaluate("cartGo(find('care','h1'))");await pg.wait_for_timeout(300)
        await pg.fill('#rsWhy','원장님 지시 · 첫날 용량');await pg.click('#rsS [data-act=rsok]');await pg.wait_for_timeout(1500)
        T=get('/rooms/songpa-baro-care/care_patients/h1/tasks') or []
        new=[t for t in T if t['id']!='t1']
        check('이유 쓰고 넣기 → 2개 걸림·이유 저장', len(new)==2 and all(t.get('why',{}).get('r')=='원장님 지시 · 첫날 용량' for t in new), [t.get('why') for t in new])
        lg=(get('/rooms/songpa-baro-care/care_patients/h1/logs') or [{}])[0].get('text','')
        check('케어 기록에 약 안전 확인 한 줄', lg.startswith('💊 약 안전 확인') and '이유: 원장님 지시' in lg, lg)
        # 문제 없는 약은 창 없이 바로
        await pg.evaluate(f"({put})('h1',[['파모티딘',0.5]])");await pg.wait_for_timeout(400)
        check('문제 없으면 창 없이 바로 걸림', await pg.evaluate("!document.getElementById('rsM').classList.contains('open')&&find('care','h1').tasks.some(t=>/파모티딘/.test(t.name))"))
        # MDR1
        await pg.evaluate(f"({put})('h2',[['부토르파놀',0.2]])");await pg.wait_for_timeout(400)
        W=await pg.evaluate("[...document.querySelectorAll('#rsS .rsw b')].map(e=>e.textContent)")
        check('셸티 + 부토르파놀 → MDR1 노랑', any('MDR1 견종' in w for w in W), W)
        await pg.click('#rsS [data-act=rsok]');await pg.wait_for_timeout(500)
        check('노랑만이면 이유 없이 확인하고 넣기', await pg.evaluate("find('care','h2').tasks.length")==1)
        await pg.evaluate("document.querySelectorAll('.mask.open').forEach(m=>m.classList.remove('open'))")
        # 🐱 고양이 범위: "고양이 1–2"가 적힌 약은 그 범위로(밖이면 노랑·2배 넘으면 빨강) · "고양이 0.3 1회"는 1회 주사에만 · 그 밖은 공통 범위(밖이면 노랑·2배 넘으면 빨강)
        J="""([sp,n,f,ds,rg])=>ds.map(d=>{const x={...RX_DEF.find(x=>x.n===n),d,f};if(rg!=null)x.rg=rg;const W=rxSafety({id:'q',name:'가짜',species:sp,bw:'4',tasks:[],alerts:[]},[{kind:'rx',x,name:n}]);return W.length?Math.max(...W.map(w=>w.lv)):0})"""
        async def lv(sp,n,f,ds,rg=None): return await pg.evaluate(J,[sp,n,f,ds,rg])
        for nm,a,want in (
          ('고양이 트라마돌 1·1.5·2 정상, 0.4·0.7·3·4 노랑, 5·9 빨강',('cat','트라마돌','BID',[1,1.5,2,.4,.7,3,4,5,9]),[0,0,0,1,1,1,1,2,2]),
          ('개 트라마돌(2~5): 2·4·5 정상, 0.9·1.5·5.5·9 노랑(범위 밖), 11 빨강',('dog','트라마돌','BID',[2,4,5,.9,1.5,5.5,9,11]),[0,0,0,1,1,1,1,2]),
          ('고양이 멜록시캄 1회: 0.05~0.3 정상, 0.4 노랑, 0.7 빨강',('cat','멜록시캄','1회',[.05,.1,.2,.3,.4,.7]),[0,0,0,0,1,2]),
          ('고양이 멜록시캄 매일(SID): 0.1 정상, 0.3은 여전히 빨강',('cat','멜록시캄','SID',[.05,.1,.2,.3]),[0,0,0,2]),
          ('고양이 엔로플록사신 하루 1번: 2.5·5 정상, 0.5·2·8·10 노랑, 12·20 빨강',('cat','엔로플록사신','SID',[2.5,5,.5,2,8,10,12,20]),[0,0,1,1,1,1,2,2]),
          ('고양이 숫자가 없는 약은 공통 범위로(세파졸린 20–30)',('cat','세파졸린','BID',[20,30,40,60,61,15,9]),[0,0,1,1,2,1,1]),
          ('간격을 CRI로 골라도 빨간 표시면 노랑(트라마돌 2–5)',('dog','트라마돌','CRI',[2,5,1,6,30]),[0,0,1,1,1]),
          ('메토클로프라마이드 주사(볼러스 0.2–0.5): 소수점 실수(0.05 이하) 노랑·완전 과량(1 넘음) 빨강만, 그 사이는 안 물음',('dog','메토클로프라마이드','TID',[.2,.3,.5,.06,.1,.15,.6,.8,1,.05,.03,.02,1.1,2,3,5]),[0,0,0,0,0,0,0,0,0,1,1,1,2,2,2,2]),
          ('고양이 메토클로프라마이드 1회도 같음',('cat','메토클로프라마이드','1회',[.2,.5,.1,1,.03,2]),[0,0,0,0,1,2]),
          ('메토클로프라마이드 CRI(하루 1–2): 0.2 이하와 4 넘을 때만 노랑',('dog','메토클로프라마이드','CRI',[1,2,.3,.5,2.5,4,.2,.1,4.1,10,20]),[0,0,0,0,0,0,1,1,1,1,1]),
          ('고양이 메토클로프라마이드 CRI도 같음',('cat','메토클로프라마이드','CRI',[1,2,.5,4,.2,20]),[0,0,0,0,1,1]),
          ('병원이 볼러스 숫자를 고치면 그 숫자로',('dog','메토클로프라마이드','BID',[.1,.3,.6,.7,.03],'1–2 mg/kg/일 CRI (볼러스 0.1–0.3 q8h)'),[0,0,0,2,1]),
          ('볼러스를 물결로, 단위까지 적은 글',('dog','메토클로프라마이드','TID',[.3,1,1.2,.05],'CRI 1~2 mg/kg/일 · 볼러스 0.2~0.5mg/kg q8h'),[0,0,2,1]),
          ('볼러스 뒤 숫자가 시간이면(30분) 공통 숫자로',('dog','메토클로프라마이드','TID',[1.5,4,5],'1–2 mg/kg/일 CRI · 볼러스 30분'),[0,0,2]),
          ('볼러스 뒤 숫자가 부피여도(5–10 mL) 공통 숫자로',('dog','메토클로프라마이드','TID',[1.5,4,5],'1–2 mg/kg/일 CRI · 볼러스 5–10 mL'),[0,0,2]),
          ('병원이 고양이 숫자를 고치면 그 숫자로',('cat','트라마돌','BID',[.7,1.5,3],'3–4 mg/kg q12h · 고양이 0.5–1 q12h'),[0,1,2]),
          ('병원이 고양이 숫자를 지우면 앱의 고양이 숫자(1–2)로',('cat','트라마돌','BID',[1.5,3,5],'3–4 mg/kg q12h'),[0,1,2]),
          ('"하루 1회"는 한 번만이라는 뜻이 아님',('cat','멜록시캄','SID',[.05,.08,.2],'0.1 mg/kg q24h · 고양이 0.03–0.05 mg/kg 하루 1회'),[0,1,2]),
          ('물결(2~5)로 적은 범위도 2에서 5로 읽음',('dog','트라마돌','BID',[2.5,1.5,.9,11],'2~5 mg/kg q12h, 고양이 1~2'),[0,1,1,2]),
          ('mg/kg이 아닌 글(U/kg)은 고양이 숫자를 안 씀 · 적힌 숫자 그대로 견줌',('cat','파모티딘','BID',[.3,.7,9],'0.5–1 U/kg · 고양이 0.25–0.4'),[1,0,1]),
          ('mcg/kg으로 적은 글은 mg/kg으로 바꿔 견줌(5–20 mcg = 0.005–0.02 mg)',('dog','부토르파놀','BID',[.01,.02,.5],'5–20 mcg/kg'),[0,0,1])):
            r=await lv(*a);check(nm,r==want,r)
        # 📏 빨간 표시(약 고르기 창·CRI)도 같은 글을 같은 뜻으로 읽는지: 물결, 간격(q8-12h)·날짜(3~5일)는 용량이 아님, 고양이를 먼저 적은 글
        r=await pg.evaluate('''()=>{const D=[];for(let i=0;i<220;i++)D.push(+(0.01*Math.pow(1.05,i)).toFixed(3));const L=[];let n=0;for(const sp of ['dog','cat'])for(const x0 of RX_DEF.filter(x=>x.n!=='메토클로프라마이드'))for(const f of [x0.f,'1회','BID'])for(const d of D){const x={...x0,d,f},p={id:'q',name:'가짜',species:sp,bw:'4',tasks:[],alerts:[]},e=document.createElement('div');e.innerHTML=rgBox(p,x);if(e.querySelector('.out')){n++;if(!rxSafety(p,[{kind:'rx',x,name:x.n}]).length)L.push([sp,x.n,f,d].join(' '))}}return [n,L.length,L.slice(0,3),RX_DEF.flatMap(x=>['dog','cat'].filter(sp=>rgRed({species:sp},x)).map(sp=>sp+' '+x.n))]}''')
        check('빨간 표시가 뜨는 용량은 하나도 빠짐없이 확인 창이 뜸(메토클로프라마이드를 뺀 약 15개·개/고양이·간격·용량)',r[0]>5000 and r[1]==0,r[:3])
        check('기본 용량은 빨간 표시가 없음(평소에는 창이 안 뜸)',r[3]==[],r[3])
        B="""([sp,n,rg,ds])=>ds.map(d=>{const e=document.createElement('div');e.innerHTML=rgBox({species:sp},{...RX_DEF.find(x=>x.n===n),d,rg});return e.querySelector('.out')?1:0})"""
        for nm,a,want in (('물결로 적은 글: 개 2~5는 1·9만 빨강(q8-12h를 용량으로 안 읽음)',('dog','트라마돌','2~5 mg/kg q8-12h',[1,2,4,9]),[1,0,0,1]),
          ('숫자 하나 + 간격·날짜 글은 빨강 없음',('dog','파모티딘','1 mg/kg q8–12h · 3~5일',[1,8]),[0,0]),
          ('고양이를 먼저 적은 글: 개는 개 숫자로',('dog','트라마돌','고양이 1–2 mg/kg · 개 2–5 mg/kg',[1.5,4,9]),[1,0,1]),
          ('고양이를 먼저 적은 글: 고양이는 고양이 숫자로',('cat','트라마돌','고양이 1–2 mg/kg · 개 2–5 mg/kg',[1.5,4,9]),[0,1,1]),
          ('개·고양이를 같이 적은 글은 둘 다',('dog','트라마돌','개·고양이 3–5 mg/kg',[2,4,6]),[1,0,1])):
            r=await pg.evaluate(B,list(a));check(nm,r==want,r)
        r=await lv('dog','트라마돌','BID',[4,5,1.5,11],'고양이 1–2 mg/kg · 개 2–5 mg/kg');check('확인 창도 고양이를 먼저 적은 글에서 개는 개 숫자로',r==[0,0,1,2],r)
        r=await pg.evaluate("[[8,1],[4,1],[8,0],[25,0]].map(([v,c])=>rgOut('2~20 mcg/kg/min (보통 5~10) · 고양이 1~5',v,!!c))");check('CRI도 물결로 적은 글을 읽음',r==[True,False,False,True],r)
        n=await pg.evaluate("rxSafety({id:'q',name:'가짜',species:'cat',bw:'4',tasks:[],alerts:[]},[{kind:'rx',x:{...RX_DEF.find(x=>x.n==='엔로플록사신'),d:8,f:'SID'},name:'엔로'}]).map(w=>w.m)")
        check('하루 최대 줄이 있으면 같은 말을 두 번 안 함',n==['엔로플록사신 고양이 하루 최대 초과'],n)
        # 진짜 창: ＋ 칸 → 약 고르기 → 빨간 표시 → ✓ 처치 → 확인 창
        op=lambda:pg.evaluate("document.getElementById('rsM').classList.contains('open')")
        box=lambda:pg.evaluate("()=>{const e=document.querySelector('#dpRg .rgbox');return e?(e.classList.contains('out')?'빨강 ':'')+e.textContent:''}")
        async def pick(i,n):
            await pg.evaluate("i=>{tkOpen(i);S.tkTab='plan';tkRender()}",i);await pg.wait_for_timeout(300)
            await pg.click('tr.shadd [data-k=drug].shp >> nth=2');await pg.locator('#dpM .dpc',has_text=n).first.click();await pg.wait_for_timeout(150)
        cnt=lambda i:pg.evaluate("i=>find('care',i).tasks.length",i)
        await pick('h4','트라마돌');await pg.fill('#dpD','4');b1=await box();await pg.fill('#dpD','1.5');b2=await box()
        check('약 고르기 창: 고양이 4는 "고양이 범위(1–2 mg/kg) 밖", 1.5는 표시 없음',b1.startswith('빨강') and '고양이 범위(1–2 mg/kg) 밖' in b1 and not b2.startswith('빨강'),[b1,b2])
        await pg.fill('#dpD','4');await pg.click('[data-act=dpgo]');await pg.wait_for_timeout(300);tx=await pg.inner_text('#rsS')
        check('고양이 트라마돌 4 → 확인 창(노랑)',await op() and '트라마돌 4 mg/kg' in tx and '고양이 참고 범위(1–2 mg/kg)보다 많아요' in tx and await cnt('h4')==0,tx[:120])
        await pg.click('#rsS [data-act=rsback]');await pg.wait_for_timeout(300);await pg.fill('#dpD','1.5');await pg.click('[data-act=dpgo]');await pg.wait_for_timeout(500)
        check('돌아가서 1.5로 고치면 창 없이 바로 걸림',not await op() and await cnt('h4')==1)
        await pick('h4','멜록시캄');await pg.fill('#dpD','0.3');await pg.click('[data-act=dpgo]');await pg.wait_for_timeout(300);tx=await pg.inner_text('#rsS')
        check('고양이 멜록시캄 0.3을 매일로 넣으면 빨강 + "한 번만" 안내',await op() and '한 번만 줄 때' in tx and await pg.locator('#rsS .rsw.r').count()==1,tx[:200])
        # 밤 화면에서도 확인 창 글이 읽히는지 (글자와 바탕의 밝기 차이 4.5 이상)
        CT="""()=>{const L=c=>{const v=c.match(/[\\d.]+/g).slice(0,3).map(x=>{x/=255;return x<=.03928?x/12.92:Math.pow((x+.055)/1.055,2.4)});return .2126*v[0]+.7152*v[1]+.0722*v[2]},R=(a,b)=>{const x=L(a),y=L(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)},H=document.documentElement,o=H.dataset.theme,out=[];
          for(const th of ['light','dark']){H.dataset.theme=th;for(const r of ['','r']){const e=document.querySelector('#rsS .rsw'),k=e.className;e.className='rsw '+r;const bg=getComputedStyle(e).backgroundColor;out.push([th+' '+(r?'빨강':'노랑'),+R(getComputedStyle(e.querySelector('div')).color,bg).toFixed(1),+R(getComputedStyle(e.querySelector('b')).color,bg).toFixed(1)]);e.className=k}}
          if(o)H.dataset.theme=o;else delete H.dataset.theme;return out}"""
        r=await pg.evaluate(CT);check('확인 창 글자가 낮·밤 화면에서 모두 읽힘',all(a>=4.5 and b>=4.5 for _,a,b in r),r)
        await pg.click('#rsS [data-act=rsback]');await pg.wait_for_timeout(300);await pg.click('#dpM [data-act=dpfq][data-v="1회"]');d=await pg.input_value('#dpD');await pg.click('[data-act=dpgo]');await pg.wait_for_timeout(500)
        check('간격을 1회로 바꾸면 0.3 그대로 창 없이 걸림',d=='0.3' and not await op() and await cnt('h4')==2,d)
        await pick('h5','트라마돌');await pg.fill('#dpD','4');b1=await box();await pg.fill('#dpD','1.5');b2=await box()
        check('개는 공통 범위로(4 표시 없음, 1.5는 범위 밖)',not b1.startswith('빨강') and b2.startswith('빨강') and '은(는) 범위 밖' in b2,[b1,b2])
        await pg.click('[data-act=dpgo]');await pg.wait_for_timeout(300);tx=await pg.inner_text('#rsS')
        check('개도 빨간 표시가 뜬 채 ✓ 처치를 누르면 확인 창 · 아직 안 들어감',await op() and '트라마돌 1.5 mg/kg' in tx and '참고 범위 2~5 mg/kg보다 적어요' in tx and '확인하고 넣기' in tx and await cnt('h5')==0,tx[:140])
        await pg.keyboard.press('Escape');await pg.wait_for_timeout(300);st=await pg.evaluate("[document.getElementById('dpM').classList.contains('open'),S.cart.h5.length]")
        check('Esc = 돌아가서 고치기: 약 고르기 창으로 돌아오고 바구니에 안 남음',not await op() and st==[True,0] and await cnt('h5')==0,st)
        await pg.click('[data-act=dpgo]');await pg.wait_for_timeout(300);o=await op();await pg.evaluate("history.back()");await pg.wait_for_timeout(400);st=await pg.evaluate("[document.getElementById('dpM').classList.contains('open'),S.cart.h5.length,document.getElementById('dpD').value]")
        check('뒤로가기도 돌아가서 고치기: 적던 1.5 그대로 · 바구니에 안 남음',o and not await op() and st==[True,0,'1.5'] and await cnt('h5')==0,st)
        await pg.click('[data-act=dpgo]');await pg.wait_for_timeout(300);await pg.click('#rsS [data-act=rsok]');await pg.wait_for_timeout(500)
        check('[확인하고 넣기] → 이유 없이도 들어가고 기록에 남음',not await op() and await cnt('h5')==1 and await pg.evaluate("find('care','h5').logs[0].text.startsWith('💊 약 안전 확인: ⚠ 트라마돌 1.5 mg/kg')"),await pg.evaluate("find('care','h5').logs[0].text"))
        CR="""([i,r])=>{const k=fxCfg().cri.findIndex(c=>c.n==='도부타민'),o=[S.fxOpen,S.fx.crv];S.fxOpen=true;S.fx.crv={[k]:{r}};const e=document.createElement('div');e.innerHTML=fxHtml(find('care',i));[S.fxOpen,S.fx.crv]=o;return /범위 밖/.test([...e.querySelectorAll('.rgl2')].find(x=>/고양이/.test(x.textContent)).textContent)}"""
        r=[await pg.evaluate(CR,a) for a in (['h4',8],['h4',1.5],['h5',8],['h5',1.5])]
        check('도부타민 CRI: 고양이는 1–5로(8 밖, 1.5 안), 개는 2–20 그대로',r==[True,False,False,True],r)
        # 메토클로프라마이드만: 소수점 실수나 완전 과량일 때만 창 (12/27 코드맨) · 주사는 글의 "볼러스 0.2–0.5"로 견줌
        async def meto(f,v):
            await pick('h5','메토클로프라마이드');await pg.click(f'#dpM [data-act=dpfq][data-v="{f}"]');await pg.fill('#dpD',v);r=await box();await pg.click('[data-act=dpgo]');await pg.wait_for_timeout(450);return r
        n0=await cnt('h5');b1=await meto('TID','0.3')
        check('메토클로프라마이드 0.3 TID → 빨간 표시도 창도 없이 걸림',b1!='' and not b1.startswith('빨강') and not await op() and await cnt('h5')==n0+1,b1)
        b1=await meto('TID','0.8');check('0.8 → 빨간 표시("볼러스 범위" 밖)만 뜨고 창 없이 걸림',b1.startswith('빨강') and '볼러스 범위(0.2–0.5 mg/kg) 밖' in b1 and not await op() and await cnt('h5')==n0+2,b1)
        b1=await meto('CRI','2');b2=await meto('CRI','3');check('CRI는 하루 1–2로: 2는 표시 없음, 3은 표시만 · 둘 다 창 없이 걸림',not b1.startswith('빨강') and b2.startswith('빨강') and not await op() and await cnt('h5')==n0+4,[b1,b2])
        await meto('TID','3');tx=await pg.inner_text('#rsS')
        check('0.3을 3으로 잘못 넣으면(10배) 빨강 창 · 아직 안 들어감',await op() and '볼러스 참고 범위 0.2~0.5 mg/kg의 6배예요' in tx and await pg.locator('#rsS .rsw.r').count()==1 and await cnt('h5')==n0+4,tx[:140])
        await pg.click('#rsS [data-act=rsback]');await pg.wait_for_timeout(300);await pg.fill('#dpD','0.03');await pg.click('[data-act=dpgo]');await pg.wait_for_timeout(300);tx=await pg.inner_text('#rsS')
        check('0.03으로 잘못 넣으면(10분의 1) 노랑 창',await op() and '볼러스 참고 범위 0.2~0.5 mg/kg보다 많이 적어요' in tx and await pg.locator('#rsS .rsw.r').count()==0 and await cnt('h5')==n0+4,tx[:140])
        await pg.click('#rsS [data-act=rsok]');await pg.wait_for_timeout(500);check('확인하고 넣기 → 걸림',not await op() and await cnt('h5')==n0+5)
        # ✏ 용량 고치기: 빨간 표시가 뜨는 용량으로 고치면 확인을 눌러야 저장
        async def ed(t,v):
            await pg.evaluate("()=>{document.querySelectorAll('.mask.open').forEach(m=>m.classList.remove('open'));S.tkOpenE={};S.hOpen={...(S.hOpen||{}),old:1};tkOpen('h6','plan')}");await pg.wait_for_timeout(250)
            await pg.click(f'#tk .tpc.rx[data-t={t}]');await pg.click(f'#tk [data-act=rxedit][data-t={t}]');await pg.fill('#rxD',v);await pg.wait_for_timeout(100);await pg.click('#tk [data-act=rxeditsave]');await pg.wait_for_timeout(300)
        nm=lambda t:pg.evaluate("t=>find('care','h6').tasks.find(x=>x.id===t).name",t);lg=lambda:pg.evaluate("(find('care','h6').logs||[]).map(l=>l.text)")
        await ed('e1','4');check('✏ 용량을 범위 안(4)으로 고치면 창 없이 저장',not await op() and '4mg/kg' in await nm('e1') and len(await lg())==1,await nm('e1'))
        await ed('e1','8');tx=await pg.inner_text('#rsS')
        check('✏ 용량을 8로 고치면 확인 창 · 아직 저장 안 됨',await op() and '저장하기 전에' in tx and '확인하고 저장' in tx and '참고 범위 2~5 mg/kg보다 많아요' in tx and '(4mg/kg' in await nm('e1'),tx[:160])
        await pg.click('#rsS [data-act=rsback]');await pg.wait_for_timeout(200);v=await pg.input_value('#rxD')
        check('돌아가서 고치기 → 적던 용량 그대로 · 저장 안 됨 · 기록도 없음',not await op() and v=='8' and '(4mg/kg' in await nm('e1') and len(await lg())==1,v)
        await pg.click('#tk [data-act=rxeditsave]');await pg.wait_for_timeout(200);o=await op();await pg.evaluate("history.back()");await pg.wait_for_timeout(400);v=await pg.input_value('#rxD')
        check('✏ 용량에서도 뒤로가기 = 돌아가서 고치기: 적던 8 그대로 · 처치 창도 안 닫힘',o and not await op() and v=='8' and await pg.is_visible('#rxD') and '(4mg/kg' in await nm('e1'),v)
        await pg.click('#tk [data-act=rxeditsave]');await pg.wait_for_timeout(200);await pg.fill('#rsWhy','통증 심함');await pg.click('#rsS [data-act=rsok]');await pg.wait_for_timeout(400);L=await lg()
        check('확인하고 저장 → 고쳐지고 기록 두 줄(확인·수정)',not await op() and '(8mg/kg' in await nm('e1') and len(L)==3 and L[0].startswith('💊 약 안전 확인: ⚠ 트라마돌 8 mg/kg') and '이유: 통증 심함' in L[0] and L[1].startswith('처치표 수정:'),L[:2])
        await ed('e2','10');red=await pg.locator('#rsS .rsw.r').count();await pg.click('#rsS [data-act=rsok]');await pg.wait_for_timeout(200)
        check('✏ 세레니아 1→10(빨간 표시가 없는 약) → ⛔ · 이유를 안 쓰면 저장 안 됨',red==1 and await op() and '(1mg/kg' in await nm('e2'),[red,await nm('e2')])
        await pg.keyboard.press('Escape');await pg.wait_for_timeout(200)
        r=await pg.evaluate("()=>{const H=document.documentElement,o=H.dataset.theme,q=v=>getComputedStyle(document.querySelector('#rxEditBox [data-act=rxfq][data-v=\"'+v+'\"]')).backgroundColor,out=[];for(const th of ['light','dark']){H.dataset.theme=th;out.push([q('SID'),q('BID')])}if(o)H.dataset.theme=o;else delete H.dataset.theme;return out}")
        check('✏ 고치는 칸에서 고른 간격(SID)이 낮·밤 화면 모두 다른 색으로 보임',all(a!=b for a,b in r),r)
        await ed('e3','0.7');check('✏ 파모티딘 0.5→0.7은 창 없이 저장',not await op() and '(0.7mg/kg' in await nm('e3'),await nm('e3'))
        await ed('e4','0.6');a=[await op(),await nm('e4')];await ed('e4','5');tx=await pg.inner_text('#rsS');o=await op();await pg.click('#rsS [data-act=rsback]');await pg.wait_for_timeout(200)
        check('✏ 메토클로프라마이드 0.3→0.6은 창 없이 저장, 5는 빨강 창 · 저장 안 됨',not a[0] and '(0.6mg/kg' in a[1] and o and '볼러스 참고 범위 0.2~0.5 mg/kg의 10배예요' in tx and '(0.6mg/kg' in await nm('e4'),[a,tx[:120]])
        n0=await cnt('h6');await ed('e1','30');await pg.click('#rsS [data-act=rsback]');await pg.wait_for_timeout(200);await pg.evaluate("shClose()");await pick('h6','암피실린');await pg.fill('#dpD','35');await pg.click('[data-act=dpgo]');await pg.wait_for_timeout(300);tx=await pg.inner_text('#rsS');await pg.click('#rsS [data-act=rsok]');await pg.wait_for_timeout(500)
        check('고치다 만 용량이 다음 약 넣기에 안 섞임(암피실린만 새로 들어감)','확인하고 넣기' in tx and '암피실린 35 mg/kg' in tx and '트라마돌' not in tx and await cnt('h6')==n0+1 and '(8mg/kg' in await nm('e1'),[tx[:80],await nm('e1')])
        # 💧 수액 칸의 CRI: "⚠ 범위 밖"이 뜬 채로 걸면 한 번 묻기
        FX="""([i,r])=>{document.querySelectorAll('.mask.open').forEach(m=>m.classList.remove('open'));const k=fxCfg().cri.findIndex(c=>c.n==='도부타민');S.fx={t:0,b:500,rate:"",mlh:"",add:{},adv:{},cri:{[k]:true},crv:{[k]:{r}},mix:false,mx:{},crV:50};tkOpen(i);fxGo(find('care',i))}"""
        n0=await cnt('h4');await pg.evaluate(FX,['h4','8']);await pg.wait_for_timeout(300);tx=await pg.inner_text('#rsS')
        check('고양이 도부타민 CRI 8 → 확인 창(고양이 1~5) · 아직 안 걸림',await op() and '도부타민 CRI 8 mcg/kg/min' in tx and '고양이 참고 범위 1~5 mcg/kg/min보다 많아요' in tx and await cnt('h4')==n0,tx[:160])
        await pg.click('#rsS [data-act=rsback]');await pg.wait_for_timeout(200);k=await pg.evaluate("Object.values(S.fx.crv)[0].r");check('돌아가기 → 적은 속도 그대로 · 안 걸림',not await op() and k=='8' and await cnt('h4')==n0,k)
        await pg.evaluate(FX,['h4','8']);await pg.wait_for_timeout(200);await pg.click('#rsS [data-act=rsok]');await pg.wait_for_timeout(500);T=await pg.evaluate("find('care','h4').tasks.slice(-2).map(t=>[t.name.slice(0,8),!!t.why])")
        check('확인하고 넣기 → 수액·CRI가 한 번만 걸리고 CRI에 확인 기록',not await op() and await cnt('h4')==n0+2 and [x[1] for x in T]==[False,True],T)
        n0=await cnt('h4');await pg.evaluate(FX,['h4','3']);await pg.wait_for_timeout(300);check('고양이 도부타민 3은 묻지 않고 걸림',not await op() and await cnt('h4')==n0+2)
        r=await pg.evaluate("[['메토클로프라마이드',.1],['메토클로프라마이드',.02],['메토클로프라마이드',.2],['메토클로프라마이드',.006],['푸로세마이드',.1]].map(([n,r])=>fxCriW({species:'dog'},{cri:[{n,r,u:'mg/kg/h',rg:'0.04–0.08 mg/kg/h',on:true}]}).length)")
        check('수액 칸 CRI 이름을 메토클로프라마이드로 바꿔 써도 소수점 실수·완전 과량일 때만(다른 약은 범위 밖이면 늘)',r==[0,0,1,1,1],r)
        await pg.evaluate("document.querySelectorAll('.mask.open').forEach(m=>m.classList.remove('open'))")
        # 위험 약 두 번째 확인자
        await pg.evaluate("localStorage.setItem('whoRecent','김간호|박간호');tDone(find('care','h3'),'t9',{by:'김간호'})");await pg.wait_for_timeout(1200)
        btn=await pg.evaluate("[...document.querySelectorAll('#dckS [data-act=dckpick]')].map(b=>b.textContent)")
        check('인슐린 완료 → 두 번째 확인자 카드 (준 사람 빼고)', await pg.evaluate("document.getElementById('dckM').classList.contains('open')") and '박간호' in btn and '김간호' not in btn, btn)
        await pg.evaluate("document.querySelector('#dckS [data-act=dckpick][data-v=\"박간호\"]').click()");await pg.wait_for_timeout(1500)
        h=get('/rooms/songpa-baro-care/care_patients/h3/tasks/0/h')[-1];lg=get('/rooms/songpa-baro-care/care_patients/h3/logs')[0]['text']
        check('확인자 기록·케어 기록에 확인: 박간호', h.get('ck',{}).get('by')=='박간호' and '확인: 박간호' in lg, [h.get('ck'),lg])
        check('errors []', not errs, errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED')
asyncio.run(main())
