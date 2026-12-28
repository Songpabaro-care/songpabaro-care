# 🌙 처방 화면이 어두운 화면(밤 9시~아침 7시 자동, 또는 폰의 다크 모드)에서도 다 읽히는지: 보이는 글자마다 글자색과 바탕색의 밝기 차(대비)를 재요. 밝은 화면도 같이 재요
#    경고 난 약의 이름·숫자, 환자 카드, 처방 탭, 짓는 중 줄, 수의사 확인, 되돌리기·알림 줄, 신호 끊김 안내, 우측 하단 처방 알림 카드까지
# `python3 -m http.server 8123` 후 실행 (자료는 모두 가짜) · 화면을 저장하려면 뒤에 폴더 이름
import asyncio,re,sys
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main(')[0];exec(src)
OUT=sys.argv[1] if len(sys.argv)>1 else ''
def I(n,u,q,qt,ea,dy,tt,rt='PO',**k): return dict({'n':n,'u':u,'q':q,'qt':qt,'ea':ea,'dy':dy,'tt':tt,'rt':rt},**k)
def R(id,no,t,items,nm,**k): return dict({'id':id,'no':no,'nm':nm,'ow':'김○수','t':t,'sp':'Canine','sx':'Spayed Female','age':'7Y','bw':6,'days':3,'items':items,'v':'2026-12-26-a'},**k)
OK_=I('Omeprazole 20mg','mg/kg',1,36,1.8,2,6);RED=I('Famotidine 20mg','mg/kg',3,108,5.4,2,6);ORG=I('Famotidine 10mg','mg/kg',1.5,54,5.4,2,6)
MIX=[RED,ORG,I('SID Prednisolone 5mg','mg/kg',1,18,3.6,1,3,uf='sid'),I('Gabapentin 100mg','mg/kg',10,360,3.6,2,6),I('Camostat mesilate 200mg','mg/kg',3,108,.99,2,6),I('Carprofen 75mg','','','','','','','',raw='mg/kg 4.4/2 - - 2 6 PO')]
LIST=[R('a1','90001','2026-12-26T21:04:00',MIX,'초코',v=''),R('a2','90001','2026-12-26T21:01:00',[OK_,RED],'초코'),R('b1','90002','2026-12-26T21:00:00',[OK_],'나비')]
# 글자마다 대비를 재요: 바탕은 위로 올라가며 처음 나오는 불투명한 색(반투명이면 섞어요) · 큰 글자(18.7px 굵게/24px)는 3, 나머지는 4.5 가 권장 기준이고, 여기선 읽기 어려운 3 미만을 실패로 봐요(그림 글자만 있는 것은 빼요)
LOOK=r"""(q)=>{const P=c=>{const m=String(c).match(/[\d.]+/g).map(Number);return [m[0],m[1],m[2],m[3]===undefined?1:m[3]]},L=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])},mix=(a,b)=>[0,1,2].map(i=>a[i]*a[3]+b[i]*(1-a[3])).concat(1);
 const bgOf=e=>{const st=[];for(let x=e;x;x=x.parentElement){const s=getComputedStyle(x);if(s.backgroundImage!=='none')return null;const c=P(s.backgroundColor);if(c[3]>0){st.push(c);if(c[3]===1)break}}let b=[255,255,255,1];st.reverse().forEach(c=>b=mix(c,b));return b};
 const root=document.querySelector(q),out=[];if(!root)return [['없음',0,q]];const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const t=n.data.replace(/[\u{1F000}-\u{1FFFF}\u2600-\u27BF\u2B00-\u2BFF\uFE0F\s●]/gu,'');if(!t)continue;const e=n.parentElement,s=getComputedStyle(e);if(s.display==='none'||s.visibility==='hidden'||!e.getClientRects().length)continue;const b=bgOf(e);if(!b)continue;const f=mix(P(s.color),b),x=L(f),y=L(b),r=(Math.max(x,y)+.05)/(Math.min(x,y)+.05);out.push([n.data.trim().slice(0,26),Math.round(r*100)/100,(e.className&&typeof e.className==='string'?'.'+e.className.split(' ')[0]:e.tagName)])}
 return out}"""
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},"rooms":{"songpa-baro-care":{}}})
    ok=True;errs=[]
    def check(n,c,x=''):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n+('' if c else ' → '+str(x)[:700]))
        if not c: ok=False
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        async def one(w,theme):
            nm=('🌙 어두운' if theme=='dark' else '☀ 밝은')+f' 화면 {w}px';ctx=await b.new_context(viewport={'width':w,'height':900});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));ST={};HB={'v':{'age':5,'st':'ok'}};LS={'v':LIST}
            await pg.add_init_script("try{localStorage.setItem('themeMode','%s')}catch(e){}"%theme);await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2)
            async def rx(route): await route.fulfill(json={'ok':1,'hb':HB['v'],'st':ST,'done':[],'list':[{'q':i+1,'at':9-i,'r':x} for i,x in enumerate(LS['v'])]},headers={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'})
            await pg.route(re.compile(r'https://photo\.baroah\.co\.kr:8443/rx.*'),rx)
            await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500);await pg.evaluate("rxvOpen()")
            await pg.wait_for_function("document.querySelectorAll('#rxv .rxv-pt').length===2&&!!document.querySelector('#rxv .mki')",timeout=20000);await pg.wait_for_timeout(300)
            check(f'{nm}: 테마가 맞게 켜졌어요',await pg.evaluate("document.documentElement.dataset.theme")==theme)
            async def see(what,q='#rxv'):
                r=await pg.evaluate(LOOK,q);low=sorted([x for x in r if x[1]<3],key=lambda x:x[1]);mid=[x for x in r if 3<=x[1]<4.5]
                check(f'{nm}: {what} 글자가 다 읽혀요({len(r)}곳 · 가장 낮은 대비 {min([x[1] for x in r] or [0])})',len(r)>0 and not low,low[:9])
                if OUT:
                    if mid: print('     조금 낮음(3~4.5)',sorted({(x[2],x[1],x[0][:14]) for x in mid},key=lambda x:x[1])[:6])
                    await pg.screenshot(path=f'{OUT}/{theme}_{w}_{len(shots):02d}.png');shots.append(what)
            shots=[]
            await see('처방전(🔴🟠 경고 약·함량 여러 가지·읽기 의심·옛 버전 안내)·환자 카드·탭')
            await pg.evaluate("document.querySelector('#rxv td.dn').click()");await see('약 이름을 눌러 ✅ 한 줄')
            ST['a1:90001']={'by':'박간호','at':1766750000000,'nm':'초코','no':'90001'};HB['v']={'age':400,'st':'ok'};await pg.evaluate("RXV.pic['a1']={url:'data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7'};rxvPoll()")
            await pg.wait_for_function("document.querySelectorAll('#rxv .rxv-mkb button').length===2&&!!document.querySelector('#rxv .rxv-hb')",timeout=20000);await pg.evaluate("(()=>{document.querySelector('#rxv [data-rv=done]').click();document.querySelector('#rxv').scrollTop=99999})()");await pg.wait_for_timeout(150)
            await see('짓는 중·신호 끊김·사진 빼기·🔴 수의사 확인')
            await pg.evaluate("(()=>{RXV.vc={id:RXV.vc.id,lv:1};RXV.note='⚠ 재고 차감에 실패했어요';RXV.nt=0;rxvRender()})()");await see('🟠 수의사 확인(그냥 끝내기·취소)·빨간 알림')
            await pg.evaluate("(()=>{RXV.vc=null;RXV.note='';RXV.undo={qs:[],label:'✅ 다 지었어요 · 7초 뒤 재고에서 빼요',tm:0};rxvRender();document.querySelector('#rxv').scrollTop=99999})()");await see('되돌리기 줄')
            await pg.evaluate("(()=>{RXV.undo=null;RXV.tab['90001']='a2';rxvRender();document.querySelector('#rxv').scrollTop=0})()");await see('이전 장(약이 다른 처방)')
            await pg.evaluate("(L=>{RXV.list=L.map((r,i)=>({q:90+i,at:Date.now()-60000+i,r}));RXV.sel='90009';RXV.tab={};rxvRender()})(%s)"%__import__('json').dumps([R('c1','90009','2026-12-26T21:30:00',[OK_,RED,ORG],'까미'),R('c2','90009','2026-12-26T21:30:09',[OK_,dict(ORG,q=.5,qt=18,ea=1.8),I('Maropitant Inj.','mg/kg',1,6,0,1,1,'SC')],'까미')],ensure_ascii=False));await see('다시 뽑은 새 장(달라진 약 안내·새로·고침)')
            await pg.evaluate("(()=>{document.querySelectorAll('#rxv .rxv-tl')[1].click()})()");check(f'{nm}: 이전 처방이 잠겨 보여요',await pg.evaluate("!!document.querySelector('#rxv .rxv-paper.old')"));await see('이전 처방(크게 알림·버튼 세 개)')
            LS['v']=[];await pg.evaluate("rxvPoll()");await pg.wait_for_function("!!document.querySelector('#rxv .empty')",timeout=20000);await see('처방이 없을 때 안내')
            await pg.evaluate("(()=>{rxvClose();[['z1',%s],['z2',%s],['z3',%s]].forEach(([i,r],k)=>rxnShow(r,[90+k]));rxnSimple('st|q','b n','<b>🔵 초코 약 짓는 중</b><div>박간호</div>',9e4,false);rxnSimple('dn|q','g','<b>✅ 초코 약 다 지었어요</b><div>박간호 · 접수에서 내 드리세요</div>',9e4,false)})()"%tuple(__import__('json').dumps(x,ensure_ascii=False) for x in (R('z1','90003','2026-12-26T21:00:00',[RED],'보리'),R('z2','90004','2026-12-26T21:00:00',[ORG],'두부'),R('z3','90005','2026-12-26T21:00:00',[OK_],'까미'))))
            await see('우측 하단 처방 알림 카드 5가지','#rxn');await ctx.close()
        await asyncio.gather(one(360,'dark'),one(820,'dark'),one(360,'light'),one(820,'light'));await b.close()
    print('errors',errs);print('ALL OK' if ok and not errs else 'SOME FAILED');sys.exit(0 if ok and not errs else 1)
asyncio.run(main())
