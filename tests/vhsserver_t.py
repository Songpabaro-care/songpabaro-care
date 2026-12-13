# 측정자 목록(방 공유) + 확정하면 서버 PC 칸(labx/방/vhsu)으로 영상·점·값을 보내고, 못 보내면 대기열에 남겼다 다시 보내는지 (vhs.html · 가짜 Firebase)
import asyncio,glob,os,json,base64
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','vhs.html'))
async def main():
    errs=[];bad=[]
    db={};puts=[];bodies={};state={'take':True}
    async def route(r):
        q=r.request;u=q.url
        if 'securetoken' in u:return await r.fulfill(status=200,content_type='application/json',body=json.dumps({'id_token':'T','refresh_token':'R','user_id':'U'}))
        path=u.split('firebasedatabase.app/')[1].split('.json')[0]
        if q.method=='PUT':
            db[path]=json.loads(q.post_data);puts.append(path)
            if '/vhsu/' in path:bodies[path]=json.loads(q.post_data)
            if '/vhsu/' in path and state['take']:
                async def take():
                    await asyncio.sleep(.5);db.pop(path,None)
                asyncio.ensure_future(take())
            return await r.fulfill(status=200,content_type='application/json',body='null')
        if q.method=='DELETE':db.pop(path,None);return await r.fulfill(status=200,content_type='application/json',body='null')
        return await r.fulfill(status=200,content_type='application/json',body=json.dumps(db.get(path)))
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);ctx=await b.new_context(viewport={'width':1300,'height':900})
        await ctx.route('**/*firebasedatabase.app/**',route);await ctx.route('**/securetoken.googleapis.com/**',route)
        await ctx.add_init_script("localStorage.setItem('sbauth',JSON.stringify({rt:'R'}));localStorage.setItem('roomCode','ROOM1')")
        await ctx.add_init_script("Object.defineProperty(window,'opener',{value:{closed:false,vhsPrev:n=>n==='77'?{name:'',vhs:'',vlas:'',sp:'dog',breed:'말티즈',bw:'4.2',age:'4-7',echo:{dx:'MMVD',st:'B2',laao:1.8,lvn:1.9,murmur:3}}:null}})")
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.on('dialog',lambda d:asyncio.ensure_future(d.accept('테스터A') if d.type=='prompt' else d.accept()))
        await pg.goto(URL)
        png=await pg.evaluate("()=>{const c=document.createElement('canvas');c.width=800;c.height=400;const x=c.getContext('2d');x.fillStyle='#889';x.fillRect(0,0,800,400);return c.toDataURL('image/png').split(',')[1]}")
        open('/tmp/vhs_srv.png','wb').write(base64.b64decode(png))
        await pg.set_input_files('#file','/tmp/vhs_srv.png');await pg.wait_for_timeout(400)
        box=await pg.locator('#cv').bounding_box()
        await pg.mouse.move(box['x']+3,box['y']+3);await pg.mouse.down();await pg.mouse.move(box['x']+box['width']-3,box['y']+box['height']-3,steps=4);await pg.mouse.up();await pg.wait_for_timeout(200)
        z=await pg.evaluate('__vhs.z');box=await pg.locator('#cv').bounding_box()
        async def c(x,y):await pg.mouse.click(box['x']+x*z,box['y']+y*z)
        # 측정자 추가 → 방 공유 목록에 저장
        await pg.select_option('#who','__add');await pg.wait_for_timeout(500)
        print('방 목록',db.get('rooms/ROOM1/vhsvets'))
        if db.get('rooms/ROOM1/vhsvets')!=['테스터A']:bad.append('측정자 목록이 방에 안 올라감 %s'%db.get('rooms/ROOM1/vhsvets'))
        await c(60,200);await c(600,200);await c(60,260);await c(210,260);await c(120,320);await c(120,356)
        await pg.fill('#nA','5');await pg.fill('#nB','4.5')
        await pg.evaluate("window.__vhsSetNo({no:'77',nm:'',how:'자동으로 읽음'})");await pg.wait_for_timeout(200)   # 환축번호 자동 읽기 경로
        pt=await pg.evaluate('__vhs.ptInfo()');print('케어 노트에서 채움',pt)
        if pt!={'breed':'말티즈','bw':4.2,'age':'4-7'}:bad.append('케어 노트 정보가 안 채워짐 %s'%pt)
        et=await pg.inner_text('#echoTx');print(et)
        if 'LA/Ao 1.8' not in et or 'MMVD' not in et:bad.append('심초음파 요약이 안 보임 %s'%et)
        await pg.check('#eSame')
        await pg.select_option('#pCf','low')
        await pg.evaluate('__vhs.vqTries(3)')
        await pg.click('#bOk');await pg.wait_for_timeout(2500)
        v=[k for k in puts if '/vhsu/' in k];print('서버 칸 쓰기',v)
        if len(v)!=1 or not v[0].startswith('labx/ROOM1/vhsu/'):bad.append('서버 칸으로 안 보냄 %s'%puts)
        else:
            body=bodies[v[0]]
            if body.get('no')!='77':bad.append('환축번호가 서버 PC로 전달되지 않음(가명 키용) %s'%body.get('no'))
            m=json.loads(body['m']);print('보낸 자료 키',sorted(m.keys()),'측정자',m.get('by'))
            if m.get('by')!='테스터A':bad.append('측정자가 자료에 안 들어감')
            h=(m.get('hash') or {});print('지문',h.get('full'),'작업',m.get('work'),'확신도',m.get('conf'),'환축',m.get('pt'))
            import re
            if not(re.fullmatch(r'[0-9a-f]{64}',h.get('full') or '') and re.fullmatch(r'[0-9a-f]{64}',h.get('crop') or '')):bad.append('영상 지문 형식 이상')
            if m.get('conf')!='low' or (m.get('pt') or {}).get('breed')!='말티즈':bad.append('확신도·환축 정보가 자료에 안 들어감')
            ec=m.get('echo') or {}
            if ec.get('dx')!='MMVD' or ec.get('laao')!=1.8 or ec.get('sameVisit') is not True or ec.get('src')!='care':bad.append('심초음파 정보가 자료에 안 들어감 %s'%ec)
            w=m.get('work') or {}
            if not(isinstance(w.get('sec'),int) and w['sec']>=0 and isinstance(w.get('undo'),int) and isinstance(w.get('moved'),int)):bad.append('작업 기록 이상 %s'%w)
            if base64.b64decode(body['j'])[:2]!=b'\xff\xd8':bad.append('영상이 JPEG가 아님')
            if 'no' in m or 'name' in m or 'pk' in m or 'imageDataUrl' in m:bad.append('환자 정보·영상 데이터가 자료에 섞임')
        if not await pg.evaluate('document.getElementById("echoRow").hidden'):bad.append('확정 뒤에 심초음파 줄이 안 숨겨짐')
        for i in ['pBr','pBw','pAg','pCf']:
            if await pg.input_value('#'+i):bad.append('확정 뒤에 환축 칸이 안 비워짐 '+i)
        txt=await pg.inner_text('#srv');print(txt)
        if '1건' not in txt:bad.append('서버로 보낸 건수 표시 이상 %s'%txt)
        # 서버 PC가 안 가져가는 경우 → 대기열에 남음
        state['take']=False;puts.clear()
        await pg.evaluate("document.getElementById('bClear').click()")
        await pg.evaluate('window.scrollTo(0,0)');box=await pg.locator('#cv').bounding_box()
        await c(60,200);await c(600,200);await c(60,260);await c(210,260);await c(120,320);await c(120,356)
        await pg.fill('#nA','5');await pg.fill('#nB','4.5')
        await pg.click('#bOk');await pg.wait_for_timeout(3000)
        txt=await pg.inner_text('#srv');print(txt)
        if '대기 1건' not in txt:bad.append('못 보낸 건이 대기열에 없음 %s'%txt)
        if [k for k in db if '/vhsu/' in k]:bad.append('안 가져간 칸이 안 지워짐')
        # 서버가 살아나면 다시 보냄
        state['take']=True;await pg.evaluate('__vhs.vqRun()');await pg.wait_for_timeout(2500)
        txt=await pg.inner_text('#srv');print(txt)
        if '대기' in txt:bad.append('다시 보내기 실패 %s'%txt)
    print('bad',bad,'errors',errs)
asyncio.run(main())
