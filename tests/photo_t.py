# 📷 환축 사진(카드·치과 공용): 줄이기 → 서버 PC 임시 보관(labx dpu / 막히면 방 dpq) → 방에는 {t,n}만 · 다른 PC에서 받기 · 복사 이미지(사진만 / 치아 그림 아래) · 서버 PC 꺼짐 안내
# `python3 -m http.server 8123` 후 실행
import asyncio,re,sys,json,base64
src=open('tests/ckrep_t.py',encoding='utf-8').read().split('async def main(')[0];exec(src)
SRV={'on':True,'files':{}};DENYROOM={'on':False}   # 서버 PC 흉내: files[번호]={id:{t,j}}
async def handle2(route):
    r=route.request;u=r.url
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if m:
        from urllib.parse import unquote
        path=unquote(m.group(1))
        if DENYROOM['on'] and re.match(r'/rooms/songpa-baro-care/dpq/',path) and r.method=='PUT': return await route.fulfill(status=401,json={'error':'Permission denied'})
        mm=re.match(r'/(labx|rooms)/songpa-baro-care/(dpu|dpq)/(\w+)$',path)
        if mm and r.method=='PUT' and not (mm.group(1)=='labx' and ARCH['mode']=='deny'):
            x=json.loads(r.post_data);LOG.append('PHOTO-PUT '+path)
            if SRV['on']:   # 서버 PC가 가져가고 지움
                SRV['files'].setdefault(x['no'],{})[x['id']]={'t':x['t'],'j':x['j']}
                SRV.setdefault('meta',[]).append((x.get('nm'),x.get('s')))
                return await route.fulfill(json=x)
        mq=re.match(r'/rooms/songpa-baro-care/labreq/dp-(\d+)$',path)
        if mq and r.method=='PUT' and SRV.get('mode')=='drop': setp(path,{'t':1});return await route.fulfill(json={})
        if mq and r.method=='PUT' and SRV.get('mode')=='eat': return await route.fulfill(json={})
        if mq and r.method=='PUT':
            fs=SRV['files'].get(mq.group(1),{});arr=[{'id':k,'t':v['t'],'j':v['j']} for k,v in fs.items()]
            if SRV.get('page'):   # 새 서버 PC 흉내: sk 만큼 건너뛰고 page장씩, 전체 장수 tot
                try: sk=int((json.loads(r.post_data) or {}).get('sk') or 0)
                except Exception: sk=0
                tot=len(arr);arr=arr[sk:sk+SRV['page']];LOG.append('PULLSK %d'%sk)
                setp('/labx/songpa-baro-care/dp-'+mq.group(1),{'t':1,'n':len(arr),'tot':tot,'p':arr} if arr else {'t':1,'n':0,'tot':tot});return await route.fulfill(json={})
            setp('/labx/songpa-baro-care/dp-'+mq.group(1),{'t':1,'n':len(arr),'p':arr} if arr else {'t':1,'n':0});LOG.append('PULL '+path)
            return await route.fulfill(json={})
        if path.startswith('/rooms/songpa-baro-care/labreq/dpd-') and r.method=='PUT':
            LOG.append('DEL '+path);return await route.fulfill(json={})
    return await handle(route)
MK="""async()=>{const mk=(w,h,c)=>new Promise(r=>{const k=document.createElement('canvas');k.width=w;k.height=h;const g=k.getContext('2d');g.fillStyle=c;g.fillRect(0,0,w,h);g.fillStyle='#fff';g.font='80px sans-serif';g.fillText(c,50,150);k.toBlob(b=>r(new File([b],'a.jpg',{type:'image/jpeg'})),'image/jpeg',.9)});
 return [await mk(3200,2400,'#c33'),await mk(2400,3200,'#38c')]}"""
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"0012345","species":"dog","sex":"M","pe":{"tfx":"204","miss":"105"}}},
      "care_patients":{"h1":{"id":"h1","name":"보리","chartNo":"0012345","species":"dog","cat":"입원"}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n)
        if not c: ok=False
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1180,'height':900},permissions=['clipboard-read','clipboard-write'])
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(1000)
        await pg.evaluate("S.sel.checkup='c1';S.oCat='Dent';render()");await pg.wait_for_timeout(300)
        check('dental tab has photo button',await pg.evaluate("!!document.querySelector('[data-act=\"phopen\"][data-id=\"c1\"]')"))
        await pg.evaluate("PH.gap=100;PH.tries=20;PH.ptries=6")
        files=await pg.evaluate_handle(MK)
        await pg.evaluate("phOpen('checkup','c1')")
        check('sheet opens',await pg.evaluate("$('#phM').classList.contains('open')"))
        # 큰 사진 → 줄이기 + 업로드(방 밖 labx)
        await pg.evaluate("async f=>{const p=find('checkup','c1');await phAdd(p,[...f],'checkup')}",files);await pg.wait_for_timeout(500)
        L=await pg.evaluate("phList(find('checkup','c1')).map(x=>({w:x.w,h:x.h,st:x.st,kb:x.kb}))")
        check('shrunk to long edge 1600',L[0]['w']==1600 and L[0]['h']==1200 and L[1]['w']==1200 and L[1]['h']==1600)
        check('both stored on server PC (st ok)',[x['st'] for x in L]==['ok','ok'] and len(SRV['files'].get('12345',{}))==2)
        check('uploaded outside room (labx), not dpq',any(x.startswith('PHOTO-PUT /labx/') for x in LOG) and not any('/dpq/' in x for x in LOG))
        check('room has only tiny ref p.ph',await pg.evaluate("(()=>{const q=find('checkup','c1').ph;return q&&q.n===2&&q.t>0})()"))
        await pg.wait_for_timeout(800)
        room=json.dumps(DB['rooms'])
        check('no photo bytes in room data','data:image' not in room and '/9j/' not in room and 'dpq' not in room)
        check('photo size small-ish',all(x['kb']<600 for x in L))
        # 규칙이 labx 쓰기를 막으면 방 안 dpq로
        ARCH['mode']='deny';PH_BEFORE=len(LOG)
        f2=await pg.evaluate_handle(MK)
        await pg.evaluate("async f=>{PH.mode=null;const p=find('checkup','c1');await phAdd(p,[f[0]],'checkup')}",f2);await pg.wait_for_timeout(300)
        check('fallback to room dpq when labx denied',any('/rooms/songpa-baro-care/dpq/' in x for x in LOG[PH_BEFORE:]) and await pg.evaluate("phList(find('checkup','c1')).length===3 && phList(find('checkup','c1'))[2].st==='ok'"))
        ARCH['mode']='ok'
        # 규칙이 labx·dpq 모두 막으면 원인 안내
        ARCH['mode']='deny';DENYROOM['on']=True
        await pg.evaluate("async f=>{PH.mode=null;const p=find('checkup','c1');const n=phList(p).length;await phAdd(p,[f[0]],'checkup');window._w=phList(p)[n]}",f2);await pg.wait_for_timeout(300)
        check('rules denied → reason shown',await pg.evaluate("_w.st==='bad'&&_w.why.includes('규칙')&&$('#phS').innerText.includes('규칙')"))
        DENYROOM['on']=False;ARCH['mode']='ok'
        # 서버 PC 꺼짐 → 안내 + 남은 칸 지움
        SRV['on']=False;PH_BEFORE=len(LOG)
        await pg.evaluate("PH.mode=null;PH.tries=3")
        await pg.evaluate("async f=>{const p=find('checkup','c1');phList(p).length=0;await phAdd(p,[f[0]],'checkup')}",f2);await pg.wait_for_timeout(300)
        check('server off → bad + toast',await pg.evaluate("phList(find('checkup','c1'))[0].st==='bad'") and '서버 PC' in await pg.evaluate("$('#toast').textContent"))
        check('pending upload removed',any(x.startswith('DELETE /labx/songpa-baro-care/dpu/') for x in LOG[PH_BEFORE:]))
        check('upload body has seq s (nm key present)',all(m[1] for m in SRV.get('meta',[])) and len(SRV.get('meta',[]))>0 and all(m[0] is not None for m in SRV['meta']))
        SRV['on']=True
        # 다시 보내기
        await pg.evaluate("async()=>{const p=find('checkup','c1');await phSend(p,phList(p)[0],'checkup')}");await pg.wait_for_timeout(300)
        check('retry works',await pg.evaluate("phList(find('checkup','c1'))[0].st==='ok'"))
        # 다른 PC에서 받기
        pg2=await ctx.new_page();pg2.on('pageerror',lambda e:errs.append(str(e)))
        await pg2.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2)
        await pg2.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg2.wait_for_timeout(3500)
        await pg2.evaluate("setRoom('checkup')");await pg2.wait_for_timeout(1000);await pg2.evaluate("setRoom('care')");await pg2.wait_for_timeout(1000)
        await pg2.wait_for_timeout(500)
        bt=await pg2.evaluate("phBtn(find('care','h1'))")
        check('care card shows count from same-chart checkup card','<i>' in bt)
        check('care list tile has always-visible photo button',await pg2.evaluate("!!document.querySelector('.tile .t2ph[data-act=phopen][data-id=h1]')"))
        await pg2.evaluate("PH.gap=100;PH.ptries=8;phOpen('care','h1')")
        await pg2.wait_for_timeout(1800)  # PC에서 열면 사진이 없을 때 서버 사진을 한 번 자동으로 받아 와요 (끝나길 기다림)
        await pg2.evaluate("async()=>{await phPull(find('care','h1'))}");await pg2.wait_for_timeout(300)
        n2=await pg2.evaluate("phList(find('care','h1')).length")
        check('pulled photos on other device',n2>=1)
        # 서버 PC가 요청을 지우고도 응답 안 한 경우 / 요청을 못 본 경우 안내가 다름
        SRV['mode']='drop'
        await pg2.evaluate("async()=>{PH.ptries=2;await phPull(find('care','h1'))}");await pg2.wait_for_timeout(300)
        check('pull timeout (request not seen) says old version/off',('못 봤어요' in await pg2.evaluate("$('#toast').textContent")))
        SRV['mode']='eat'
        await pg2.evaluate("async()=>{PH.ptries=2;await phPull(find('care','h1'))}");await pg2.wait_for_timeout(300)
        check('pull timeout (request eaten, no reply) points to server log',('사진 요청 처리 실패' in await pg2.evaluate("$('#toast').textContent")))
        SRV['mode']=None
        check('pull request used labreq dp-번호',any(x.startswith('PULL ') for x in LOG))
        check('pulled photos start unselected',await pg2.evaluate("phList(find('care','h1')).every(x=>!x.use)"))
        check('nothing selected → next button asks to pick',('눌러' in await pg2.evaluate("document.querySelector('#phS [data-act=phnext]').textContent")))
        await pg2.evaluate("phList(find('care','h1')).forEach(x=>x.use=true)")
        # 한 장씩 복사: 사진 1장 = 줄인 크기 그대로
        await pg2.evaluate("async()=>{const p=find('care','h1');phOne(p,phList(p)[0].id)}");await pg2.wait_for_timeout(800)
        o1=await pg2.evaluate("""async()=>{const it=await navigator.clipboard.read();const b=await it[0].getType('image/png');const m=await createImageBitmap(b);const x=phList(find('care','h1'))[0];return [m.width,m.height,x.w,x.h,!!x.cp]}""")
        check('one-by-one copy keeps shrunk size (1600 long edge)',o1[0]==o1[2] and o1[1]==o1[3] and max(o1[0],o1[1])==1600 and o1[4])
        check('one-by-one button on each photo',await pg2.evaluate("document.querySelectorAll('#phS [data-act=phone]').length===phList(find('care','h1')).length"))
        # ▶ 다음 사진 복사: 고른 사진을 한 장씩 차례로
        await pg2.evaluate("async()=>{const p=find('care','h1');const L=phList(p);L.forEach(x=>{x.cp=false;x.use=true});phDraw()}")
        nn=await pg2.evaluate("phList(find('care','h1')).length")
        seq=[]
        for i in range(nn+1):
            lab=await pg2.evaluate("(document.querySelector('#phS [data-act=phnext]')||{}).textContent||''")
            await pg2.evaluate("document.querySelector('#phS [data-act=phnext]').click()");await pg2.wait_for_timeout(700)
            seq.append((lab,await pg2.evaluate("phList(find('care','h1')).filter(x=>x.cp).length")))
        check('next-copy label counts k/n then done',f'(1/{nn})' in seq[0][0] and ('모두 복사함' in seq[nn][0] if nn>0 else True))
        check('next-copy marks one more each press, wraps after all',[c for _,c in seq[:nn]]==list(range(1,nn+1)) and seq[nn][1]==1)
        await pg2.evaluate("async()=>{const p=find('care','h1');phList(p).forEach((x,i)=>{x.cp=false;x.use=i===0});phDraw()}")
        check('only chosen photos in sequence (1 chosen → 1/1)','(1/1)' in await pg2.evaluate("document.querySelector('#phS [data-act=phnext]').textContent"))
        await pg2.evaluate("phList(find('care','h1')).forEach(x=>x.use=true)")
        # 클립보드에는 image/png 하나만(글자가 같이 들어가면 인투벳이 글을 붙임) · 붙이는 곳 안내 · 전체 선택
        ty=await pg2.evaluate("async()=>{const it=await navigator.clipboard.read();return it[0].types}")
        check('clipboard has only image/png',ty==['image/png'])
        await pg2.evaluate("phOne(find('care','h1'),phList(find('care','h1'))[0].id)");await pg2.wait_for_timeout(600)
        check('toast tells where to paste (file drop area, not text box)','파일 올리는 곳' in await pg2.evaluate("$('#toast').textContent"))
        check('sheet shows paste place hint','글씨 입력창이 아니에요' in await pg2.evaluate("$('#phS').innerText"))
        await pg2.evaluate("document.querySelector('#phS [data-act=phall]').click()")
        check('select-all toggles off then on',await pg2.evaluate("phList(find('care','h1')).every(x=>!x.use)") and (await pg2.evaluate("document.querySelector('#phS [data-act=phall]').click();phList(find('care','h1')).every(x=>x.use)")))
        # 합쳐 복사는 없어짐 · 치과 그림에 사진 안 붙음 · 선택한 사진을 낱장 JPG로 저장(다운로드 / 폴더)
        check('no merge-copy button left',await pg2.evaluate("!document.querySelector('#phS [data-act=phcopy],#phS [data-act=phcols]') && typeof phOut==='undefined' && typeof phBlock==='undefined'"))
        d0=await pg.evaluate("""async()=>{const p=find('checkup','c1');phList(p).forEach(x=>x.use=true);dentPng(p,1);await new Promise(r=>setTimeout(r,3000));const it=await navigator.clipboard.read();const b=await it[0].getType('image/png');const m=await createImageBitmap(b);return [m.width,m.height]}""")
        d00=await pg.evaluate("""async()=>{const p=find('checkup','c1');phList(p).forEach(x=>x.use=false);dentPng(p,1);await new Promise(r=>setTimeout(r,3000));const it=await navigator.clipboard.read();const b=await it[0].getType('image/png');const m=await createImageBitmap(b);return [m.width,m.height]}""")
        check('dental image same with or without selected photos (no merge)',d0==d00 and d0[0]==1800)
        await pg2.evaluate("phList(find('care','h1')).forEach((x,i)=>x.use=i<2);phDraw()")
        async def dl(sel):
            names=[]
            pg2.on('download',lambda d:names.append(d.suggested_filename))
            await pg2.evaluate("document.querySelector('%s').click()"%sel);await pg2.wait_for_timeout(1800)
            return names
        names=await dl('#phS [data-act=phsavedl]')
        check('save 2 selected → 2 separate jpg downloads (_01,_02)',len(names)==2 and names[0].endswith('_01.jpg') and names[1].endswith('_02.jpg') and all(n.endswith('.jpg') for n in names))
        await pg2.evaluate("""window.__w=[];window.showDirectoryPicker=async()=>({getFileHandle:async(n)=>({createWritable:async()=>({write:async b=>{window.__w.push([n,b.size,b.type])},close:async()=>{}})})});phDraw()""")
        check('folder-save button appears when picker exists',await pg2.evaluate("!!document.querySelector('#phS [data-act=phsavedir]')"))
        await pg2.evaluate("document.querySelector('#phS [data-act=phsavedir]').click()");await pg2.wait_for_timeout(800)
        wr=await pg2.evaluate("window.__w")
        check('folder-save writes 2 jpg files, each a separate file',len(wr)==2 and wr[0][0]!=wr[1][0] and all(w[2]=='image/jpeg' and w[1]>1000 for w in wr))
        await pg2.evaluate("phList(find('care','h1')).forEach(x=>x.use=false);phDraw();phSaveSel(find('care','h1'),false)");await pg2.wait_for_timeout(300)
        check('save with none selected asks to pick first','고르세요' in await pg2.evaluate("$('#toast').textContent"))
        check('sheet explains multi-select in Intovet 이미지 추가','이미지 추가' in await pg2.evaluate("$('#phS').innerText"))
        # 지우기 → 서버 PC 사본도 지우라고 요청
        await pg.evaluate("async()=>{const p=find('checkup','c1');phDel(p,phList(p)[0].id,'checkup')}");await pg.wait_for_timeout(300)
        check('delete asks server PC to delete',any(x.startswith('DEL /rooms/songpa-baro-care/labreq/dpd-') for x in LOG))
        check('no page errors',not errs)
        if errs: print(errs[:3])
        await b.close()
    print('ALL PASS' if ok else 'SOME FAIL');sys.exit(0 if ok else 1)
asyncio.run(main())
