# 🔍 렌즈·초점(케어 사진 cam.html · 카드 카메라 index.html 공용 코드): 초점이 고정된 초광각 대신 초점 맞는 렌즈 고르기·기억 · 🔄 렌즈 · 누른 자리 초점(화면 방향 4가지) · 두 파일 코드가 같은지
# `python3 -m http.server 8123` 후 실행 · 갤럭시 폴드 카메라를 흉내 낸 가짜 폰이라 실제 폰 화질은 확인하지 못해요
import asyncio,re,sys,json
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main():')[0];exec(src)
# 가짜 폰: 카메라를 한 번에 하나만 열 수 있고, 허용하기 전에는 이름을 안 알려 줘요. PHONE.calls=카메라 요청 · cons=초점·확대 요청 · shots=사진 기능 횟수
# busy=처음 몇 번은 다른 앱이 쓰는 중이라 안 열림 · nofr=처음 몇 번은 열려도 화면이 한 장도 안 들어옴 · small=크기를 안 정하면 480×640으로 켜지는 폰
PHONE=r"""(()=>{const P=window.PHONE=Object.assign({calls:[],cons:[],live:[],shots:0,mode:"ok",ms:120,frozen:false,blur:0,tint:"#2a6",granted:false,broken:[]},__CFG__),err=n=>new DOMException("x",n);
 /* blur: 화면을 가로 blur칸으로 줄였다가 다시 키워서 흐리게(필터는 너무 느려서 시험 시간이 틀어져요) */
 const paint=(k,blur,dark)=>{const g=k.getContext("2d");g.fillStyle=dark?"#030303":P.tint;g.fillRect(0,0,k.width,k.height);g.fillStyle=dark?"#0a0a0a":"#fff";g.font=`700 ${k.width/28}px sans-serif`;
  for(let r=0;r<40;r++)g.fillText("초점 0123456789 ABCDEFG ".repeat(4),-r*k.width/74,(r+1)*k.width/24);
  if(blur){const q=document.createElement("canvas");q.width=blur;q.height=blur*k.height/k.width;const h=q.getContext("2d");h.imageSmoothingQuality="high";h.drawImage(k,0,0,q.width,q.height);g.drawImage(q,0,0,k.width,k.height)}};
 navigator.mediaDevices.enumerateDevices=async()=>P.cams.map(c=>({kind:"videoinput",deviceId:P.granted?c.id:"",label:P.granted?c.label:"",groupId:""}));
 navigator.mediaDevices.getUserMedia=async c=>{P.calls.push(c.video);await new Promise(r=>setTimeout(r,20));
  if(P.deny)throw err("NotAllowedError");if(P.busy>0){P.busy--;throw err("NotReadableError")}if(P.live.some(t=>t.readyState==="live"))throw err("NotReadableError");
  const v=c.video===true?{}:c.video;let m=v.facingMode?P.cams.find(x=>x.back):P.cams[0];
  if(v.deviceId){m=P.cams.find(x=>x.id===v.deviceId.exact);if(!m)throw err("OverconstrainedError")}
  if(P.broken.includes(m.id)||P.noSize&&v.width)throw err("NotReadableError");
  P.granted=true;P.frozen=false;P.now=m.id;const k=document.createElement("canvas"),z=P.small&&!v.width?.5:1,no=P.nofr>0&&P.nofr--;k.width=(P.land?1280:960)*z;k.height=(P.land?960:1280)*z;if(!no)paint(k,m.blur||P.blur);
  const st=k.captureStream(no?0:15),t=st.getVideoTracks()[0],iv=setInterval(()=>{if(t.readyState!=="live")return clearInterval(iv);if(!P.frozen&&!no)paint(k,m.blur||P.blur)},60);
  Object.defineProperty(t,"label",{value:m.label});t.getCapabilities=()=>m.caps;t.getSettings=()=>({deviceId:m.id,width:k.width,height:k.height});t.applyConstraints=async c=>{P.cons.push(c.advanced[0])};P.live.push(t);return st};
 /* 사진 기능: 찍는 동안(ms)과 그 뒤 잠깐(thaw) 화면이 멈춰요 · mode: ok · blurry · dark · hang(끝나지 않음) · reject */
 if(!P.noic)window.ImageCapture=class{takePhoto(o){P.shots++;P.opt=o;P.frozen=true;const m=P.mode;return new Promise((ok,no)=>{if(m==="hang")return;if(m==="reject")return setTimeout(no,40,err("UnknownError"));
  const k=document.createElement("canvas");k.width=3000;k.height=4000;paint(k,m==="blurry"?70:0,m==="dark");setTimeout(()=>{setTimeout(()=>{P.frozen=false},P.thaw||0);k.toBlob(ok,"image/jpeg",.9)},P.ms)})}};else delete window.ImageCapture})()"""
AF=['manual','single-shot','continuous'];FIX=['manual']
def cam(i,n,af,back=True,label=None,**k): return {'id':i,'label':label or f"camera {n}, facing {'back' if back else 'front'}",'back':back,'caps':{} if af is None else {'focusMode':af},**k}
FOLD=[cam('ultra',2,FIX),cam('front',1,FIX,False),cam('main',0,AF)]   # 크롬이 알려 주는 순서: 번호가 큰 것부터
def phone(cams,**k): return PHONE.replace('__CFG__',json.dumps({'cams':cams,**k},ensure_ascii=False))
LOGIN="if(!localStorage.sbok){localStorage.setItem('sbok','1');localStorage.setItem('sbauth','{\"uid\":\"UIDtest99ZZ\",\"rt\":\"R\"}')}"
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},"rooms":{"songpa-baro-care":{
      "checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"0012345","species":"dog","sex":"M"}},"care_patients":{"h1":{"id":"h1","name":"보리","chartNo":"0012346","species":"dog","cat":"입원"}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n)
        if not c: ok=False
    blk=[re.search(r'/\* \[렌즈·초점 시작\].*?/\* \[렌즈·초점 끝\] \*/',open(f,encoding='utf-8').read(),re.S).group(0) for f in ('cam.html','index.html')]
    check('두 파일의 렌즈·초점 코드가 똑같음',blk[0]==blk[1] and len(blk[0])>3000)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        async def ctx(ini):
            c=await b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);c.set_default_timeout(8000)
            await c.add_init_script(LOGIN+ini);await c.route(re.compile(r'https://.*(googleapis|firebasedatabase|photo\.baroah)'),handle2)
            g=await c.new_page();g.on('pageerror',lambda e:errs.append(str(e)));return c,g
        U='http://127.0.0.1:8123/'
        CAMS={'케어 사진':('cam.html','CAM'),'카드 카메라':('index.html','PHC')}
        async def on(g,w):   # 카메라가 켜질 때까지
            f,o=CAMS[w]
            if f=='index.html':
                await g.wait_for_function("typeof OKD!=='undefined'&&OKD&&!!find('care','h1')",timeout=15000)
                await g.evaluate("PH.dfail=Date.now()+1e9;phOpen('care','h1')");await g.evaluate("phCamOpen()")
            await g.wait_for_function(f"!!{o}.st&&$('{'#v' if o=='CAM' else '#phCv'}').videoWidth>0",timeout=9000);await g.wait_for_timeout(150)
        now=lambda g:g.evaluate("[PHONE.now,PHONE.calls.length,localStorage.camLens||'',PHONE.live.filter(t=>t.readyState==='live').length]")
        for w,(f,o) in CAMS.items():
            c,g=await ctx(phone(FOLD));await g.goto(U+f);await on(g,w);r=await now(g)
            check(f'[{w}] 초광각(고정 초점)이 먼저 열려도 초점 맞는 렌즈로 바꾸고 기억',r==['main',2,'main',1])
            q=await g.evaluate("PHONE.calls");check(f'[{w}] 바꿔 열 때도 높은 화질로 요청',q[1]['deviceId']=={'exact':'main'} and q[1]['width']=={'ideal':2560})
            await g.reload();await on(g,w);r=await now(g);check(f'[{w}] 다음에 열 때는 기억한 렌즈로 한 번에',r[:2]==['main',1])
            # 🔄 렌즈
            L="[...document.querySelectorAll('button')].find(b=>b.textContent==='🔄 렌즈')"
            check(f'[{w}] 뒤 렌즈가 둘이면 🔄 렌즈 버튼',await g.evaluate(f"!!{L}"))
            await g.evaluate(f"{L}.click()");await g.wait_for_function("PHONE.now==='ultra'&&$('#toast').textContent.includes('뒤 렌즈')");r=await now(g)
            check(f'[{w}] 🔄 누르면 다음 렌즈 · 고정 초점이라고 알림 · 기억',r[2]=='ultra' and '고정된 렌즈' in await g.evaluate("$('#toast').textContent"))
            await g.reload();await on(g,w);r=await now(g);check(f'[{w}] 사람이 고른 렌즈는 다음에도 그대로(멋대로 안 바꿈)',r[:2]==['ultra',1]);await c.close()
        w,(f,o)='케어 사진',CAMS['케어 사진']
        async def one(n,cams,want,ini='',**k):
            c,g=await ctx(phone(cams,**k)+';'+ini);await g.goto(U+f);await on(g,w);r=await now(g);check(n,r[:len(want)]==want)
            if r[:len(want)]!=want: print('   ',r)
            return c,g
        S="if(!sessionStorage.i){sessionStorage.i=1;localStorage.camLens='%s'}"
        c,g=await one('기억한 렌즈가 없어졌으면 다시 찾아 기억',FOLD,['main',3,'main',1],S%'gone');await c.close()
        c,g=await one('뒤 렌즈가 하나뿐이면 없어진 렌즈 기억은 지움(열 때마다 헛걸음하지 않게)',[cam('main',0,AF)],['main',2,'',1],S%'gone');await c.close()
        c,g=await one('초점 정보를 안 알려 주는 폰은 바꾸지 않음',[cam('b2',2,None),cam('b0',0,None)],['b2',1,'',1]);await c.close()
        c,g=await one('아이폰처럼 번호 없는 이름은 그대로',[cam('i1',0,FIX,label='후면 카메라'),cam('i2',0,AF,label='후면 초광각 카메라')],['i1',1,'',1])
        check('뒤 렌즈를 구분 못 하면 🔄 버튼 없음',await g.evaluate("!document.querySelector('[data-a=lens]')"));await c.close()
        c,g=await one('모두 고정 초점이면 처음 렌즈로 돌아오고 다음부터 안 찾음',[cam('b2',2,FIX),cam('b0',0,FIX)],['b2',3,'b2',1])
        check('고정 초점이라고 화면에 안내',await g.evaluate("$('#tip').style.display==='block'&&$('#tip').textContent.includes('고정')"));await c.close()
        c,g=await one('이미 가장 앞 번호 + 초점 맞는 렌즈면 그대로',[cam('main',0,AF),cam('ultra',2,FIX)],['main',1,'',1]);await c.close()
        c,g=await one('뒤 번호도 초점이 맞지만 앞 번호(주 렌즈)를 고름',[cam('ultra',2,AF),cam('main',0,AF)],['main',2,'main',1]);await c.close()
        c,g=await one('적외선 카메라는 고르지 않음',[cam('ultra',2,FIX),cam('ir',0,AF,label='camera 0, facing back, infrared'),cam('main',1,AF)],['main',2,'main',1]);await c.close()
        c,g=await one('바꿀 렌즈가 안 열리면 처음 렌즈로 돌아오고 기억하지 않음',FOLD,['ultra',4,'',1],broken=['main']);await c.close()
        c,g=await one('높은 화질이 안 되면 1920×1080 → 크기 없이 순서로(카메라가 바쁘다고 하면 같은 화질로 한 번 더)',[cam('main',0,AF)],['main',5,'',1],noSize=True)
        q=await g.evaluate("PHONE.calls");check('화질 단계 순서',[x.get('width',{}).get('ideal') for x in q]==[2560,2560,1920,1920,None] and await g.evaluate("CAM.lv")==2);await c.close()
        c,g=await ctx(phone(FOLD,deny=True));await g.goto(U+f);await g.wait_for_function("$('#msg').textContent.includes('허용')");check('허용 안 하면 더 조르지 않고 안내',await g.evaluate("PHONE.calls.length")==1);await c.close()
        # 👆 누른 자리 초점: 화면 방향마다 센서 위 자리로 바뀌는지(누른 자리 = 화면에서 가로 20%, 세로 30%)
        c,g=await one('초점 시험 준비',FOLD,['main'])
        ang=lambda a,t:g.evaluate("([a,t])=>{Object.defineProperty(screen,'orientation',{value:{angle:a,type:t},configurable:true});const p=LENS.spot(CAM.st,.2,.3);return [p.x,p.y].map(v=>Math.round(v*100)/100)}",[a,t])
        P0,L0='portrait-primary','landscape-primary'
        r=[await ang(*x) for x in ((0,P0),(90,L0),(180,'portrait-secondary'),(270,'landscape-secondary'))]
        check('폰(세워 쓰는 기기) 4방향',r==[[.3,.8],[.2,.3],[.7,.2],[.8,.7]])
        r=[await ang(*x) for x in ((0,L0),(90,P0),(180,'landscape-secondary'),(270,'portrait-secondary'))]
        check('눕힌 게 기본인 태블릿 4방향',r==[[.2,.3],[.7,.2],[.8,.7],[.3,.8]])
        check('앞 카메라·번호 없는 카메라는 그대로 넘김',await g.evaluate("(()=>{const p=LENS.spot({getVideoTracks:()=>[{label:'camera 1, facing front'}]},.2,.3);return p.x===.2&&p.y===.3})()"))
        await ang(0,P0)
        async def tap(x,y):   # 화면에 보이는 사진 위의 자리(0~1)를 손가락으로 누르기
            r=await g.evaluate("(()=>{const v=$('#v'),r=v.getBoundingClientRect(),k=Math.min(r.width/v.videoWidth,r.height/v.videoHeight);return[r.left+(r.width-v.videoWidth*k)/2,r.top+(r.height-v.videoHeight*k)/2,v.videoWidth*k,v.videoHeight*k]})()")
            await g.evaluate("PHONE.cons.length=0;document.querySelectorAll('.fring').forEach(e=>e.remove())");await g.touchscreen.tap(r[0]+r[2]*x,r[1]+r[3]*y);await g.wait_for_timeout(120);return r
        await tap(.25,.35);r=await g.evaluate("PHONE.cons")
        near=lambda p,x,y:abs(p['x']-x)<.02 and abs(p['y']-y)<.02
        check('누르면 연속 초점 + 누른 자리(센서 기준)',len(r)==1 and r[0]['focusMode']=='continuous' and near(r[0]['pointsOfInterest'][0],.35,.75))
        check('누른 자리에 노란 동그라미',await g.evaluate("document.querySelectorAll('.fring').length")==1)
        # 화면만 키운 확대(2×)에서도 누른 자리가 맞는지
        await g.evaluate("zoom(2)");r=await tap(.4,.45);r=await g.evaluate("PHONE.cons");check('2×로 키운 화면에서도 자리가 맞음',near(r[-1]['pointsOfInterest'][0],.45,.6));await g.evaluate("zoom(1)")
        await g.evaluate("CAM.sharp=false;PHONE.cons.length=0");await g.click('#shot');await g.wait_for_function("Q.length===1&&!CAM.busy");r=await g.evaluate("PHONE.cons")
        check('한 장 찍으면 초점 자리를 가운데로 돌려놓음',len(r)==1 and r[0]['pointsOfInterest']==[{'x':.5,'y':.5}])
        await g.evaluate("PHONE.cons.length=0");await g.click('#shot');await g.wait_for_function("Q.length===2&&!CAM.busy");check('누르지 않았으면 초점 요청 없음',await g.evaluate("PHONE.cons.length")==0)
        # 10초 뒤 저절로 가운데(기다리지 않게 시계를 100배로)
        await g.evaluate("(()=>{const s=window.setTimeout;window.setTimeout=(f,ms,...a)=>s(f,ms===10000?100:ms,...a)})()");await tap(.25,.35);await g.wait_for_timeout(300);r=await g.evaluate("PHONE.cons")
        check('안 찍고 10초 지나도 가운데로 돌아감',len(r)==2 and r[1]['pointsOfInterest']==[{'x':.5,'y':.5}]);await c.close()
        # 고정 초점 렌즈를 누르면 이유를 알려 줌
        c,g=await one('고정 초점만 있는 폰',[cam('b0',0,FIX)],['b0']);await tap(.5,.5)
        check('고정 초점 렌즈는 누르면 이유를 알림 · 요청은 안 보냄','초점을 맞출 수 없어요' in await g.evaluate("$('#toast').textContent") and await g.evaluate("PHONE.cons.length")==0);await c.close()
        await b.close()
    print('errors',errs)
    print('ALL PASS' if ok and not errs else 'SOME FAILED');sys.exit(0 if ok and not errs else 1)
if __name__=='__main__': asyncio.run(main())
