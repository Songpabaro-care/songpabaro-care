# 🔄 인투링크 입원·호텔 줄 읽기(확장 offscreen.js): 방 이름을 동물 이름으로 읽지 않는지 · 가짜 이름만 씀
# 실행: 저장소 폴더에서 python3 tests/ilread_t.py (서버 필요 없음)
import asyncio,datetime,shutil,subprocess
from playwright.async_api import async_playwright
R='intolink/ext/';NOW=datetime.datetime(2026,12,28,0,23);d=lambda n:(NOW.date()-datetime.timedelta(n)).isoformat()
ROWS=[('호텔(일반)2','김','나비','Canine',d(1)+' 14:05(0일)','701'),('호텔(일반)5','이','초코','Canine',d(3)+' 14:51(3일)','702'),('고양이호텔장3','최','까미','Feline',d(6)+' 11:06(0일)','704')]
def row(r,kind,num):
    rm,ow,pe,sp,dt,no=r
    nm={'한 줄':f'<p>{ow} / {pe} / {sp}</p>','칸 나눔':f'<p><span>{ow}</span><span class="slash">/</span><span>{pe}</span><span class="slash">/</span><span>{sp}</span></p>','글자 섞임':f'<p>{ow} <span class="slash">/</span> {pe} <span class="slash">/</span> {sp}</p>','감싼 칸 없음':f'<span>{ow}</span><span>{pe}</span><span>{sp}</span>'}[kind]
    a={'칸':f' data-psno="{no}"','코드':f' onclick="goChart(77,{no},10)"','없음':''}[num]
    return f'<div class="wait-inner"{a}><p>{rm}</p><p>{dt}</p>{nm}<p>아무개 담당</p></div>'
page=lambda k,n,opd='':f'<table id="waitListTable">{opd}</table><div id="fixedWaitTab2Tab2"></div><div id="fixedWaitTab2Tab3">'+''.join(row(r,k,n) for r in ROWS)+'</div>'
PETS=[{"psno":"0701","pet":"나비"},{"psno":"702","pet":"초코"},{"psno":"10","pet":"호텔"}]
good=True
def check(n,c,i=''):
    global good
    print(('PASS ' if c else 'FAIL ')+n+(f' · {i}' if not c else ''));good=good and bool(c)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[];g=await b.new_page();g.on('pageerror',lambda e:errs.append(str(e)));await g.clock.set_fixed_time(NOW);await g.goto('about:blank')
        await g.evaluate("window.chrome={runtime:{onMessage:{addListener(){}}}}")
        for f in ('match.js','offscreen.js'): await g.add_script_tag(path=R+f)
        go=lambda h,pets=PETS,learn={}:g.evaluate("async([h,pets,learn])=>{window.fetch=async()=>({status:200,url:'https://x/plus/waitList',redirected:false,text:async()=>h});return collectWait({pets,learn})}",[h,pets,learn])
        for k in ('한 줄','칸 나눔','글자 섞임','감싼 칸 없음'):
            r=await go(page(k,'없음'));check(f'이름을 바로 읽음({k})',[x['pet'] for x in r['unknown']]==['나비','초코'] and [x['room'] for x in r['unknown']]==['호텔(일반)2','호텔(일반)5'],r['unknown']);check(f'날짜가 안 맞는 줄도 진짜 이름으로 지킴({k})',[x['pet'] for x in r['oldInp']]==['까미'] and r['oldInp'][0].get('rec') is True and r['oldInp'][0]['dt']==d(6)[5:],r['oldInp'])
            for n in ('칸','코드'):
                r=await go(page(k,n));check(f'번호도 찾음({k}·{n})',[(x['pet'],x['psno']) for x in r['items']]==[('나비','701'),('초코','702')] and not r['unknown'],r)
        r=await go(page('한 줄','칸').replace(d(6),d(900)));check('오래된 옛 줄은 묻지 않게 이름만 남김',r['oldInp']==[{'kind':'호텔','pet':'까미'}],r['oldInp'])
        r=await go('<div id="fixedWaitTab2Tab3"><div class="wait-inner"><p>호텔(일반)5</p><p>%s 14:51(3일)</p><p>아무개 담당</p></div></div>'%d(3));check('이름을 모르면 방 이름 대신 빈칸',r['unknown'][0]['pet']=='',r['unknown'])
        r=await go(page('한 줄','칸'),[{"psno":"701","pet":"보리"},{"psno":"702","pet":"초코"}]);check('찾은 번호가 다른 이름의 카드면 번호 못 찾음으로',[x['pet'] for x in r['unknown']]==['나비'] and [x['psno'] for x in r['items']]==['702'],r)
        r=await go(page('한 줄','코드'),[{"psno":"10","pet":"호텔"}]);check("이름이 '호텔'인 잘못된 카드의 번호를 다른 아이 번호로 쓰지 않음",not r['items'] and [x['pet'] for x in r['unknown']]==['나비','초코'],r)
        o=lambda pet,dt,no:f'<tr data-psno="{no}"><td>박</td><td>{pet}</td><td>{dt}</td><td></td><td>진료중</td></tr>'
        r=await go(page('한 줄','칸',o('구름',d(1)+' 23:40','800')+o('별이',d(0)+' 00:10','801')+o('옛날',d(9)+' 10:00','802')),PETS);check('어제 접수한 외래는 지킬 줄로 남기고 오늘 것만 읽음',r['oldOpd']==[{'pet':'구름','psno':'800'}] and [x['psno'] for x in r['items'] if x['kind']=='외래']==['801'],r['oldOpd'])
        for t,js,why,deny in (('연결 안 됨',"async()=>{throw new TypeError('Failed to fetch')}",'연결 안 됨',False),('서버 오류',"async()=>({status:503,url:'https://x/',text:async()=>''})",'서버 오류 503',False),('접속 거부',"async()=>({status:403,url:'https://x/',text:async()=>''})",'접속 거부 403',True),('응답 없음',"(u,o)=>new Promise((a,b)=>o.signal.addEventListener('abort',()=>b(new Error('abort'))))",'응답 없음',False)):
            r=await g.evaluate("([js])=>{OPEN_MS=300;window.fetch=eval(js);return collectWait({pets:[]})}",[js]);check(f'인투링크가 안 열리면 까닭을 알림({t})',r['down'] and r['deny']==deny and '안 열려요' in r['err'][0] and why in r['err'][0] and not r['items'],r)
        if shutil.which('node'):   # 자동 테스트는 *_t.py만 돌려서, 카드를 빼는 조건 시험(ilfix_t.js)을 여기서 같이 돌림
            x=subprocess.run(['node','tests/ilfix_t.js'],capture_output=True,text=True);print(x.stdout);check('ilfix_t.js 모두 통과',x.returncode==0,x.stderr[-300:])
        check('errors []',not errs,errs);print('errors',errs);await b.close()
    raise SystemExit(0 if good else 1)
asyncio.run(main())
