# ⎋ ESC는 맨 위 팝업만 · 안내 문구는 전체 폭에서도 가운데 · 치아 사이 종괴 위치 · 옛 신경 기록 이전(Knuckling→앞·뒷다리, 병변 뼈→척추 통증) · 그림 말풍선
import asyncio,re,sys
src=open('tests/ckrep_t.py',encoding='utf-8').read().split('async def main(')[0];exec(src)
async def main():
    bad=[]
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"1","species":"dog","sex":"M","ps2":1,
        "pe":{"knuck_a":"2","knuck_b":"1","hop_a":"normal","nvpain":"T12","nvlv":"T13, L1"}}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1440,'height':900});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(800)
        await pg.evaluate("S.sel.checkup='c1';S.oCat='Neuro';render()");await pg.wait_for_timeout(500)
        # 이전
        pe=await pg.evaluate("find('checkup','c1').pe");print(pe)
        if pe.get('nvlv') or pe.get('nvpain')!='T12-L1' or pe.get('knuckp_a')!='normal' or pe.get('knuckp_b')!='delayed' or pe.get('hopp_a')!='normal': bad.append('migrate')
        # 안내 문구: 전체 폭에서도 화면 가운데
        c=await pg.evaluate("(()=>{toast('x');const r=document.querySelector('#toast').getBoundingClientRect();return (r.left+r.right)/2-innerWidth/2})()");print('toast off',c)
        if abs(c)>2: bad.append('toast')
        # ESC: 팝업만 닫힘
        await pg.evaluate("document.querySelector('[data-q=\"knuck_a\"]').click()");await pg.wait_for_timeout(300)
        st=await pg.evaluate("[!!document.querySelector('#wpM.open'),document.body.classList.contains('pcmode')]")
        await pg.keyboard.press('Escape');await pg.wait_for_timeout(300)
        st2=await pg.evaluate("[!!document.querySelector('#wpM.open'),document.body.classList.contains('pcmode'),S.sel.checkup]");print('esc',st,st2)
        if st!=[True,True] or st2!=[False,True,'c1']: bad.append('esc')
        # 치아 사이 종괴
        await pg.evaluate("S.oCat='Dent';S.dm='omloc';render()");await pg.wait_for_timeout(500)
        h=await pg.evaluate("""(()=>{const sv=document.querySelector('.dsvg'),p=find('checkup','c1'),pos=occPos('dog'),a=pos.find(o=>o.n===106),b=pos.find(o=>o.n===107),[cx,cy]=DJC(true);
          const mid=(a.X+b.X)/2,my=(a.Y+b.Y)/2,dx=mid-cx,dy=my-cy,L=Math.hypot(dx,dy);const q1=dGumAt(p,{x:mid+dx/L*16,y:my+dy/L*16}),q2=dGumAt(p,{x:a.X+dx/L*16,y:a.Y+dy/L*16}),q3=dGumAt(p,{x:mid-dx/L*16,y:my-dy/L*16});return [q1,q2,q3,!!document.querySelector('.oguide')]})()""");print('gum',h)
        if not(h[0].get('n2') and h[0]['s']=='b' and not h[1].get('n2') and h[2]['s']=='l' and h[3]): bad.append('gum')
        await pg.evaluate("""(()=>{const p=find('checkup','c1');dOmOpen(p,{i:-1,m:{n:106,n2:107,s:'b',w:'',h:'',d:[]}})})()""");await pg.wait_for_timeout(200)
        await pg.evaluate("document.querySelector('[data-act=domx][data-v=save]').click()");await pg.wait_for_timeout(300)
        ol=await pg.evaluate("find('checkup','c1').pe.omloc");print(ol)
        if ol!='106-107 interdental outer side' or await pg.evaluate("dOms(find('checkup','c1')).length")!=1: bad.append('omloc')
        # 말풍선
        await pg.evaluate("S.oCat='Skin/LN';render()");await pg.wait_for_timeout(400)
        bb=await pg.evaluate("(()=>{const r=document.querySelector('.sksvg[data-v=d]').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
        await pg.evaluate("document.querySelector('.sksvg[data-v=d]').scrollIntoView({block:'center'})");bb=await pg.evaluate("(()=>{const r=document.querySelector('.sksvg[data-v=d]').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
        await pg.mouse.move(bb[0]+bb[2]*.5,bb[1]+bb[3]*.45);await pg.mouse.move(bb[0]+bb[2]*.5+1,bb[1]+bb[3]*.45+1);await pg.wait_for_timeout(250)
        tip=await pg.evaluate("(document.querySelector('.maptip.on')||{}).innerText||''");print('tip',tip)
        if not tip: bad.append('tip')
        print('errs',errs);print('ALL OK' if not bad and not errs else 'FAIL '+str(bad))
asyncio.run(main())
