# 📏 간격 점검: 손으로 고친 눈금 중 한 칸이 중간값의 0.75배보다 좁거나 1.3배보다 넓으면 그 칸을 짚어 경고하는지, 고른 간격은 안 건드리는지 (vhs.html)
import asyncio,glob,os
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','vhs.html'))
def cum(gaps):
    o=[0.0]
    for g in gaps:o.append(o[-1]+g)
    return o
CASES=[  # (이름, 칸 간격들, 기대: None=경고 없음 / (칸 번호, 넓음?))
 ('고른 간격',[40,41,39,42,40,41,40],None),
 ('천천히 넓어지는 간격(사람이 맞게 찍은 모양)',[34,33,35,34,36,38,39,42],None),
 ('조금 들쭉날쭉(±15%)',[40,46,36,44,38,45,40],None),
 ('한 칸이 절반(같은 척추에 두 번 찍음)',[40,41,20,41,40,42,40],(2,False)),
 ('한 칸이 2배(척추를 건너뜀)',[40,41,81,40,42,40,41],(2,True)),
 ('한 칸이 1.4배',[40,41,56,40,42,40,41],(2,True)),
 ('한 칸이 0.7배',[40,41,28,40,42,40,41],(2,False)),
]
async def main():
    errs=[];bad=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);pg=await (await b.new_context(viewport={'width':1300,'height':900})).new_page()
        pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto(URL);await pg.wait_for_timeout(300)
        for name,g,exp in CASES:
            r=await pg.evaluate("B=>__vhs.gapTest(B,[[10,10]])",cum(g))
            print(name,r)
            if exp is None:
                if r['b'] is not None:bad.append(name+': 경고가 뜨면 안 됨 %s'%r['b'])
            else:
                if r['b'] is None or r['b']['i']!=exp[0] or r['b']['wide']!=exp[1]:bad.append(name+': 기대 %s 인데 %s'%(exp,r['b']))
                elif ('건너뛰' in r['msg'])!=exp[1] or ('두 번' in r['msg'])==exp[1]:bad.append(name+': 안내 문구가 종류와 다름 %s'%r['msg'])
        # 손으로 찍은 점이 없으면(자동 눈금만) 경고하지 않음, 눈금 3개 이하도 안 함
        r=await pg.evaluate("()=>[__vhs.gapTest([0,40,80,200,240],[]).b,__vhs.gapTest([0,40,100],[[1,1]]).b]")
        if r[0] is not None or r[1] is not None:bad.append('자동 눈금뿐이거나 눈금이 너무 적으면 경고하지 않아야 함 %s'%r)
        # 📍 자동 눈금 점검: 눈금이 어두운 틈에 놓이면 점수가 낮고, 뼈 위에 놓이면 높아서 경고가 뜨는지 (가짜 밝기 줄)
        r=await pg.evaluate("""()=>{const N=600,mk=off=>{const f=[];for(let i=0;i<N;i++)f.push(Math.cos(2*Math.PI*(i-off)/46));return f},B=[0,46,92,138,184,230,276,322,368,414,460,506];
          return {gap:__vhs.gridGv(mk(23),B),bone:__vhs.gridGv(mk(0),B),flat:__vhs.gridGv(new Array(N).fill(1),B)}}""")
        print('눈금 점수',r)
        if r['gap'] is None or r['gap']>-0.5:bad.append('눈금이 틈에 놓였는데 점수가 안 낮음 %s'%r)
        if r['bone'] is None or r['bone']<0.6:bad.append('눈금이 뼈 위에 놓였는데 점수가 0.6을 안 넘음 %s'%r)
        if r['flat'] is not None:bad.append('밝기가 평평하면 점수를 안 내야 함 %s'%r)
        # 실제 흐름: 가짜 척추 사진에서 자동 눈금을 켜면 점수가 계산되고, 경고 문구는 점수가 0.6을 넘을 때만 뜨는지, 고친 눈금(경계 점)이 있으면 점검 안 하는지
        png=await pg.evaluate("""()=>{const c=document.createElement('canvas');c.width=900,c.height=400;const x=c.getContext('2d');x.fillStyle='#3a3a3a';x.fillRect(0,0,900,400);x.fillStyle='#cfcfcf';x.fillRect(0,170,900,60);
 for(let k=0;k<18;k++){const gx=100+k*46;x.fillStyle='#1a1a1a';x.fillRect(gx-3,170,6,60)}return c.toDataURL('image/png').split(',')[1]}""")
        import base64
        open('/tmp/vhs_gap.png','wb').write(base64.b64decode(png))
        await pg.set_input_files('#file','/tmp/vhs_gap.png');await pg.wait_for_timeout(400)
        box=await pg.locator('#cv').bounding_box()
        await pg.mouse.move(box['x']+2,box['y']+2);await pg.mouse.down();await pg.mouse.move(box['x']+box['width']-2,box['y']+box['height']-2,steps=4);await pg.mouse.up();await pg.wait_for_timeout(200)
        await pg.evaluate("()=>{const P=__vhs.P;P.t4=[[100,200],[400,200]];P.path=[];P.seed=[]}")
        await pg.click('#bAuto');await pg.wait_for_timeout(300)
        r=await pg.evaluate("()=>({gv:__vhs.atGv,bad:__vhs.autoGvBad(),warn:__vhs.extraWarn({}).filter(m=>m.indexOf('틈에 안 맞아')>=0).length})")
        print('자동 눈금',r)
        if r['gv'] is None:bad.append('자동 눈금인데 점수가 안 계산됨')
        elif r['bad']!=(r['gv']>0.6) or r['warn']!=(1 if r['bad'] else 0):bad.append('점수와 경고가 안 맞음 %s'%r)
        # 확정할 때: 자동 눈금을 안 고쳤으면 대조했는지 한 번 물어봄(취소하면 저장 안 함, 확인하면 같은 사진에서는 다시 안 물음)
        msgs=[]
        async def dh(d):
            msgs.append(d.message);await d.dismiss()
        pg.on('dialog',lambda d:asyncio.ensure_future(dh(d)))
        await pg.evaluate("()=>{__vhs.P.long=[[100,200],[400,200]];__vhs.P.short=[[100,200],[300,200]];document.getElementById('nA').value='6.5';document.getElementById('nB').value='4.5'}")
        await pg.evaluate("()=>__vhs.confirmSave()");await pg.wait_for_timeout(300)
        if not any('대조해 보셨나요' in m for m in msgs):bad.append('자동 눈금을 안 고치고 확정할 때 대조했는지 물어야 함 %s'%msgs)
        # 경계 점으로 고친 눈금이면(자동 눈금 그대로가 아니면) 점수를 안 매기고 이 질문도 안 함
        await pg.evaluate("()=>{const P=__vhs.P;P.seed=[[146,200],[192,200],[238,200]];P.seedN=[1,2,3]}")
        await pg.click('#bAuto');await pg.wait_for_timeout(300)
        r=await pg.evaluate("()=>({gv:__vhs.atGv,bad:__vhs.autoGvBad()})");print('고친 눈금',r)
        if r['gv'] is not None or r['bad']:bad.append('고친 눈금에는 자동 눈금 점검을 하면 안 됨 %s'%r)
        await b.close()
    print('bad',bad,'errors',errs)
    raise SystemExit(1 if bad or errs else 0)
asyncio.run(main())
