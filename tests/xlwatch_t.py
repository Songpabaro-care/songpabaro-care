# 📂 입원/호텔 엑셀 자동 맞추기: 연결한 폴더에 새 명단이 생기면 확실한 아이만 바로 바꾸고 기록 · 퇴원은 보여 주기만 (+ 야간 측정 간격 단추가 엑셀 창을 열던 것)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/xlwatch_t.py · 이름·번호는 모두 가짜 · 폴더는 브라우저 안의 가짜 폴더(OPFS)
import asyncio,base64,io,json,re,sys,time,zipfile,datetime
from playwright.async_api import async_playwright
KST=datetime.timezone(datetime.timedelta(hours=9));D=lambda n:(datetime.datetime.now(KST)-datetime.timedelta(days=n)).strftime('%Y-%m-%d')
def xlsx(rows):
    X=''.join(f'<row r="{y}">'+''.join(f'<c r="{chr(65+x)}{y}" t="inlineStr"><is><t>{v}</t></is></c>' for x,v in enumerate(r))+'</row>' for y,r in enumerate(rows,1));b=io.BytesIO()
    with zipfile.ZipFile(b,'w') as z: z.writestr('xl/worksheets/sheet1.xml','<worksheet><sheetData>'+X+'</sheetData></worksheet>')
    return base64.b64encode(b.getvalue()).decode()
def ros(inp,hot,pad=''):   # (고객번호, 이름, 며칠 전, 날수)
    H=[['고객번호','','동물명','일자','시간','기간','퇴원예정일','내역','Sign']]
    for t,L in (('입원',inp),('호텔',hot)): H+=[['-',t]+['']*7]+[['',c,n,D(d),'09:00:00',f'{k}일째','',pad,''] for c,n,d,k in L]
    return xlsx(H)
LAB=xlsx([['고객번호','고객명','동물번호','동물명','종','검사일자','검사시간','장비명','검사명','결과'],['88','가짜보호자','808','새싹','Feline',D(1),'09:00:00','NX','ALT','50']])
C=lambda i,n,no,c,**k:{"id":i,"name":n,"chartNo":no,"species":"dog","category":c,"logs":[],"tasks":[],**k}
CARE={x['id']:x for x in [C('a','초코','101','외래',cust='11'),C('b','보리','102','외래'),C('c','나비','103','외래',catBy='manual'),C('d','만두','104','호텔'),C('e','콩','105','외래'),C('f','콩','106','외래'),C('g','별','107','외래',cust='77'),C('h','달','108','외래'),C('i','해','109','입원')]}
DB={"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"접수실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":CARE}}};R=DB['rooms']['songpa-baro-care'];POSTS=[]
def walk(path,mk=False):
    o=DB;ks=[k for k in path.split('/') if k]
    for k in ks[:-1]:
        if mk: o=o.setdefault(k,{})
        else:
            o=o.get(k) if isinstance(o,dict) else None
            if o is None: return {},''
    return o,(ks[-1] if ks else '')
async def handle(route):
    r=route.request;u=r.url;H={"Access-Control-Allow-Origin":"*","Access-Control-Expose-Headers":"ETag"}
    if 'accounts:signUp' in u: return await route.fulfill(json={"localId":"UIDtest99ZZ","idToken":"T","refreshToken":"R","expiresIn":"3600"})
    if 'securetoken' in u: return await route.fulfill(json={"user_id":"UIDtest99ZZ","id_token":"T","refresh_token":"R","expires_in":"3600"})
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if not m: return await route.abort()
    o,k=walk(m.group(1),r.method!='GET')
    if r.method=='GET':
        v=o.get(k) if isinstance(o,dict) else None
        if r.headers.get('accept')=='text/event-stream': return await route.fulfill(status=200,headers={"Content-Type":"text/event-stream"},body="event: put\ndata: "+json.dumps({"path":"/","data":v})+"\n\n")
        return await route.fulfill(headers=H,content_type='application/json',body=json.dumps(v))
    v=json.loads(r.post_data) if r.post_data else None;POSTS.append(r.post_data or '')
    if r.method=='POST': n='-N%d'%(time.time()*1e6);o.setdefault(k,{})[n]=v;return await route.fulfill(headers=H,json={"name":n})
    if r.method=='DELETE' or v is None: o.pop(k,None)
    elif r.method=='PATCH': o.setdefault(k,{}).update(v)
    else: o[k]=v
    await route.fulfill(headers=H,content_type='application/json',body=json.dumps(v))
ok=True
def check(n,c,x=''):
    global ok
    print(('PASS ' if c else 'FAIL ')+n+('' if c else ' → '+str(x)[:700]),flush=True);ok=ok and bool(c)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1280,'height':900},timezone_id='Asia/Seoul');pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await pg.route(re.compile('^https://'),handle)
        async def boot(): await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_function("typeof OKD!=='undefined'&&OKD&&S.live&&S.live.care&&S.p.care.length>=8",timeout=20000)
        await boot()
        put=lambda n,d:pg.evaluate("async([n,d])=>{const h=await(await navigator.storage.getDirectory()).getDirectoryHandle('xls',{create:true}),f=await h.getFileHandle(n,{create:true}),w=await f.createWritable();await w.write(Uint8Array.from(atob(d),c=>c.charCodeAt(0)));await w.close()}",[n,d])
        async def tick(): await pg.wait_for_timeout(2200);await pg.evaluate("xwTick()");await pg.wait_for_timeout(700)
        cards=lambda:pg.evaluate("Object.fromEntries(S.p.care.map(p=>[p.id,cat(p)]))");toast=lambda:pg.evaluate("document.querySelector('#toast').innerText")
        # 야간 측정 간격 단추 (12/29 엑셀 작업 때 잘못 바뀐 것)
        src=open('index.html',encoding='utf-8').read();check('야간·측정 간격 단추는 측정 간격 창을 열어요','data-act="xlopen">🌙' not in src and 'data-act="xlopen" data-id' not in src and src.count('data-act="ivopen"')==3)
        # 연결
        await pg.evaluate("window.showDirectoryPicker=async()=>(await navigator.storage.getDirectory()).getDirectoryHandle('xls',{create:true})")
        await pg.evaluate("xlOpen()");await pg.click('#xwB [data-act=xwpick]');await pg.wait_for_timeout(500);t=await pg.inner_text('#xwB');check('폴더를 연결하면 켜짐',('켜짐' in t and 'xls' in t),t);await pg.evaluate("cmClose()")
        inp=[('11','초코',2,2),('99','콩',1,1),('77','별',0,0),('50','달',5,2)];hot=[('12','보리',1,1),('13','나비',1,1),('78','별',0,0),('88','새싹',0,0),('10','해',1,1)]
        await put('메모.txt',LAB);await put('lab.xlsx',LAB);await put('ros.xlsx',ros(inp,hot));await pg.evaluate("S.p.care.find(x=>x.id==='i').catAt=Date.now()+60000");await tick();c=await cards()
        check('고객번호·이름이 맞는 아이는 저절로 바뀌어요',c['a']=='입원' and c['b']=='호텔',c)
        check('직접 바꾼 카드 · 이름이 겹치는 아이 · 날수가 안 맞는 줄 · 엑셀보다 나중에 바뀐 카드는 그대로',c['c']=='외래' and c['e']==c['f']=='외래' and c['h']=='외래' and c['i']=='입원',c)
        check('명단에 없는 카드는 퇴원시키지 않아요',c['d']=='호텔',c)
        n=await pg.evaluate("S.p.care.filter(p=>p.name==='새싹').map(p=>[p.chartNo,cat(p),p.species,p.catBy])");check('같이 저장한 LAB에서 번호를 안 아이는 새로 등록',n==[['808','호텔','cat','xlsx']],n)
        t=await toast();check('알림에 건수와 확인할 것','맞춤' in t and '확인할 것' in t,t)
        L=list((R.get('illog') or {}).values());check('맞추기 기록에 남아요',len(L)==1 and '엑셀' in L[0]['by'] and any('초코 #101 · 외래 → 입원' in x and '이름으로' not in x for x in L[0]['lines']) and any('보리' in x and '이름으로 맞춤' in x for x in L[0]['lines']) and any('만두' in x and '그대로 둠' in x for x in L[0]['lines']),L)
        check('서버에도 저장',R['care_patients']['a']['category']=='입원' and R['care_patients']['a']['catBy']=='xlsx',R['care_patients']['a'])
        check('보호자 이름은 어디에도 안 보내요',not any('가짜보호자' in x for x in POSTS))
        await pg.evaluate("S.p.care.find(x=>x.id==='a').category='외래'");await tick();c=await cards();check('같은 파일은 한 번만 봐요',c['a']=='외래' and len(R['illog'])==1,c)
        await pg.evaluate("S.p.care.find(x=>x.id==='a').category='입원'")
        # 보기
        await pg.evaluate("xwShow()");await pg.wait_for_timeout(500);t=await pg.inner_text('#xlR');check('[보기]는 남은 것만',all(x in t for x in('만두','나비','콩')) and '바로 맞췄어요' in t and '초코' not in t,t);await pg.locator('#xlR').scroll_into_view_if_needed();await pg.screenshot(path='/tmp/xwshow.png')
        await pg.click('#xlR [data-act=xlout][data-id=d]');await pg.wait_for_timeout(500);check('[퇴원]은 누른 아이만',await pg.evaluate("!S.p.care.some(p=>p.id==='d')&&S.dis.some(p=>p.id==='d')&&S.p.care.some(p=>p.id==='c')"));await pg.evaluate("cmClose()")
        # 새로 저장 · 새로고침 뒤에도 이어서
        await boot();await pg.wait_for_function("XW.h");await put('ros.xlsx',ros(inp[1:],hot+[('11','초코',0,0)],'새'));await tick();c=await cards();check('새로고침 뒤에도 폴더를 기억하고 새 명단을 읽어요(입원 → 호텔)',c['a']=='호텔',c)
        check('현황에 마지막으로 맞춘 때가 보여요','건 맞춤' in await pg.evaluate("xwPill()"),await pg.evaluate("xwPill()"))
        await pg.screenshot(path='/tmp/xwdash.png')
        # 오래된 파일 · 어제 명단 · 못 읽는 파일 · 옛 목록 화면
        r=await pg.evaluate("()=>{const T=todayStr(),o={id:{},ros:[{q:'입원',cn:'',nm:'보리',d:T,x:T}],rosF:1};xwGo(o,Date.now()-31*6e4);const a=cat(S.p.care.find(x=>x.id==='b'));const o2={id:{},ros:[{q:'입원',cn:'',nm:'보리',d:'2026-01-01',x:'2026-01-03'}],rosF:1};xwGo(o2,Date.now());return[a,cat(S.p.care.find(x=>x.id==='b')),XW.msg]}");check('30분 지난 파일 · 지난 명단은 바로 안 바꾸고 알려만 줘요',r[0]==r[1]=='호텔' and '바로 안 바꿈' in r[2],r)
        await put('bad.xlsx',base64.b64encode(b'\xd0\xcf\x11\xe0'+b'0'*50).decode())
        for _ in range(3): await tick()
        t=await toast();check('못 읽는 엑셀은 세 번 보고 알려 줘요','못 읽었어요' in t,t)
        await pg.evaluate("XW.busy=1");await put('ros2.xlsx',ros([('12','보리',0,0)],[],'다'));await pg.wait_for_timeout(2200);a=await pg.evaluate("async()=>{XW.busy=0;S.live.care=false;await xwTick();S.live.care=true;return cat(S.p.care.find(x=>x.id==='b'))}");await tick();c=await cards();check('연결이 안 됐을 때는 기다렸다가 연결되면 맞춰요',a=='호텔' and c['b']=='입원',(a,c))
        await pg.evaluate("xwOff()");await pg.wait_for_timeout(400);check('끄면 기억도 지워요',await pg.evaluate("XWDB().then(h=>h===null&&!XW.h)"))
        m=await ctx.new_page();await m.set_viewport_size({'width':390,'height':844});await m.route(re.compile('^https://'),handle);await m.goto('http://localhost:8123/index.html');await m.wait_for_function("typeof OKD!=='undefined'&&OKD");await m.evaluate("()=>{delete window.showDirectoryPicker;window.showDirectoryPicker=undefined;xlOpen()}");check('폴더를 못 보는 기기에는 안내만','병원 PC의 크롬에서' in await m.inner_text('#cmS'))
        check('오류 없음',not errs,errs);print('errors',errs);await b.close()
asyncio.run(main());print('ALL OK' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
