# 영상 판독 편의 3가지: 선 숨기기·얇게 / 짧은 축 수직 맞춤·경고 / 측정 조건·오차 범위 (vhs.html)
import asyncio,glob,os,base64
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','vhs.html'))
async def main():
    errs=[];bad=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);pg=await (await b.new_context(viewport={'width':1300,'height':900})).new_page()
        pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()));await pg.goto(URL)
        open('/tmp/vhs_rad.png','wb').write(base64.b64decode(await pg.evaluate("""()=>{const c=document.createElement('canvas');c.width=800;c.height=500;const x=c.getContext('2d');x.fillStyle='#667';x.fillRect(0,0,800,500);return c.toDataURL('image/png').split(',')[1]}""")))
        await pg.set_input_files('#file','/tmp/vhs_rad.png');await pg.wait_for_timeout(400)
        box=await pg.locator('#cv').bounding_box()
        await pg.mouse.move(box['x']+3,box['y']+3);await pg.mouse.down();await pg.mouse.move(box['x']+box['width']-3,box['y']+box['height']-3,steps=4);await pg.mouse.up();await pg.wait_for_timeout(200)
        z=await pg.evaluate('__vhs.z');box=await pg.locator('#cv').bounding_box()
        async def c(x,y):await pg.mouse.click(box['x']+x*z,box['y']+y*z)
        await c(60,100);await c(400,100)            # T4
        await c(200,100);await c(400,300)           # 장축 (대각선)
        await c(300,350);await c(500,380)           # 단축: 둘째 점은 긴 축에 수직으로 맞춰져야 함
        P=await pg.evaluate('__vhs.P')
        l=P['long'];s=P['short']
        dl=[l[1][0]-l[0][0],l[1][1]-l[0][1]];ds=[s[1][0]-s[0][0],s[1][1]-s[0][1]]
        dot=abs(dl[0]*ds[0]+dl[1]*ds[1]);print('수직 내적',dot)
        if dot>2:bad.append('짧은 축이 수직으로 안 맞음 %s'%dot)
        # 숨김: 누르는 동안 선·점이 사라지고(사진만), 떼면 돌아옴
        cnt='''()=>{const c=document.getElementById('cv'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=0;i<d.length;i+=4)if(Math.abs(d[i]-0x66)>20||Math.abs(d[i+2]-0x66)>20)n++;return n}'''
        a=await pg.evaluate(cnt)
        await pg.keyboard.down('h');await pg.wait_for_timeout(100);h=await pg.evaluate(cnt);await pg.keyboard.up('h');await pg.wait_for_timeout(100);a2=await pg.evaluate(cnt)
        print('보임/숨김/복원',a,h,a2)
        if not(a>200 and h==0 and a2==a):bad.append('H 숨김 이상 %s %s %s'%(a,h,a2))
        # 얇게: 선 픽셀이 줄어야 함
        await pg.evaluate("document.getElementById('cThin').click()");await pg.wait_for_timeout(100);t=await pg.evaluate(cnt);print('얇게',t)
        if not(0<t<a):bad.append('얇게 안 됨 %s/%s'%(t,a))
        await pg.evaluate("document.getElementById('cThin').click()")
        # 경고: 짧은 축 > 긴 축 / 척추 수 역전
        await pg.fill('#nA','3');await pg.fill('#nB','5');await pg.wait_for_timeout(100)
        w=await pg.inner_text('#wn');print('경고',w)
        if '척추 수가 긴 축보다 많' not in w:bad.append('척추 수 역전 경고 없음')
        await pg.fill('#nA','5');await pg.fill('#nB','4.5');await pg.wait_for_timeout(100)
        # 측정 조건 → 차트 문장
        await pg.select_option('#cIn','low');await pg.check('#cRot');await pg.wait_for_timeout(100)
        sen=await pg.inner_text('#sen');print(sen)
        if 'VHS 9.5' not in sen or '흡기 부족' not in sen or '회전 있음' not in sen or '우측 측방' not in sen:bad.append('조건 문장 이상 %s'%sen)
        # 0.5v 미만 변화 표시 (저장된 값 비교는 케어 노트 연결 시만 → 함수 직접 호출)
        s1=await pg.evaluate("__vhs.sentence({vhs:'9.2',vlas:''})")
        s2=await pg.evaluate("__vhs.sentence({vhs:'8.0',vlas:''})")
        print(s1.split(chr(10))[1]);print(s2.split(chr(10))[1])
        if '오차 범위' not in s1:bad.append('0.3 차이인데 오차 표시 없음')
        if '오차 범위' in s2:bad.append('1.5 차이인데 오차 표시됨')
        # 저장 파일에 조건이 들어가는지는 confirmSave 코드 확인용으로 소스 검사
        if 'cond:{insp' not in open(URL[7:]).read():bad.append('저장 JSON에 cond 없음')
    print('bad',bad,'errors',errs)
    return not bad and not errs
asyncio.run(main())
