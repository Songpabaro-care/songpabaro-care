# 케어 노트 → 측정 창: 환축번호로 심초음파·판막·심잡음 정보와 품종·체중·나이대를 넘기는지 (window.vhsPrev) · 가짜 Firebase
import json,re,asyncio,sys,glob
from urllib.parse import unquote
from playwright.async_api import async_playwright
DB={"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"Barotab1","ok":True}},
 "rooms":{"songpa-baro-care":{"care_patients":{
  "h1":{"id":"h1","name":"테스트견","chartNo":"3305","species":"dog","bw":"5.8","breed":"말티즈","birth":"2018-03-02","category":"입원","logs":[],
        "pe":{"eDx":"MMVD","eSt":"B2","eMV":"MR","eLA":"22","eAo":"12","eLVIDd":"36","mur":"Grade III/VI","vhs":"11.2"}},
  "h2":{"id":"h2","name":"정보없음","chartNo":"4410","species":"cat","category":"입원","logs":[],"pe":{}}}}}}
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
    if r.method=='PUT' and '/labreq/st-' in path:   # 서버 PC 점검 요청 → 서버 PC가 labx로 답하는 것을 흉내
        k=path.split('/')[-1]
        DB.setdefault('labx',{}).setdefault('songpa-baro-care',{})[k]={"t":1,"n":3,"mb":2,"newest":"","last":"","lerr":"","share":"off","shp":"","free":50,"watch":"ok","up":5,"ver":"12-13 00:00","hrs":24,
          "cpu":"Intel(R) Core(TM) Ultra 9 TEST","ram":32,"gpu":"Intel(R) Arc(TM) TEST","py":"","vn":7,"vmb":3}
    return await route.fulfill(json={})
async def main():
    bad=[];errs=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);pg=await (await b.new_context(viewport={'width':1300,'height':800})).new_page()
        pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        r=await pg.evaluate("window.vhsPrev('3305')");print(r)
        e=(r or {}).get('echo') or {}
        if r is None:bad.append('환축을 못 찾음')
        else:
            if e.get('dx')!='MMVD' or e.get('st')!='B2' or e.get('mv')!='MR' or e.get('murmur')!=3:bad.append('판막·진단·심잡음 정보 이상 %s'%e)
            if abs(float(e.get('laao') or 0)-1.83)>0.02:bad.append('LA/Ao 계산 이상 %s'%e.get('laao'))
            if not e.get('lvn'):bad.append('LVIDDN 없음(체중 5.8kg·LVIDd 36mm)')
            if r.get('breed')!='말티즈' or r.get('bw')!='5.8' or r.get('age') not in('4-7','8+'):bad.append('품종·체중·나이대 이상 %s'%r)
            if 'birth' in r or 'chartNo' in r or '2018' in json.dumps(r):bad.append('생년월일이 넘어감')
        r2=await pg.evaluate("window.vhsPrev('4410')");print(r2)
        if r2 is None or r2.get('echo') is not None:bad.append('초음파 없는 환축은 echo가 비어야 함 %s'%r2)
        await pg.evaluate("document.body.insertAdjacentHTML('beforeend','<button data-act=\"svopen\" id=\"tsv\">x</button>')");await pg.click('#tsv')
        await pg.wait_for_function("document.getElementById('sv')&&document.getElementById('sv').innerText.includes('측정 학습 자료')",timeout=20000)
        sv=await pg.inner_text('#sv');print(sv.replace('\n',' | ')[:400])
        if '측정 학습 자료 7건' not in sv or 'Ultra 9 TEST' not in sv or '메모리 32GB' not in sv or 'Python: 없음' not in sv:bad.append('서버 PC 점검 화면에 사양·Python·측정 자료가 안 보임')
    print('bad',bad,'errors',errs)
asyncio.run(main())
