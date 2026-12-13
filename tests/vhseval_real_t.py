# 📏 실제 측정 자료로 자동 눈금 정확도 재기: 사람이 경계 점을 직접 고쳐 확정한 자료(json)에서 T4 점·길이 점만 꺼내 자동 눈금으로 다시 계산하고,
# 사람이 확정한 VHS와 얼마나 다른지(오차 v) 보여줘요. 실제 영상이라 자료는 저장소 밖 폴더에 두고 VHS_SAMPLES=폴더 로 알려 줘요 (없으면 건너뜀 · 8123 서버 필요).
# json은 '이 PC에서 저장한 학습 자료'(imageDataUrl 포함) 또는 서버 PC vhs 폴더의 json + 같은 이름 .jpg 둘 다 돼요.
import asyncio,glob,base64,json,os,sys
from playwright.async_api import async_playwright
D=os.environ.get('VHS_SAMPLES')
if not D or not os.path.isdir(D):
    print('VHS_SAMPLES 폴더가 없어 건너뜀');sys.exit(0)
def load(f):
    d=json.load(open(f,encoding='utf-8'));du=d.get('imageDataUrl')
    if not du:
        j=os.path.splitext(f)[0]+'.jpg'
        if not os.path.exists(j):return None
        du='data:image/jpeg;base64,'+base64.b64encode(open(j,'rb').read()).decode()
    P=d.get('points') or {}
    if len(P.get('t4',[]))!=2 or len(P.get('long',[]))!=2 or len(P.get('short',[]))!=2 or d.get('vhs') is None:return None
    return d,du
async def main():
    es=[];row=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);pg=await (await b.new_context(viewport={'width':1300,'height':900})).new_page()
        await pg.goto('http://127.0.0.1:8123/vhs.html')
        for f in sorted(glob.glob(os.path.join(D,'**','*.json'),recursive=True)):
            r=load(f)
            if not r:continue
            d,du=r;P=d['points']
            await pg.evaluate("""async(du)=>{const r=await fetch(du);window.__vhsPending={blob:await r.blob(),t:Date.now(),masked:true}}""",du)
            async with pg.expect_popup() as pi:await pg.evaluate("window.open('vhs.html','p'+Date.now(),'popup=yes,width=1180,height=800')")
            pop=await pi.value;await pop.wait_for_function("window.__vhs&&window.__vhs.base&&window.__vhs.base.width>0",timeout=15000);await pop.wait_for_timeout(300)
            await pop.evaluate("(p)=>{const P=__vhs.P;P.t4=p.t4;P.path=p.path||[];P.seed=[];P.long=p.long;P.short=p.short;P.vlas=p.vlas||[]}",P)
            await pop.click('#bAuto');await pop.wait_for_timeout(500)
            v=await pop.evaluate("()=>[+document.getElementById('nA').value,+document.getElementById('nB').value]")
            e=round(v[0]+v[1],1)-d['vhs'];es.append(e);row.append('%s %+.1f'%(os.path.basename(f)[-12:-5],e));await pop.close()
        await b.close()
    if not es:print('쓸 수 있는 자료가 없어요 (T4·긴 축·짧은 축 점과 VHS가 있는 json)');return
    print('자료 %d건 · 자동 눈금 VHS 오차(자동-사람): 평균 |%.2f| v · 최대 |%.2f| v · 치우침 %+.2f v'%(len(es),sum(abs(x) for x in es)/len(es),max(abs(x) for x in es),sum(es)/len(es)))
    print(' | '.join(row))
asyncio.run(main())
