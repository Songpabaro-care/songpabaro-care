# 👁 눈 그림 도구: ⭕ 동그라미(끌어서 키우기·옮기기·크기 단추)와 🩸 신생혈관(가지·섬 · 시계 방향·길이 자동), 지금 그리기와 섞어 쓰기
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/eyetool_t.py · 이름·번호는 모두 가짜
import re,asyncio,sys
from playwright.async_api import async_playwright
bad=[]
def chk(l,c,x=''):
    print('OK ' if c else 'BAD',l,'' if c else '→ '+str(x)[:500],flush=True)
    if not c: bad.append(l)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1180,'height':1500},device_scale_factor=2);pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://'),lambda r:r.abort())
        async def boot():
            await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.add_style_tag(content='#gate{display:none!important}');await pg.wait_for_timeout(1200)
            await pg.evaluate("()=>{S.p.checkup=[{id:'e1',name:'눈이',chartNo:'31',species:'dog',category:'검진'}];S.live={checkup:true};S.cached={};setRoom('checkup');S.sel.checkup='e1';S.oCat='Eye';S.pqOpen=null;find('checkup','e1').pq=['Eye'];render();const g=document.getElementById('gate');if(g)g.classList.remove('open')}");await pg.wait_for_timeout(400)
        await boot();pe=lambda:pg.evaluate("find('checkup','e1').pe||{}")
        async def drag(s,P):
            await pg.evaluate("s=>document.querySelector('.eysvg[data-s='+s+']').scrollIntoView({block:'center'})",s);await pg.wait_for_timeout(150)
            r=await pg.evaluate("s=>{const r=document.querySelector('.eysvg[data-s='+s+']').getBoundingClientRect();return[r.left,r.top,r.width]}",s);q=[(r[0]+r[2]*u/100,r[1]+r[2]*v/100) for u,v in P]
            await pg.mouse.move(*q[0]);await pg.mouse.down()
            for x in q[1:]: await pg.mouse.move(*x,steps=5)
            await pg.mouse.up();await pg.wait_for_timeout(250)
        tool=lambda k:pg.evaluate("k=>document.querySelector('[data-act=eytl][data-v='+k+']').click()",k)
        cir=lambda s='a':pg.evaluate("s=>eyParse(find('checkup','e1').pe['eyd_'+s]).map(eyCir)",s)
        near=lambda a,b,t=1:abs(a-b)<=t
        chk('처음 도구는 지금 쓰던 그리기',await pg.evaluate("eyTool()")=='draw')
        await tool('cir');await drag('a',[(64,36),(74,36)]);c=(await cir())[0];v=await pe()
        chk('동그라미: 누른 자리에서 끈 만큼 커짐',c and near(c['x'],64) and near(c['y'],36) and near(c['r'],10),c)
        chk('위치·시계·크기가 칸에 자동, 궤양으로 시작',v.get('ulcer_a')=='+' and v.get('ulcloc_a')=='paracentral' and v.get('ulcclk_a')=='2시' and re.match(r'~2[5-7]% × 2[5-7]%',v.get('ulcpc_a','')),v)
        await drag('a',[(74,36),(80,36)]);c=await cir();chk('테두리를 끌면 크기만',len(c)==1 and near(c[0]['r'],16) and near(c[0]['x'],64),c)
        await drag('a',[(64,36),(54,46)]);c=await cir();chk('안쪽을 끌면 자리만',len(c)==1 and near(c[0]['x'],54) and near(c[0]['y'],46) and near(c[0]['r'],16),c)
        await pg.click('#eyp [data-act=eyrz][data-v="1.5"]');await pg.wait_for_timeout(200);c2=await cir();await pg.click('#eyp [data-act=eyrz][data-v="-1.5"]');await pg.wait_for_timeout(200);c3=await cir();chk('크게·작게 단추',near(c2[0]['r'],c[0]['r']+1.5,.2) and near(c3[0]['r'],c[0]['r'],.2),(c2,c3))
        await drag('a',[(54,46),(54,46)]);c=await cir();chk('찍은 동그라미를 그냥 누르면 그대로',len(c)==1 and await pg.evaluate("document.querySelector('.eysvg[data-s=a] .eyp').style.display!=='none'"),c)
        await drag('a',[(50,80),(50,80)]);c=await cir();chk('빈 곳을 콕 누르면 작은 동그라미 하나 더',len(c)==2 and c[1]['r']==4,c)
        await tool('draw');await drag('a',[(25,45),(30,40),(34,46),(28,52)]);c=await cir();chk('그리기와 섞어 써도 둘 다 남음',len(c)==3 and c[2] is None,c)
        # 신생혈관
        await tool('ves');await drag('a',[(80,27),(66,40)]);v=await pe();V=await pg.evaluate("eyVP(find('checkup','e1').pe.eyv_a)")
        chk('혈관: 가장자리에서 시작하고 시계 방향·길이 자동',v.get('neov_a')=='+' and v.get('neoclk_a')=='2시' and re.match(r'~(4[0-9]|5[0-5])%',v.get('neoln_a','')) and near(((V[0][0][0]-50)**2+(V[0][0][1]-50)**2)**.5,38,.3),(v,V))
        await drag('a',[(70,50),(86,50)]);await drag('a',[(50,22),(50,22)]);v=await pe();V=await pg.evaluate("eyVP(find('checkup','e1').pe.eyv_a)")
        chk('안에서 바깥으로 긋거나 콕 눌러도 됨 · 시계 방향이 모임',len(V)==3 and v['neoclk_a']=='2~3시, 12시' and V[2][0]==[50,12] and V[1][0][0]>87,(v['neoclk_a'],V))
        chk('11·12·1시는 이어서 적음',await pg.evaluate("eyVStat([[[31,17],[40,30]],[[50,12],[50,30]],[[69,17],[60,30]]]).clk")=='11~1시')
        chk('병변 칸은 혈관 때문에 바뀌지 않음',v['ulcer_a']=='+' and len(await cir())==3)
        await pg.click('#eyp [data-k=neodp][data-v=superficial]');await pg.wait_for_timeout(200);await pg.screenshot(path='/tmp/eyetool.png')
        n1=await pg.evaluate("document.querySelectorAll('.eysvg[data-s=a] polyline').length");await pg.click('#eyp [data-k=neodp][data-v=deep]');await pg.wait_for_timeout(200);n2=await pg.evaluate("document.querySelectorAll('.eysvg[data-s=a] polyline').length");chk('표층은 잔가지가 있고 심층은 곧은 선',n1>n2==3,(n1,n2))
        t=await pg.evaluate("(()=>{const p=find('checkup','e1');return lnGroups({t:'Eye',s:['OS','OD']},p).at})()");chk('차트 글에 혈관 한 줄',len(t['neov'])==1 and t['neov'][0].startswith("- Corneal neovascularization OS: + (deep, 2-3, 12 o'clock, reaching ~") and t['ulcer'][0].startswith('- Corneal ulcer OS: +'),t)
        await pg.evaluate("document.querySelector('[data-act=eyundo][data-s=a]').click()");await pg.wait_for_timeout(200);chk('혈관 도구에서 한 획 취소는 혈관만',len(await pg.evaluate("eyVP(find('checkup','e1').pe.eyv_a)"))==2 and len(await cir())==3)
        await pg.evaluate("eyPopClose()");await drag('b',[(14,50),(30,50)]);v=await pe();t=await pg.inner_text('#eyp');chk('혈관만 그린 눈은 궤양이 안 켜지고 병변 칸도 안 보임',v.get('neov_b')=='+' and not v.get('ulcer_b') and v['neoclk_b']=='9시' and '병변 종류' not in t and '혈관 깊이' in t,(v,t))
        # 혈관 섬
        await tool('isl');await drag('b',[(60,60),(69,60)]);v=await pe();V=await pg.evaluate("eyVP(find('checkup','e1').pe.eyv_b)");q=await pg.evaluate("eyCir(eyVP(find('checkup','e1').pe.eyv_b)[1])")
        chk('섬: 끌면 커지고 자리·크기 자동, 가지 값은 그대로',len(V)==2 and near(q['r'],9) and re.match(r'(4|5)시 ~2[2-6]%$',v.get('neois_b','')) and v['neoclk_b']=='9시' and not v.get('ulcer_b'),(v,q))
        await drag('b',[(60,60),(50,52)]);v=await pe();chk('섬 안쪽을 끌면 옮겨지고 중심으로 적힘',v['neois_b'].startswith('중심 ~') and v['neoclk_b']=='9시',v)
        await pg.click('#eyp [data-act=eyrz][data-k=v][data-v="1.5"]');await pg.wait_for_timeout(200);q2=await pg.evaluate("eyCir(eyVP(find('checkup','e1').pe.eyv_b)[1])");chk('섬도 크게 단추',near(q2['r'],q['r']+1.5,.3),q2)
        t=await pg.evaluate("lnGroups({t:'Eye',s:['OS','OD']},find('checkup','e1')).at.neov");chk('차트 글에 섬',any("island: central ~" in x and "% of corneal diameter" in x and "9 o'clock" in x for x in t),t)
        await pg.evaluate("document.querySelector('.eytl').scrollIntoView({block:'center'})");await pg.wait_for_timeout(300);await pg.screenshot(path='/tmp/eyeisl.png')
        svg=await pg.evaluate("(()=>{let o='';const f=svgOut;svgOut=s=>{o=s};eyePng(find('checkup','e1'),false);svgOut=f;return o})()");chk('눈 그림 저장에도 동그라미·혈관·글이 들어감','<circle fill="rgba(47' in svg and '<polyline' in svg and '신생혈관 있음 · 9시' in svg,svg[:200])
        await pg.click('#eyp [data-act=eycancel]');await pg.wait_for_timeout(200);v=await pe();chk('취소하면 혈관도 되돌아감',not any(k.endswith('_b') and v[k] for k in v),v)
        for _ in range(2): await pg.evaluate("document.querySelector('[data-act=eyclr][data-s=a]').click()")
        v=await pe();chk('지우기는 혈관까지',not any(k.endswith('_a') and v[k] for k in v),v)
        await boot();chk('고른 도구를 이 기기가 기억',await pg.evaluate("eyTool()")=='isl')
        # 말로 쓰기
        q=lambda x:pg.evaluate("x=>{const r=vwParseEye(x);return[r.items.map(i=>i.k+'='+i.v).sort(),r.warn]}",x)
        r=await q('왼눈 신생혈관 심층 2시');chk('말로: 신생혈관 심층 2시',r[0]==['neoclk_a=2시','neodp_a=deep','neov_a=+'],r)
        r=await q('왼눈 신생혈관 표층, 궤양 표층 3시');chk('말로: 궤양 칸과 안 섞임',r[0]==['neodp_a=superficial','neov_a=+','ulcclk_a=3시','ulcdp_a=superficial','ulcer_a=+'],r)
        r=await q('오른눈 신생혈관 없음');chk('말로: 없음',r[0]==['neov_b=-'],r)
        await pg.set_viewport_size({'width':390,'height':844});await pg.evaluate("render()");await pg.wait_for_timeout(300);chk('폰에서도 도구 단추가 안 넘침',await pg.evaluate("[...document.querySelectorAll('.eytl button')].every(x=>{const r=x.getBoundingClientRect();return r.height>=44&&r.right<=innerWidth})"))
        print('errors',errs,'bad',len(bad));await b.close();sys.exit(1 if bad or errs else 0)
asyncio.run(main())
