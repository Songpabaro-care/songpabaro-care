# 💊 처방 스캐너 🖥 화면 가져오기: 처음 한 번만 고르기 창(전체 화면 힌트) → 공유 유지 → 다음부턴 바로 찍기 · 공유 중 표시·멈추기 · 공유가 끝나면 다시 고르기
import re,asyncio,os,sys
sys.argv=[sys.argv[0]]
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'rxscan_t.py'),encoding='utf-8').read().split('\nasync def main():')[0]
exec(src)
STUB="""()=>{window.__gdm=[];window.__got=[];let n=0;
 navigator.mediaDevices.getDisplayMedia=async o=>{window.__gdm.push(o);const c=document.createElement('canvas');c.width=1920;c.height=1080;const g=c.getContext('2d');
  const paint=()=>{n++;g.fillStyle=`rgb(${n%250},10,10)`;g.fillRect(0,0,1920,1080)};paint();const t=setInterval(paint,50);const st=c.captureStream(20);st.getVideoTracks()[0].addEventListener('ended',()=>clearInterval(t));window.__st=st;return st};
 rxsEntry=c=>{window.__got.push([c.width,c.height])}}"""
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium');errs=[]
        pg=await b.new_page(viewport={"width":1280,"height":760});pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("()=>{qls('fchat','1');qls('fcmin','0');fcShow();document.getElementById('fcRx').click()}");await pg.wait_for_timeout(300)
        await pg.evaluate(STUB)
        st=lambda: pg.evaluate("()=>({n:__gdm.length,got:__got.length,o:__gdm[0]||null,live:rxsLive(),btn:document.querySelector('#fcRxP [data-r=scr]').textContent,bar:!document.querySelector('#fcRxP .rxs-live').hidden})")
        await pg.click('#fcRxP [data-r=scr]');await pg.wait_for_timeout(900);s=await st()
        ok('처음: 고르기 창 1번 · 전체 화면 힌트',s['n']==1 and s['o']['video']['displaySurface']=='monitor' and s['o'].get('selfBrowserSurface')=='exclude',s['o'])
        ok('처음: 한 장면 찍어 넘김 (1920×1080)',s['got']==1 and await pg.evaluate("()=>__got[0].join('x')")=='1920x1080')
        ok('공유 중 표시·📸 버튼',s['live'] and s['bar'] and '📸' in s['btn'],s)
        ok('찍은 뒤 영상은 멈춰 있음',await pg.evaluate("()=>RXST.v.paused"))
        ok('트랙에서 바로 한 장면(ImageCapture) 씀 · 영상 재생 없이',await pg.evaluate("()=>!!window.ImageCapture"))
        await pg.click('#fcRxP [data-r=scr]');await pg.wait_for_timeout(900);s=await st()
        ok('두 번째: 고르기 창 없이 바로 찍음',s['n']==1 and s['got']==2,s)
        # 창을 닫았다 열어도 공유 유지
        await pg.click('#fcRxP [data-r=x]');await pg.wait_for_timeout(200);await pg.evaluate("()=>document.getElementById('fcRx').click()");await pg.wait_for_timeout(300);s=await st()
        ok('스캐너를 닫았다 열어도 공유 유지·표시',s['live'] and s['bar'] and '📸' in s['btn'],s)
        await pg.click('#fcRxP [data-r=stop]');await pg.wait_for_timeout(300);s=await st()
        ok('⏹ 멈추기: 공유 끝·표시 숨김·🖥 버튼',not s['live'] and not s['bar'] and '🖥' in s['btn'] and await pg.evaluate("()=>__st.getVideoTracks()[0].readyState")=='ended',s)
        await pg.click('#fcRxP [data-r=scr]');await pg.wait_for_timeout(900);s=await st()
        ok('멈춘 뒤 다시 누르면 고르기 창 다시',s['n']==2 and s['got']==3 and s['live'],s)
        # 브라우저의 '공유 중지'로 끝나면(track ended) 표시가 꺼짐
        await pg.evaluate("()=>{const t=__st.getVideoTracks()[0];t.stop();t.dispatchEvent(new Event('ended'))}");await pg.wait_for_timeout(300);s=await st()
        ok('브라우저에서 공유 중지 → 표시 꺼지고 다음엔 다시 고르기',not s['live'] and not s['bar'],s)
        ok('브라우저에서 끊기면 이유 안내',('끊겼어요' in await pg.evaluate("()=>document.querySelector('#fcRxP .rxs-m').textContent")))
        # 크롬 창이 가려져(화면 갱신 신호 없음) ImageCapture도 없을 때도 멈추지 않고 찍음
        await pg.evaluate(STUB);await pg.evaluate("()=>{window.ImageCapture=undefined;HTMLVideoElement.prototype.requestVideoFrameCallback=function(){}}")
        await pg.click('#fcRxP [data-r=scr]');await pg.wait_for_timeout(1500)
        ok('가려진 창(프레임 신호 없음)에서도 0.5초 안에 찍음',await pg.evaluate("()=>__got.length")==1)
        # 고르기 창에서 취소하면 안내
        await pg.evaluate("()=>{rxsStop();navigator.mediaDevices.getDisplayMedia=async()=>{throw new DOMException('no','NotAllowedError')}}")
        await pg.click('#fcRxP [data-r=scr]');await pg.wait_for_timeout(400)
        ok('취소하면 안내 문구',('가져오지 못했어요' in await pg.evaluate("()=>document.querySelector('#fcRxP .rxs-m').textContent")) and not await pg.evaluate("()=>rxsLive()"))
        print('\n'.join(LOG));print('errors',errs);await b.close()
try:
    asyncio.run(main())
except Exception as e:
    print('\n'.join(LOG));print('CRASH',str(e).split(chr(10))[0][:300])
