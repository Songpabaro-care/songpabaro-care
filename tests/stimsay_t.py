import re,asyncio,json,time
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
async def main():
    t=int(time.time()*1000)
    st={"t":t-4*3600000+4*60000,"by":"x","d":[{"kind":"LDDST","h":4,"at":t+4*60000,"lead":5},{"kind":"LDDST","h":8,"at":t+4*3600000+4*60000,"lead":5}]}
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"서버 PC","ok":True}},"rooms":{"songpa-baro-care":{"orders":{"o1":{"pname":"두부","tests":["LDDST"],"t":t,"stim":st,"parts":{"lab":{"s":"wait"}}}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1280,'height':800})
        await ctx.add_init_script("window.__said=[];Object.defineProperty(window,'speechSynthesis',{value:{speak:u=>window.__said.push(u.text),cancel:()=>{},getVoices:()=>[]},configurable:true});window.SpeechSynthesisUtterance=function(t){this.text=t};localStorage.setItem('snd_ord','1');")
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/repo/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("Q.view='chat';stimSay();stimSay()");await pg.wait_for_timeout(1000)
        print('준비',await pg.evaluate("[!!Q.ords.o1,qSndPlay('ord')]"));print('5분 전',await pg.evaluate("__said"))
        await pg.evaluate("Q.ords.o1.stim.d[0].at=Date.now()-20000;stimSay();stimSay()");await pg.wait_for_timeout(1000)
        print('정각',await pg.evaluate("__said"))
        await pg.evaluate("Q.ords.o1.stim.ok={0:Date.now()};Q.ords.o1.stim.d[0].at=Date.now()-10000;__said=[];STSAY.clear();stimSay()");await pg.wait_for_timeout(800)
        print('채혈함 누른 뒤',await pg.evaluate("__said"))
        await pg.evaluate("localStorage.setItem('snd_ord','0');delete Q.ords.o1.stim.ok;STSAY.clear();__said=[];stimSay()");await pg.wait_for_timeout(800)
        print('오더 소리 끈 기기',await pg.evaluate("__said"))
        print('errors',errs);await b.close()
asyncio.run(main())
