# 📱 처방 화면이 폰에서 글이 아무리 길어도 안 깨지는지: 옆으로 안 밀림 · 약마다 숫자 7칸이 다 보임(폰=리스트 줄, 넓은 화면=종이 모양 줄, 둘 중 하나만)
#    · 폰 배치(12/27): 약이 첫 화면에 바로 보임 · 맨 위 줄에 지금 환자 이름·체중 · 환자는 옆으로 미는 칩 한 줄 · [짓기 시작]·[다 지었어요]는 맨 아래 줄(약을 안 가림) · 눕힌 폰도 같은 배치 · 넓은 화면은 예전 그대로
#    · 바뀐 것이 없으면 다시 안 그림(누르는 순간 버튼이 새것으로 바뀌지 않게) · 환자가 바뀌면 맨 위부터
#    · 같은 약 안쪽 줄은 바짝, 약과 약 사이는 그보다 넓게(가는 줄) · 숫자가 줄 중간에서 안 쪼개짐 · 글자끼리 안 겹침 · 버튼이 화면 안에 있음 · 탭을 진짜로 누르면 바뀜 · 글씨 1.5배
# `python3 -m http.server 8123` 후 실행 (자료는 모두 가짜)
import asyncio,re,sys
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main(')[0];exec(src)
def I(n,u,q,qt,ea,dy,tt,rt='PO',**k): return dict({'n':n,'u':u,'q':q,'qt':qt,'ea':ea,'dy':dy,'tt':tt,'rt':rt},**k)
def R(id,no,t,items,nm,**k): return dict({'id':id,'no':no,'nm':nm,'ow':'김○수','t':t,'sp':'Canine','sx':'Spayed Female','age':'7Y','bw':6,'days':3,'items':items,'v':'2026-12-26-a'},**k)
LONG=[I('Amoxicillin/Clavulanate potassium 62.5mg (아목시실린/클라불란산) 츄어블정 반려동물용','mg/kg',20,11200,179.2,2,28),
 I('SID Prednisolone 5mg (PDS)','mg/kg',1,18,3.6,1,3,uf='sid'),
 I('세프포독심프록세틸현탁용분말유한양행제네릭대용량100mg','mg/kg',5,1020.5,10.205,3,84,'외용'),
 I('Trimethoprim-sulfamethoxazole-combination-480mg','mg/cat',0.125,0.306,100.25,2,14,'PO',uf='bid'),
 I('Famotidine 20mg','mg/kg',3,108,5.4,2,6),
 I('SID Prednisolone 5mg mg/kg sid     1     18    3.6   1   3 PO Camostat mesilate 200mg','mg/kg',3,108,.54,2,6),
 I('Carprofen 75mg','','','','','','','',raw='mg/kg 4.4/2 - - 2 6 PO 식후 30분 안에 꼭 먹이세요')]
NM='코코넛프렌치불도그사랑이두번째이름길다'
LIST=[R('a1','1003600','2026-12-26T20:01:00',LONG,NM,ow='남○○○○○수',sp='Feline (Korean Short Hair)',sx='Castrated Male',age='11Y 10M',bw=12.35,days=14,v=''),
      R('a2','1003600','2026-12-26T19:01:00',LONG[:2],NM,ow='남○○○○○수'),R('b1','90002','2026-12-26T18:02:00',[I('Famotidine 10mg','mg/kg',.5,18,1.8,2,6)],'나비')]
LOOK=r"""()=>{const W=document.documentElement.clientWidth,rx=document.querySelector('#rxv'),bad=[],PH=getComputedStyle(rx.querySelector('.rxv-pts')||rx).overflowX==='auto'&&!!rx.querySelector('.rxv-pts')&&getComputedStyle(rx.querySelector('.rxv-phd')).display!=='none',vis=e=>{const s=getComputedStyle(e);return s.display!=='none'&&s.visibility!=='hidden'&&e.getClientRects().length>0};
 if(rx.scrollWidth>rx.clientWidth)bad.push('옆으로 밀림 '+(rx.scrollWidth-rx.clientWidth)+'px');
 rx.querySelectorAll('*').forEach(e=>{if(!vis(e)||e.closest('.stamp')||PH&&e.closest('.rxv-pt'))return;const r=e.getBoundingClientRect();if(r.right>W+1||r.left<-1)bad.push('화면 밖 '+(e.className||e.tagName)+' '+(e.textContent||'').trim().slice(0,14))});
 const T=[],w=document.createTreeWalker(rx,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(!n.data.trim()||!vis(n.parentElement)||PH&&n.parentElement.closest('.rxv-pt'))continue;const g=document.createRange();g.selectNodeContents(n);[...g.getClientRects()].forEach(r=>{if(r.width>1)T.push([r,n.parentElement.closest('.mkbar,.bar,.rxv-top,.rxv-act'),n.data.trim().slice(0,12)])})}
 for(let i=0;i<T.length;i++)for(let j=i+1;j<T.length;j++){const a=T[i],b=T[j];if(a[1]===b[1]&&Math.min(a[0].right,b[0].right)-Math.max(a[0].left,b[0].left)>2&&Math.min(a[0].bottom,b[0].bottom)-Math.max(a[0].top,b[0].top)>5)bad.push('글자 겹침 '+a[2]+' × '+b[2])}
 // 약마다: 보이는 값 줄은 하나뿐이고, 처방의 숫자·단위·경로가 다 있고, 숫자가 줄 중간에서 안 쪼개져요
 const P=rxvGroups().find(x=>x.pk===RXV.sel),cur=P.list.find(g=>g.id===RXV.tab[P.pk])||P.list[0],N=[...rx.querySelectorAll('.rxv-paper td.dn')].filter(vis).map(x=>x.parentElement);let seen=0;
 if(N.length!==cur.r.items.length)bad.push('약 이름 줄 '+N.length+'/'+cur.r.items.length);
 cur.r.items.forEach((it,i)=>{const L=[];let e=N[i]&&N[i].nextElementSibling;while(e&&!e.querySelector('td.dn')){if(vis(e)&&!e.querySelector('.wm')&&!e.classList.contains('rxv-sp'))L.push(e);e=e.nextElementSibling}
  const want=it.raw?0:1;if(L.length!==want){bad.push('값 줄 '+L.length+'개 · '+it.n.slice(0,12));return}if(it.raw){if(!rx.querySelector('.rxv-paper').innerText.includes(it.raw))bad.push('읽은 글자 안 보임');return}
  const t=((PH?N[i].innerText+' ':'')+L[0].innerText).replace(/\s+/g,' '),k=t.split(' ');/* 폰은 알 수(EA)가 이름 옆에 있어요 */[it.q,it.qt,it.ea,it.dy,it.tt,it.rt].forEach(v=>{if(!k.includes(String(v)))bad.push('안 보임 '+v+' · '+it.n.slice(0,12))});if(!t.includes(it.u+(it.uf?' '+it.uf:'')))bad.push('단위 안 보임 '+it.n.slice(0,12));seen++;
  [...L[0].querySelectorAll('b,td'),...(PH?N[i].querySelectorAll('.rxv-ve b'):[])].filter(x=>vis(x)&&/^[\d.]+$/.test(x.textContent.trim())).forEach(x=>{const g=document.createRange();g.selectNodeContents(x);if(new Set([...g.getClientRects()].map(r=>Math.round(r.top))).size>1)bad.push('숫자 쪼개짐 '+x.textContent)})});
 // 줄 간격: 약마다 글자 줄의 가운데 높이를 재요. 안쪽 = 이름 마지막 줄 → 첫 값 줄, 사이 = 앞 약의 마지막 글자 줄 → 다음 약 이름
 const mids=r=>{const g=document.createRange();g.selectNodeContents(r);return [...g.getClientRects()].filter(x=>x.width>1&&x.height>5).map(x=>(x.top+x.bottom)/2)};const G=[...rx.querySelectorAll('.rxv-paper .rxv-g')].map(b=>{const t=[...b.querySelectorAll('tr')].filter(x=>vis(x)&&!x.classList.contains('rxv-sp'));const n=mids(t[0].querySelector('td.dn .rxv-nn')),v=t[1]&&!t[1].querySelector('.wm')?mids(t[1]):[];return {n0:Math.min(...n),n1:Math.max(...n),v0:v.length?Math.min(...v):0,end:Math.max(...t.flatMap(x=>mids(x))),line:parseFloat(getComputedStyle(b).borderTopWidth)}});
 const inn=Math.max(...G.filter(x=>x.v0).map(x=>x.v0-x.n1)),btw=Math.min(...G.slice(1).map((x,i)=>x.n0-G[i].end));
 // 버튼 글자가 세로로 쪼개지지 않아요(두 줄까지만)
 rx.querySelectorAll('button').forEach(b=>{if(!vis(b)||b.classList.contains('picbtn'))return;const g=document.createRange();g.selectNodeContents(b);const n=new Set([...g.getClientRects()].map(r=>Math.round(r.top/8))).size;if(n>2)bad.push('버튼 글자 '+n+'줄 · '+b.textContent.trim().slice(0,10))});
 return {bad:[...new Set(bad)].slice(0,6),inn:Math.round(inn),btw:Math.round(btw),line:G.slice(1).every(x=>x.line>=1),seen,cnt:rx.querySelector('.rxv-hd th').firstChild.data.trim(),phone:!![...rx.querySelectorAll('tr.rxv-vp')].filter(vis).length,paper:!![...rx.querySelectorAll('tr.rxv-vl')].filter(vis).length}}"""
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},"rooms":{"songpa-baro-care":{}}})
    ok=True;errs=[]
    def check(n,c,x=''):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n+('' if c else ' → '+str(x)[:400]))
        if not c: ok=False
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        async def one(w,zoom=1):
            nm=f'{w}px'+(f'·글씨 {zoom}배' if zoom!=1 else '')
            ctx=await b.new_context(viewport={'width':w,'height':780},has_touch=w<=640);pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));ST={}
            await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2)
            async def rx(route): await route.fulfill(json={'ok':1,'hb':{'age':5,'st':'ok'},'st':ST,'done':[],'list':[{'q':i+1,'at':9-i,'r':x} for i,x in enumerate(LIST)]},headers={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'})
            await pg.route(re.compile(r'https://photo\.baroah\.co\.kr:8443/rx.*'),rx)
            await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500);await pg.evaluate("rxvOpen()")
            if zoom!=1: await pg.evaluate(r"z=>{const c=document.getElementById('rxvCss');c.textContent=c.textContent.replace(/font-size:([\d.]+)px/g,(m,a)=>'font-size:'+a*z+'px');rxvRender()}",zoom)
            await pg.wait_for_function("document.querySelectorAll('#rxv .rxv-pt').length===2&&!!document.querySelector('#rxv .mki')",timeout=20000);await pg.wait_for_timeout(300);r=await pg.evaluate(LOOK);phone=w<=640
            check(f'{nm}: 긴 이름·단위·숫자에도 안 깨지고, 약 6개의 숫자가 다 보여요(못 읽은 1개는 읽은 글자)',not r['bad'] and r['seen']==6 and r['cnt']=='약 7개',r)
            check(f'{nm}: '+('폰 리스트 줄만' if phone else '종이 모양 줄만')+' 보여요',r['phone']==phone and r['paper']==(not phone),r)
            check(f'{nm}: 같은 약 안쪽 줄은 바짝 붙고(줄에서 줄 {r["inn"]}px), 약과 약 사이는 더 넓고({r["btw"]}px) 가는 줄이 있어요',r['inn']<=21*zoom and r['btw']>=r['inn']+5 and r['btw']<=32*zoom and r['line'],r)
            # 짓는 중(긴 이름 두 명) · 사진 있음 · 수의사 확인 · 긴 알림 · 되돌리기 줄
            ST['a1:1003600']={'by':'김테크니션·박간호조무사','at':1766750000000,'nm':'x','no':'1'};await pg.evaluate("RXV.pic['a1']={url:'data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7'};rxvPoll()");await pg.wait_for_function("document.querySelectorAll('#rxv .rxv-mkb button').length===2",timeout=20000);await pg.wait_for_timeout(200);r=await pg.evaluate(LOOK)
            cov=await pg.evaluate("(()=>{const a=document.querySelector('#rxv .mki').getBoundingClientRect(),t=document.querySelector('.rxv-paper .hosp').getBoundingClientRect(),s=document.querySelector('.rxv-paper .stamp').getBoundingClientRect();const m=document.querySelector('#rxv .mkbar'),act=document.querySelector('#rxv .rxv-act');return innerWidth<=640?act.contains(m)&&a.bottom<=innerHeight+1&&a.top>=act.getBoundingClientRect().top-1&&t.height===0&&s.height===0:!act.contains(m)&&a.bottom<=t.top+1})()")
            check(f'{nm}: 짓는 사람 이름이 길어도 [내가 이어서]·[취소]가 화면 안에 있고, 처방전을 안 가려요(폰은 맨 아래 줄 안, 넓은 화면은 병원 이름 위)',not r['bad'] and cov and await pg.evaluate("document.querySelectorAll('#rxv .rxv-mkb button').length")==2,[r,cov])
            await pg.evaluate("(()=>{document.querySelector('#rxv [data-rv=done]').click();document.querySelector('#rxv').scrollTop=99999})()");await pg.wait_for_timeout(200);r=await pg.evaluate(LOOK)
            check(f'{nm}: 수의사 확인 칸도 안 깨져요',not r['bad'] and await pg.evaluate("!!document.querySelector('#rxv [data-rv=vcyes]')"),r)
            await pg.evaluate("(()=>{RXV.vc=null;RXV.note='📦 약장 앱 재고에서 뺐어요 · 고친 처방이라 늘어난 만큼만 뺐어요 · 연결 안 된 약 2개는 약장 앱에서 연결해 주세요 · 재고가 모자란 약: 아목시실린클라불란산 62.5, 팔렉신캡슐 500';RXV.nt=1;rxvRender()})()");r=await pg.evaluate(LOOK)
            check(f'{nm}: 긴 알림은 화면 폭을 다 쓰고, [확인]이 한 줄이에요',not r['bad'] and await pg.evaluate("document.querySelector('#rxv .bar').offsetWidth>=Math.min(innerWidth*.85,900)") and await pg.evaluate("document.querySelector('#rxv .bar button').offsetHeight<document.querySelector('#rxv .bar').offsetHeight+1&&document.querySelector('#rxv .bar button').offsetWidth>document.querySelector('#rxv .bar button').offsetHeight*.9"),r)
            # 같은 환자의 다른 장: 진짜 손가락(마우스) 누르기로 바뀌어요
            await pg.evaluate("(()=>{RXV.note='';rxvRender();const t=document.querySelectorAll('#rxv .rxv-tab .rxv-tl')[1];t.scrollIntoView({block:'center'})})()");x,y=await pg.evaluate("(()=>{const r=document.querySelectorAll('#rxv .rxv-tab .rxv-tl')[1].getBoundingClientRect();return [r.left+15,r.top+r.height/2]})()")
            await pg.mouse.click(x,y);await pg.wait_for_timeout(200);r=await pg.evaluate(LOOK)
            check(f'{nm}: 다른 장 탭을 진짜로 누르면 그 장으로 바뀌어요',await pg.evaluate("document.querySelectorAll('#rxv .rxv-tab')[1].classList.contains('on')") and r['cnt']=='약 2개' and r['seen']==2 and not r['bad'],r)
            # 숫자 줄을 눌러도 ✅ (줄이 촘촘해서 누르는 곳을 약 한 덩어리로 넓혔어요)
            q='#rxv tr.rxv-v'+('p' if phone else 'l');await pg.evaluate("q=>document.querySelector(q).scrollIntoView({block:'center'})",q);x,y=await pg.evaluate("q=>{const r=document.querySelector(q).getBoundingClientRect();return [r.left+60,r.top+r.height/2]}",q)
            await pg.mouse.click(x,y);await pg.wait_for_timeout(200);check(f'{nm}: 숫자 줄을 눌러도 그 약에 ✅가 돼요',await pg.evaluate("q=>document.querySelector('#rxv td.dn').innerText.includes('✅')&&document.querySelector(q).classList.contains('ckd')",q))
            await ctx.close()
        # 📱 폰 배치: 흔한 처방(약 5개) · 환자 여러 명
        DAY=[I('Amoxicillin/Clavulanate 62.5mg','mg/kg',12.5,450,7.2,2,6),I('Prednisolone 5mg (PDS)','mg/kg',.5,9,1.8,1,3,uf='sid'),I('Famotidine 10mg','mg/kg',.5,18,1.8,2,6),I('Omeprazole 20mg','mg/kg',1,36,1.8,2,6),I('Maropitant 16mg','mg/kg',2,36,2.25,1,3,uf='sid')]
        PT=lambda i,nm,it=None,**k:R(f'p{i}',f'9100{i}',f'2026-12-27T1{i}:05:00',it or DAY,nm,**k)
        async def fit(w,h,n=6,theme='light'):
            nm=f'{w}×{h}';wide=not(w<=640 or h<=480 and w<=960);L=[PT(i,x) for i,x in enumerate(['초코','나비','보리','코코넛프렌치불도그','두부','콩이'][:n])];L[0]['bw']=6;ST={};D=[]
            if n>1: L[-1]['items']=DAY[:2]+[I('Famotidine 20mg','mg/kg',3,108,5.4,2,6)]  # 맨 끝 환자는 🔴 경고
            ctx=await b.new_context(viewport={'width':w,'height':h},has_touch=w<=960);pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2)
            async def rx(route):
                if route.request.method=='POST':
                    try: D.append(route.request.url.split('/rx')[1])
                    except Exception: pass
                await route.fulfill(json={'ok':1,'hb':{'age':5,'st':'ok'},'st':ST,'done':[],'list':[{'q':i+1,'at':99-i,'r':x} for i,x in enumerate(L)]},headers={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'})
            await pg.route(re.compile(r'https://photo\.baroah\.co\.kr:8443/rx.*'),rx);await pg.add_init_script("try{localStorage.setItem('themeMode','%s')}catch(e){}"%theme)
            await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_function("typeof OKD!=='undefined'&&OKD",timeout=20000);await pg.evaluate("rxvOpen()");await pg.wait_for_function("n=>document.querySelectorAll('#rxv .rxv-pt').length===n",arg=n,timeout=20000);await pg.wait_for_timeout(250)
            S="""()=>{const q=s=>document.querySelector('#rxv '+s),B=e=>{if(!e||!e.getClientRects().length)return null;const r=e.getBoundingClientRect();return {l:r.left,t:r.top,r:r.right,b:r.bottom,w:r.width,h:r.height}},act=B(q('.rxv-act')),D=[...document.querySelectorAll('#rxv .rxv-paper .rxv-g')].map(B),top=B(q('.rxv-top')),st=q('.rxv-pts'),on=B(q('.rxv-pt.on')),S=B(st);
              return {W:innerWidth,H:innerHeight,top,act,strip:S&&{...S,sw:st.scrollWidth,cw:st.clientWidth,sl:st.scrollLeft,ov:getComputedStyle(st).overflowX},on,chip:Math.min(...[...document.querySelectorAll('#rxv .rxv-pt')].map(e=>(B(e)||{h:99}).h)),d1:D[0]&&D[0].t,see:act?D.filter(d=>d.b<=act.t+1&&d.t>=top.b-1).length:0,who:(e=>e&&e.getClientRects().length?e.innerText.replace(/\s+/g,' ').trim():'')(q('.rxv-who')),ttl:!!B(q('.rxv-ttl')),mk:B(q('.mki')),mkin:!!(q('.rxv-act')&&q('.rxv-act .mkbar')),btn:[...document.querySelectorAll('#rxv .rxv-act button')].filter(e=>e.getClientRects().length).map(e=>{const r=B(e);return [e.dataset.rv,Math.round(r.w),Math.round(r.h),r.l>=0&&r.r<=innerWidth+1&&r.b<=innerHeight+1]}),phd:B(q('.rxv-phd')),hosp:!!B(q('.hosp')),over:rxvEl().scrollWidth-rxvEl().clientWidth,sc:rxvEl().scrollTop}}"""
            r=await pg.evaluate(S)
            if wide:
                check(f'{nm}: 넓은 화면은 예전 그대로예요(왼쪽 환자 목록 · 종이 머리 · [짓기 시작했어요]는 처방전 위에 · 폰용 글은 안 보임)',r['ttl'] and r['who']=='' and not r['phd'] and r['hosp'] and not r['mkin'] and r['strip']['ov']=='visible' and r['strip']['r']<230 and '했어요' in await pg.evaluate("document.querySelector('#rxv .mkgo').innerText") and '이 장 삭제' in await pg.evaluate("document.querySelector('#rxv [data-rv=del].dl').innerText"),r)
                await pg.evaluate("(()=>{rxcOff(RXV.tm);RXV.run++})()")# 3초마다 도는 확인을 멈춰 두고(그것이 다시 그려 주는 것에 기대지 않게)
                await pg.set_viewport_size({'width':390,'height':780});await pg.wait_for_function("!!document.querySelector('#rxv .rxv-act .mkbar')",timeout=5000);r=await pg.evaluate(S);check(f'{nm} → 390px로 좁히면(돌리면) 바로 폰 배치로 바뀌어요',r['mkin'] and r['who'].endswith('초코 6kg') and r['over']<=0,r)
                await pg.set_viewport_size({'width':w,'height':h});await pg.wait_for_function("!document.querySelector('#rxv .rxv-act .mkbar')",timeout=5000);r=await pg.evaluate(S);check(f'{nm}: 다시 넓히면 넓은 배치로',not r['mkin'] and r['who']=='' and r['hosp'],r);return await ctx.close()
            low=h<=480;need=2 if low else 5 if h>=740 else 4
            check(f'{nm}: 스크롤하지 않아도 약이 {need}개 넘게 보여요(첫 약이 위에서 {round(r["d1"])}px · 보이는 약 {r["see"]}개)',r['d1']<=(195 if n>1 else 145) and r['see']>=(need if n>1 else 5) and r['over']<=0,r)
            check(f'{nm}: 맨 위 줄은 지금 보는 환자 이름과 체중이에요(한 줄, 58px 이하)',r['who'].endswith('초코 6kg') and not r['ttl'] and r['top']['h']<=58,r)
            check(f'{nm}: 맨 아래 한 줄에 [짓기 시작]·[2명]·[다 지었어요]·[🗑]가 다 있고 누르기 충분해요(처방전을 안 가림)',[x[0] for x in r['btn']]==['mkstart','mkstart2','done','del'] and all(x[3] and x[1]>=40 and x[2]>=(42 if low else 48) for x in r['btn']) and r['act']['h']<=(60 if low else 66) and abs(r['act']['b']-r['H'])<=1 and r['mk']['t']>=r['act']['t'],r)
            check(f'{nm}: 그림만 있는 단추(소리·삭제)에도 읽어 주는 이름이 있어요',await pg.evaluate("['snd','del'].every(v=>{const b=document.querySelector(`#rxv [data-rv=${v}]`);return !!b.getAttribute('aria-label')&&b.innerText.trim().length<=2})"))
            await pg.evaluate("(()=>{window._g=rxvGroups;rxvGroups=()=>{throw new Error('그리기 오류 흉내')};rxvRender();window._e=!document.querySelector('#rxv .rxv-act');rxvGroups=_g;rxvRender()})()");check(f'{nm}: 그리다 오류가 난 뒤에도 다음 번에 그대로 돌아와요(바뀐 것이 없다고 안 그리지 않아요)',await pg.evaluate("_e&&!!document.querySelector('#rxv .rxv-act')&&document.querySelectorAll('#rxv .rxv-g').length===5"));r=await pg.evaluate(S)
            if n==1: check(f'{nm}: 환자가 한 명이면 칩 줄은 안 보여요(맨 위 줄에 이미 있어서)',r['strip'] is None,r);return await ctx.close()
            t=await pg.evaluate("[document.querySelector('#rxv .rxv-top .meta').innerText.trim(),[...document.querySelectorAll('#rxv .rxv-pt.bad')].map(e=>e.getBoundingClientRect().left>=innerWidth-20)]");check(f'{nm}: 경고 난 다른 환자가 칩 줄 밖에 있어도 맨 위 줄에 "대기 {n}장 · 경고 1명"으로 보여요',t[0]==f'대기 {n}장 · 경고 1명' and len(t[1])==1 and (t[1][0] or w>700),t)
            s=r['strip'];check(f'{nm}: 환자 {n}명이 한 줄 칩이에요(옆으로 밀기 · 세로로 안 쌓임 · 높이 44px 넘음)',s['l']<=1 and s['r']>=r['W']-1 and s['h']<=56 and r['chip']>=44 and s['ov']=='auto' and (s['sw']>s['cw']+20 or w>700),r)
            # 바뀐 것이 없으면 다시 안 그려요 → 누르는 순간 버튼이 바뀌지 않고, 칩 줄 자리도 그대로
            await pg.evaluate("(()=>{document.querySelector('#rxv [data-rv=done]')._m=1;document.querySelector('#rxv .rxv-pts').scrollLeft=9999;window._sl=document.querySelector('#rxv .rxv-pts').scrollLeft})()");await pg.evaluate("rxvPoll()");await pg.wait_for_timeout(500)
            check(f'{nm}: 새 소식이 없으면 화면을 다시 안 그려요(누르던 버튼이 그대로)',await pg.evaluate("document.querySelector('#rxv [data-rv=done]')._m===1&&document.querySelector('#rxv .rxv-pts').scrollLeft===_sl"))
            ST['p1:91001']={'by':'박간호','at':1766750000000,'nm':'나비','no':'91001'};await pg.evaluate("rxvPoll()");await pg.wait_for_function("!!document.querySelector('#rxv .rxv-pt.mk')",timeout=5000);check(f'{nm}: 다시 그려져도 밀어 둔 칩 자리는 그대로예요',abs(await pg.evaluate("document.querySelector('#rxv .rxv-pts').scrollLeft-_sl"))<=60,await pg.evaluate("[document.querySelector('#rxv .rxv-pts').scrollLeft,_sl]"))
            await pg.evaluate("(()=>{RXV.st['p0:91000']={by:'김간호',at:Date.now(),nm:'x',no:'1'};rxvRender()})()");q=await pg.evaluate("(()=>{const g=document.createRange();g.selectNodeContents(document.querySelector('#rxv .mkt'));return [new Set([...g.getClientRects()].map(r=>Math.round(r.top/6))).size,document.querySelector('#rxv .rxv-act').getBoundingClientRect().height,document.querySelector('#rxv .mkt').innerText]})()");check(f'{nm}: 누가 짓는 중인지 한 줄로 보여요(버튼 줄 전체 {round(q[1])}px)',q[0]<=2 and '김간호' in q[2] and '짓는 중' in q[2] and q[1]<=(60 if low else 116),q);await pg.evaluate("(()=>{delete RXV.st['p0:91000'];rxvRender()})()")
            # 아래로 밀어 둔 채 칩을 진짜로 누르면: 그 환자로, 맨 위부터, 칩이 줄 안에 다 보임
            await pg.evaluate("(()=>{const o=rxvEl(),t=document.querySelector('#rxv .rxv-pts'),c=document.querySelectorAll('#rxv .rxv-pt')[3];t.scrollLeft=c.offsetLeft-40;o.scrollTop=12})()");await pg.wait_for_timeout(100);x,y=await pg.evaluate("(()=>{const r=document.querySelectorAll('#rxv .rxv-pt')[3].getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
            await pg.mouse.click(x,y);await pg.wait_for_timeout(250);r=await pg.evaluate(S);check(f'{nm}: 칩을 누르면 그 환자로 바뀌고 맨 위부터 보여요 · 고른 칩이 줄 안에 다 보여요',"코코넛프렌치불도그" in r['who'] and '6kg' in r['who'] and r['sc']==0 and r['on'] and r['on']['l']>=-1 and r['on']['r']<=r['W']+1,r)
            # 다 지었어요 → 다음 환자가 맨 위부터
            await pg.evaluate("rxvEl().scrollTop=9999");await pg.evaluate("document.querySelector('#rxv [data-rv=done]').click()");await pg.wait_for_timeout(250);r=await pg.evaluate(S);b2=await pg.evaluate("(()=>{const b=document.querySelector('#rxv .bar').getBoundingClientRect(),a=document.querySelector('#rxv .rxv-act').getBoundingClientRect();return b.bottom<=a.top+1&&b.left>=0&&b.right<=innerWidth})()")
            check(f'{nm}: [다 지었어요]를 누르면 다음 환자가 맨 위부터 보이고, 되돌리기 줄은 버튼 줄을 안 가려요 · 그 환자의 칩이 줄 안으로 들어와요',"코코넛" not in r['who'] and r['sc']==0 and b2 and r['on'] and r['on']['l']>=-1 and r['on']['r']<=r['W']+1,(r['who'],r['sc'],b2,r['on']));await pg.evaluate("rxvUndo()")
            # 보고 있는 환자의 고친 처방이 새로 오면: 그 장이 맨 위부터
            await pg.evaluate("(()=>{RXV.sel=rxvGroups()[0].pk;rxvRender();rxvEl().scrollTop=9999})()");L.append(R('pn','91000','2026-12-27T19:55:00',DAY[:4],'초코'));await pg.evaluate("rxvPoll()");await pg.wait_for_function("document.querySelectorAll('#rxv .rxv-tab').length===2",timeout=5000);r=await pg.evaluate(S);t=await pg.evaluate("(()=>{const t=document.querySelector('#rxv .rxv-tab.on'),r=t.getBoundingClientRect();return [t.innerText.replace(/\\s+/g,' ').trim(),r.top>=0&&r.bottom<=innerHeight,document.querySelector('#rxv .rxv-hd th').firstChild.data]})()")
            check(f'{nm}: 보던 환자의 고친 처방이 오면 새 장이 맨 위부터 보여요',r['sc']==0 and t[0].startswith('19:55 최근') and t[1] and t[2]=='약 4개',(r['sc'],t))
            # 체중·일수가 없으면 조용히 비우지 않아요 / 두 번 출력
            L[:]=[PT(7,'까미',bw='',days=0),PT(8,'까미2')];L.append(dict(L[1],id='p9'));await pg.evaluate("rxvPoll()");await pg.wait_for_function("document.querySelectorAll('#rxv .rxv-pt').length===2",timeout=5000);await pg.wait_for_timeout(100);t=await pg.evaluate("document.querySelector('#rxv').innerText")
            check(f'{nm}: 처방전에 체중·일수가 없으면 "안 적힘"이라고 보여요','체중 안 적힘' in t and '일수 안 적힘' in t and 'kg' not in await pg.evaluate("document.querySelector('#rxv .rxv-who').innerText"),t[:300]);await ctx.close()
        await asyncio.gather(one(280),one(360),one(412),one(360,1.5));await asyncio.gather(one(641),one(820),one(1280));await asyncio.gather(fit(360,680),fit(360,780),fit(390,780,1),fit(412,860));await asyncio.gather(fit(800,360),fit(640,360),fit(820,1180),fit(1280,800,3))
        await b.close()
    print('errors',errs);print('ALL OK' if ok and not errs else 'SOME FAILED');sys.exit(0 if ok and not errs else 1)
asyncio.run(main())
