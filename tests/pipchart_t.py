import asyncio,re,json,time
src=open('/home/claude/songpabaro-care/tests/lis_t.py',encoding='utf-8').read()
exec(src[:src.index('async def main():')])
from playwright.async_api import async_playwright
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"1진료실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"푸스","species":"cat","category":"외래","chartNo":"8985","logs":[]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1300,'height':900});await ctx.grant_permissions(['clipboard-read','clipboard-write'])
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/songpabaro-care/index.html?screen=clinic',wait_until='domcontentloaded');await pg.wait_for_timeout(2200)
        r=await pg.evaluate("""async()=>{
          const fr=document.createElement('iframe');document.body.appendChild(fr);const d=fr.contentDocument;d.head.innerHTML='<style>'+[...document.querySelectorAll('style')].map(s=>s.textContent).join('')+'</style>';
          let clip='',restored=null;d.hasFocus=()=>true;document.hasFocus=()=>false;
          FC.pip={document:d,navigator:{clipboard:{readText:async()=>clip,writeText:async v=>{restored=v}}},close(){}};

          qls('chartMode2','copy');/* '보드만' 방식: 복사하지 않고 보드를 열고 🏠로 가라고 알려 줌 ('바로 복사'는 ivlogin_t) */
          const go=chartGo();await new Promise(r=>setTimeout(r,300));
          const first=(d.getElementById('toast')||{}).textContent;
          clip='SBPLAN:'+JSON.stringify({v:1,t:Date.now(),pet:'푸스',nums:['8985']});
          await go;await new Promise(r=>setTimeout(r,300));
          return {first,last:(d.getElementById('toast')||{}).textContent,main:document.getElementById('toast').textContent,chartPid:S.chartPid,restored}}""")
        print(json.dumps(r,ensure_ascii=False))
        if r['chartPid']!='h1' or '읽는 중' not in (r['first'] or '') or '🏠' not in (r['last'] or ''):errs.append('fail')
        await b.close();print('errors',errs)
asyncio.run(main())
