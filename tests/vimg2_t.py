# 📊 바이탈 그림: 그림 복사→글 복사→되살리기 하면 '새 기록'에 다시, 다른 환축에도 버튼, 모두 담은 뒤에도 버튼 유지, 추가 측정 → 앞 기록 합친 업데이트 그림, ⬇ 사진 파일 (가짜 Firebase)
import json,re,asyncio,time,random,string,sys
from playwright.async_api import async_playwright
DB={};LOG=[];ARCH={'mode':'ok'};REQ=[];BADK=[]
def get(path):
    o=DB
    for k in [x for x in path.split('/') if x]:
        if not isinstance(o,dict) or k not in o: return None
        o=o[k]
    return o
def setp(path,v,patch=False):
    ks=[x for x in path.split('/') if x];o=DB
    for k in ks[:-1]: o=o.setdefault(k,{})
    if v is None: o.pop(ks[-1],None)
    elif patch:
        d=o.setdefault(ks[-1],{})
        for kk,vv in v.items():
            sub=[x for x in kk.split('/') if x];t=d
            for s in sub[:-1]: t=t.setdefault(s,{})
            if vv is None: t.pop(sub[-1],None)
            else: t[sub[-1]]=vv
    else: o[ks[-1]]=v
async def handle(route):
    r=route.request;u=r.url
    if 'accounts:signUp' in u: return await route.fulfill(json={"localId":"UIDtest99ZZ","idToken":"T","refreshToken":"R","expiresIn":"3600"})
    if 'securetoken' in u: return await route.fulfill(json={"user_id":"UIDtest99ZZ","id_token":"T","refresh_token":"R","expires_in":"3600"})
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if not m: return await route.abort()
    from urllib.parse import unquote
    path=unquote(m.group(1));LOG.append(r.method+' '+path)
    if path.startswith('/labx/') and ARCH['mode']=='deny':
        return await route.fulfill(status=401,json={"error":"Permission denied"})
    if r.method=='GET':
        if r.headers.get('accept')=='text/event-stream':
            return await route.fulfill(status=200,headers={"Content-Type":"text/event-stream"},body="event: put\ndata: "+json.dumps({"path":"/","data":get(path)})+"\n\n")
        return await route.fulfill(status=200,headers={"Content-Type":"application/json"},body=json.dumps(get(path)))
    body=r.post_data
    def badk(o):
        if isinstance(o,dict):
            return any((k!='.sv' and re.search(r'[.$#\[\]/]',k)) or badk(v) for k,v in o.items())
        if isinstance(o,list): return any(badk(v) for v in o)
        return False
    if r.method in ('PUT','PATCH','POST') and body:
        try: jb=json.loads(body)
        except Exception: jb=None
        if r.method=='PATCH' and isinstance(jb,dict): jb={k.replace('/','_'):v for k,v in jb.items()}
        if badk(jb): BADK.append(path);return await route.fulfill(status=400,json={"error":"Invalid key"})
    mm=re.match(r'/rooms/songpa-baro-care/labreq/(\w+)$',path)
    if mm and r.method=='PUT' and ARCH['mode']=='ok':
        no=mm.group(1);REQ.append(json.loads(body))
        setp('/labx/songpa-baro-care/'+no,{"t":1,"n":0,"ck":{"2025-06-10":{"wt":5.1,"bcs":6,"crea":1.1,"sdma":12,"bun":20,"alt":60},"2026-01-05":{"wt":5.4,"bcs":7,"crea":1.3,"sdma":15,"bun":24,"alt":95}}})
        return await route.fulfill(json={})
    if r.method=='POST':
        key='-N'+''.join(random.choice(string.ascii_letters) for _ in range(10));setp(path+'/'+key,json.loads(body));return await route.fulfill(json={'name':key})
    v=json.loads(body) if body else None
    setp(path,v if r.method!='DELETE' else None,patch=r.method=='PATCH')
    return await route.fulfill(json=v)


async def main():
    now=int(time.time()*1000);H=3600000
    mid=int(time.mktime(time.localtime(now/1000)[:3]+(0,0,0,0,0,-1)))*1000 # 앱은 처치 예정 시각(due)의 날짜로 "오늘" 기록을 가려서, 자정 직후엔 now-3H가 어제가 됨
    due0=max(now-3*H,mid+1)
    mk=lambda pid,nm:{"id":pid,"name":nm,"chartNo":pid[1:]+"07","species":"dog","bw":"5","category":"입원","logs":[],"tasks":[{"id":"t1","name":"바이탈 측정","due":due0,"every":1}]}
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"진료실","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{"h1":mk("h1","롱롱"),"h2":mk("h2","콩이")}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n);ok=ok and c
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1500,'height':900},permissions=['clipboard-read','clipboard-write'],accept_downloads=True);pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        vit=lambda pid,hr,ago:pg.evaluate(f"(()=>{{const p=find('care','{pid}');tDone(p,'t1',{{v:{{hr:{hr},rr:24,t:38.6}},quiet:true,at:Date.now()-{ago}*Math.min(3600000,(Date.now()-new Date().setHours(0,0,0,0))*0.45)}});save('care');render()}})()")
        card=lambda:pg.evaluate("(()=>{const c=document.querySelector('.pcc.vimg');return c?{t:c.innerText,upd:c.classList.contains('upd'),b:[...c.querySelectorAll('[data-act]')].map(x=>x.dataset.act+(x.dataset.m||''))}:null})()")
        await vit('h1',120,2);await pg.wait_for_timeout(300)
        await pg.evaluate("pcOpen();S.pcSel='h1';pcRender()");await pg.wait_for_timeout(400)
        c=await card();check('A card with copy+save buttons', c and 'vimgcptbl' in c['b'] and 'vimgsave' in c['b'] and not c['upd'])
        await pg.evaluate("document.querySelector('[data-act=vimgcp][data-m=tbl]').click()");await pg.wait_for_timeout(700)
        c=await card();print(c);check('after copy: card + buttons stay', c and 'vimgcptbl' in c['b'] and 'vimgcpgr' in c['b'] and 'vimgundo' in c['b'])
        await vit('h2',110,1);await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('[data-act=pcsel][data-id=h2]').click()");await pg.wait_for_timeout(400)
        c=await card();check('other patient B gets the card', bool(c) and 'vimgcptbl' in c['b'] and '110' in c['t'])
        await pg.evaluate("document.querySelector('[data-act=pcsel][data-id=h1]').click()");await pg.wait_for_timeout(300)
        await vit('h1',180,0);await pg.wait_for_timeout(400)
        c=await card();print(c);check('A new vital -> update card (+1)', c and c['upd'] and '+1' in c['t'] and '표 업데이트' in c['t'] and '🆕' in c['t'])
        badge=await pg.evaluate("document.querySelector('[data-act=pcsel][data-id=h1]').innerText");check('list row shows 📊+1', '📊+1' in badge)
        r=await pg.evaluate("vitRows(find('care','h1')).map(r=>r.nw)");check('image rows = old + new', r==[False,True])
        async with pg.expect_download() as dl:
            await pg.evaluate("document.querySelector('[data-act=vimgsave]').click()")
        d=await dl.value;fn=d.suggested_filename;pth=await d.path();import os;sz=os.path.getsize(pth);print(fn,sz)
        check('PNG file saved', fn.endswith('.png') and '바이탈' in fn and sz>5000)
        import shutil;shutil.copy(pth,'/tmp/vboth.png')
        await pg.wait_for_timeout(500)
        c=await card();check('after save: all in image, buttons stay', c and not c['upd'] and 'vimgcptbl' in c['b'])
        n=await pg.evaluate("Object.keys(find('care','h1').vimg).length");check('both A vitals marked', n==2)
        await pg.evaluate("document.querySelector('[data-act=vimgundo]').click()");await pg.wait_for_timeout(400)
        r=await pg.evaluate("vitRows(find('care','h1')).map(r=>r.nw)");check('undo only restores the latest added one', r==[False,True])
        tl=await pg.evaluate("careRows(find('care','h1'),'new').map(l=>l.text).join('|')");check('text copy has only the restored one', '180' in tl and '120' not in tl)
        # 그림 복사 뒤 글 '새 기록'을 복사하고 나서 되살려도 새 기록에 다시 들어가야 함
        await vit('h2',140,0);await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('[data-act=pcsel][data-id=h2]').click()");await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('[data-act=vimgcp][data-m=tbl]').click()");await pg.wait_for_timeout(600)
        await pg.evaluate("(()=>{const p=find('care','h2');p.logs.unshift({id:'l'+Date.now()+'zz',time:'12:00',d:todayStr(),text:'메모'});save('care');render()})()");await pg.wait_for_timeout(300)
        await pg.evaluate("pcCopy('new')");await pg.wait_for_timeout(400)
        check('text copy done, vitals not in new', await pg.evaluate("careRows(find('care','h2'),'new').length")==0)
        await pg.evaluate("document.querySelector('[data-act=vimgundo]').click()");await pg.wait_for_timeout(400)
        nl=await pg.evaluate("careRows(find('care','h2'),'new').map(l=>l.text).join('|')")
        check('undo after text copy -> vitals back in new', '110' in nl and '140' in nl and '메모' not in nl)
        await pg.evaluate("document.querySelector('[data-act=vimgcp][data-m=tbl]').click()");await pg.wait_for_timeout(600)
        check('re-image removes them from new again', await pg.evaluate("careRows(find('care','h2'),'new').length")==0)
        # 오늘 그림에 담았던 것은 어제 잰 것이라도 다음 그림에 다시 들어감 → 앞 그림과 바꿔 넣어도 빠지는 측정이 없음
        await pg.evaluate("(()=>{const p=find('care','h2');p.logs.forEach(l=>{if(/바이탈/.test(l.text))l.d='2000-01-01'})})();pcRender()");await pg.wait_for_timeout(300)
        r=await pg.evaluate("vitRows(find('care','h2')).map(r=>r.nw)");c=await card();check('rows imaged today stay in the next image even if measured yesterday', len(r)==2 and not any(r) and c and 'vimgcptbl' in c['b'])
        # 어제 그림에 담은 기록은 오늘 그림에 안 들어가지만 되살리기 버튼은 24시간 남음
        await pg.evaluate("(()=>{const p=find('care','h2'),y=new Date().setHours(0,0,0,0)-6e4;Object.keys(p.vimg).forEach(k=>{p.vimg[k]=y})})();pcRender()");await pg.wait_for_timeout(300)
        c=await card();check('undo button stays when imaged rows are out of window', c and c['b']==['vimgundo'])
        await b.close();print('errors',errs);print('ALL OK' if ok and not errs else 'SOME FAILED')
asyncio.run(main())
