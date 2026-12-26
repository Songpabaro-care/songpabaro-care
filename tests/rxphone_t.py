# 📱 처방 화면이 폰에서 글이 아무리 길어도 안 깨지는지: 옆으로 안 밀림 · 약마다 숫자 7칸이 다 보임(폰=리스트 줄, 넓은 화면=종이 모양 줄, 둘 중 하나만)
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
LOOK=r"""()=>{const W=document.documentElement.clientWidth,rx=document.querySelector('#rxv'),bad=[],vis=e=>{const s=getComputedStyle(e);return s.display!=='none'&&s.visibility!=='hidden'&&e.getClientRects().length>0};
 if(rx.scrollWidth>rx.clientWidth)bad.push('옆으로 밀림 '+(rx.scrollWidth-rx.clientWidth)+'px');
 rx.querySelectorAll('*').forEach(e=>{if(!vis(e)||e.closest('.stamp'))return;const r=e.getBoundingClientRect();if(r.right>W+1||r.left<-1)bad.push('화면 밖 '+(e.className||e.tagName)+' '+(e.textContent||'').trim().slice(0,14))});
 const T=[],w=document.createTreeWalker(rx,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(!n.data.trim()||!vis(n.parentElement))continue;const g=document.createRange();g.selectNodeContents(n);[...g.getClientRects()].forEach(r=>{if(r.width>1)T.push([r,n.parentElement.closest('.mkbar,.bar,.rxv-top,.rxv-act'),n.data.trim().slice(0,12)])})}
 for(let i=0;i<T.length;i++)for(let j=i+1;j<T.length;j++){const a=T[i],b=T[j];if(a[1]===b[1]&&Math.min(a[0].right,b[0].right)-Math.max(a[0].left,b[0].left)>2&&Math.min(a[0].bottom,b[0].bottom)-Math.max(a[0].top,b[0].top)>5)bad.push('글자 겹침 '+a[2]+' × '+b[2])}
 // 약마다: 보이는 값 줄은 하나뿐이고, 처방의 숫자·단위·경로가 다 있고, 숫자가 줄 중간에서 안 쪼개져요
 const P=rxvGroups().find(x=>x.pk===RXV.sel),cur=P.list.find(g=>g.id===RXV.tab[P.pk])||P.list[0],N=[...rx.querySelectorAll('.rxv-paper td.dn')].filter(vis).map(x=>x.parentElement);let seen=0;
 if(N.length!==cur.r.items.length)bad.push('약 이름 줄 '+N.length+'/'+cur.r.items.length);
 cur.r.items.forEach((it,i)=>{const L=[];let e=N[i]&&N[i].nextElementSibling;while(e&&!e.querySelector('td.dn')){if(vis(e)&&!e.querySelector('.wm')&&!e.classList.contains('rxv-sp'))L.push(e);e=e.nextElementSibling}
  const want=it.raw?0:1;if(L.length!==want){bad.push('값 줄 '+L.length+'개 · '+it.n.slice(0,12));return}if(it.raw){if(!rx.querySelector('.rxv-paper').innerText.includes(it.raw))bad.push('읽은 글자 안 보임');return}
  const t=L[0].innerText.replace(/\s+/g,' '),k=t.split(' ');[it.q,it.qt,it.ea,it.dy,it.tt,it.rt].forEach(v=>{if(!k.includes(String(v)))bad.push('안 보임 '+v+' · '+it.n.slice(0,12))});if(!t.includes(it.u+(it.uf?' '+it.uf:'')))bad.push('단위 안 보임 '+it.n.slice(0,12));seen++;
  [...L[0].querySelectorAll('b,td')].filter(x=>vis(x)&&/^[\d.]+$/.test(x.textContent.trim())).forEach(x=>{const g=document.createRange();g.selectNodeContents(x);if(new Set([...g.getClientRects()].map(r=>Math.round(r.top))).size>1)bad.push('숫자 쪼개짐 '+x.textContent)})});
 // 줄 간격: 약마다 글자 줄의 가운데 높이를 재요. 안쪽 = 이름 마지막 줄 → 첫 값 줄, 사이 = 앞 약의 마지막 글자 줄 → 다음 약 이름
 const mids=r=>{const g=document.createRange();g.selectNodeContents(r);return [...g.getClientRects()].filter(x=>x.width>1&&x.height>5).map(x=>(x.top+x.bottom)/2)};const G=[...rx.querySelectorAll('.rxv-paper .rxv-g')].map(b=>{const t=[...b.querySelectorAll('tr')].filter(x=>vis(x)&&!x.classList.contains('rxv-sp'));const n=mids(t[0].querySelector('td.dn')),v=t[1]&&!t[1].querySelector('.wm')?mids(t[1]):[];return {n0:Math.min(...n),n1:Math.max(...n),v0:v.length?Math.min(...v):0,end:Math.max(...t.flatMap(x=>mids(x))),line:parseFloat(getComputedStyle(b).borderTopWidth)}});
 const inn=Math.max(...G.filter(x=>x.v0).map(x=>x.v0-x.n1)),btw=Math.min(...G.slice(1).map((x,i)=>x.n0-G[i].end));
 // 버튼 글자가 세로로 쪼개지지 않아요(두 줄까지만)
 rx.querySelectorAll('button').forEach(b=>{if(!vis(b)||b.classList.contains('picbtn'))return;const g=document.createRange();g.selectNodeContents(b);const n=new Set([...g.getClientRects()].map(r=>Math.round(r.top/8))).size;if(n>2)bad.push('버튼 글자 '+n+'줄 · '+b.textContent.trim().slice(0,10))});
 return {bad:[...new Set(bad)].slice(0,6),inn:Math.round(inn),btw:Math.round(btw),line:G.slice(1).every(x=>x.line>=1),seen,cnt:rx.querySelector('.rxv-hd th').textContent.trim(),phone:!![...rx.querySelectorAll('tr.rxv-vp')].filter(vis).length,paper:!![...rx.querySelectorAll('tr.rxv-vl')].filter(vis).length}}"""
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
            cov=await pg.evaluate("(()=>{const a=document.querySelector('#rxv .mki').getBoundingClientRect(),t=document.querySelector('.rxv-paper .hosp').getBoundingClientRect(),s=document.querySelector('.rxv-paper .stamp').getBoundingClientRect();return innerWidth<=640?a.bottom<=t.top+1&&a.bottom<=s.top+1:a.bottom<=t.top+1})()")
            check(f'{nm}: 짓는 사람 이름이 길어도 [내가 이어서]·[취소]가 화면 안에 있고, 병원 이름·출력 횟수를 안 가려요',not r['bad'] and cov and await pg.evaluate("document.querySelectorAll('#rxv .rxv-mkb button').length")==2,[r,cov])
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
        await asyncio.gather(one(280),one(360),one(412),one(360,1.5));await asyncio.gather(one(641),one(820),one(1280))
        await b.close()
    print('errors',errs);print('ALL OK' if ok and not errs else 'SOME FAILED');sys.exit(0 if ok and not errs else 1)
asyncio.run(main())
