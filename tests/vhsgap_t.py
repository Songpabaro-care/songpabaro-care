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
        await b.close()
    print('bad',bad,'errors',errs)
    raise SystemExit(1 if bad or errs else 0)
asyncio.run(main())
