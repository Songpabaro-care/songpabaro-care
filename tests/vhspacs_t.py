# 🪟 인투벳 버튼 프로그램(127.0.0.1:47831)이 인투팍스 창을 내줄 때: 화면 공유를 묻지 않고 그 사진으로 영역 화면이 열리는지, 창 제목의 번호를 케어 노트 카드와 맞추는지, 프로그램이 없거나 창이 없으면 예전 화면 공유로 돌아가는지 (가짜 프로그램 · 가짜 Firebase · 8123 서버 필요)
import json,re,asyncio,glob
from urllib.parse import unquote
from playwright.async_api import async_playwright
DB={"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"Barotab1","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"테스트견","chartNo":"3305","species":"dog","bw":"5.8","category":"입원","logs":[]}},"checkup_patients":{}}}}
def get(path):
    o=DB
    for k in [x for x in path.split('/') if x]:
        if not isinstance(o,dict) or k not in o:return None
        o=o[k]
    return o
async def handle(route):
    r=route.request;u=r.url
    if 'accounts:signUp' in u:return await route.fulfill(json={"localId":"UIDtest99ZZ","idToken":"T","refreshToken":"R","expiresIn":"3600"})
    if 'securetoken' in u:return await route.fulfill(json={"user_id":"UIDtest99ZZ","id_token":"T","refresh_token":"R","expires_in":"3600"})
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if not m:return await route.abort()
    path=unquote(m.group(1))
    if r.method=='GET':
        if r.headers.get('accept')=='text/event-stream':
            return await route.fulfill(status=200,headers={"Content-Type":"text/event-stream"},body="event: put\ndata: "+json.dumps({"path":"/","data":get(path)})+"\n\n")
        return await route.fulfill(status=200,headers={"Content-Type":"application/json"},body=json.dumps(get(path)))
    return await route.fulfill(json={})
import io,base64
from PIL import Image,ImageDraw
def png():
    im=Image.new('RGB',(1200,760),(0,0,0));d=ImageDraw.Draw(im);d.rectangle([260,90,1150,740],fill=(120,130,140));d.text((300,100),'3305',fill=(255,255,255))
    b=io.BytesIO();im.save(b,'PNG');return b.getvalue()
PNG=png()
SHOT="""()=>{window.__gdm=0;navigator.mediaDevices.getDisplayMedia=async()=>{window.__gdm++;const c=document.createElement('canvas');c.width=1200;c.height=700;const x=c.getContext('2d');
 const d=()=>{x.fillStyle='#000';x.fillRect(0,0,1200,700);x.fillStyle='#8899aa';x.fillRect(100,110,700,560)};d();setInterval(d,100);return c.captureStream(10)}}"""
async def case(ctx,mode):
    pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.route(re.compile(r'^https://cdn\.jsdelivr\.net/'),lambda r:r.abort())
    await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
    async def tool(route):
        u=route.request.url
        if mode=='absent':return await route.abort()
        h={"Access-Control-Allow-Origin":"*"}
        if u.endswith('/pacs.json'):
            body=json.dumps({"found":False} if mode=='nowin' else {"found":True,"title":"IntoPACS [3305] 테스트견","left":0,"top":0,"width":1200,"height":760})
            return await route.fulfill(status=200,headers=dict(h,**{"Content-Type":"application/json"}),body=body)
        return await route.fulfill(status=200,headers=dict(h,**{"Content-Type":"image/png"}),body=PNG)
    await pg.route('http://127.0.0.1:47831/**',tool)
    await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
    await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(500);await pg.evaluate(SHOT)
    direct=None
    if mode=='tool':
        await pg.evaluate("window.__foc=0;window.focus=()=>{window.__foc++};0")
        async with pg.expect_popup(timeout=10000) as pi:await pg.evaluate("document.getElementById('fcVh').click()")
        pop=await pi.value;await pop.wait_for_function("window.__vhs&&window.__vhs.base",timeout=15000)
        direct={'left':await pg.locator('#vhsCrop').count(),'px':await pop.evaluate("Array.from(__vhs.base.getContext('2d').getImageData(5,5,1,1).data).slice(0,3)")};await pop.close()
        direct['foc']=await pg.evaluate('window.__foc')   # 바로 열 때는 케어 노트를 앞으로 부르지 않아요
        await pg.evaluate("window.__open=window.open;window.open=()=>null;window.__vhsW=null;document.getElementById('fcVh').click()");await pg.wait_for_selector('#vhsCrop canvas',timeout=10000);await pg.wait_for_timeout(300)
        direct['focBlocked']=await pg.evaluate('window.__foc');direct['blocked']='막았' in await pg.inner_text('#vhsCrop div');await pg.evaluate("window.open=window.__open;document.getElementById('vhsCrop').remove()")
        await pg.evaluate("document.getElementById('fcVh').dispatchEvent(new MouseEvent('click',{shiftKey:true,bubbles:true}))")
    else:await pg.evaluate("document.getElementById('fcVh').click()")
    await pg.wait_for_selector('#vhsCrop canvas',timeout=10000)
    r=await pg.evaluate("({gdm:window.__gdm,on:window.__vhsPacsOn,hint:document.querySelector('#vhsCrop div').textContent.slice(0,40),w:document.querySelector('#vhsCrop canvas').width,no:vhsTitleNo('IntoPACS [3305] 테스트견'),no2:vhsTitleNo('IntoPACS [987654]'),no3:vhsTitleNo('IntoPACS'),no4:vhsTitleNo('고객번호[ 3305 ], 동물번호[ 777777 ], 동물이름[ 가나 ], 몸무게[1.96]'),no5:vhsTitleNo('고객번호[ 987654 ], 동물번호[ 3305 ], 동물이름[ 테스트견 ], 몸무게[1.96]')})")
    r['direct']=direct
    return r,errs
async def main():
    bad=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);ctx=await b.new_context(viewport={'width':1300,'height':800})
        for mode in ('tool','absent','nowin'):
            r,errs=await case(ctx,mode);print(mode,r,errs)
            if errs:bad.append(mode+' 페이지 오류')
            if mode=='tool':
                if r['gdm']!=0:bad.append('프로그램이 있으면 화면 공유를 묻지 않아야 함')
                if r['on']!=1 or '인투팍스 창을 바로' not in r['hint']:bad.append('도구로 가져왔다는 안내가 없음')
                if r['w']<300:bad.append('사진이 안 열림')
                if r['direct']!={'left':0,'px':[0,0,0],'foc':0,'blocked':True,'focBlocked':1}:bad.append('확인 화면 없이 바로 열고 이름 자리를 가려야 함 %s'%r['direct'])
                if not r['no'] or r['no']['no']!='3305' or r['no']['nm']!='테스트견' or r['no'].get('bad'):bad.append('제목 번호를 카드와 못 맞춤 %s'%r['no'])
                if not r['no2'] or not r['no2'].get('bad'):bad.append('카드에 없는 번호는 확인 표시여야 함')
                if r['no3'] is not None:bad.append('번호 없는 제목은 null이어야 함')
                if not r['no4'] or r['no4']['no']!='777777' or not r['no4'].get('bad'):bad.append('동물번호[ ]를 우선해야 함(고객번호 아님) %s'%r['no4'])
                if not r['no5'] or r['no5']['no']!='3305' or r['no5'].get('bad'):bad.append('동물번호[ ]로 카드를 맞춰야 함 %s'%r['no5'])
            else:
                if r['gdm']!=1:bad.append(mode+': 예전 화면 공유로 돌아가야 함 %s'%r['gdm'])
                if r['on']:bad.append(mode+': 도구 표시가 켜지면 안 됨')
        await b.close()
    print('bad',bad)
asyncio.run(main())
