# 🧾 수납완료 차트를 열어도 카드가 사라지지 않는지: 차트 읽기(lis/sb-lis.ps1 Opd-*)는 표시만, 앱에서 사람이 정리 · 가짜 이름만 씀
# 실행: python3 -m http.server 8123 후 저장소 폴더에서 python3 tests/paid_t.py (pwsh 없으면 차트 읽기 부분은 건너뜀)
import json,re,asyncio,time,os,shutil,subprocess
from playwright.async_api import async_playwright
good=True
def ok(n,c,i=''):
    global good
    print(('PASS ' if c else 'FAIL ')+n+('' if c else f' · {i}'));good=good and bool(c)
PS=r"""
$ErrorActionPreference='Stop'
$ast=[Management.Automation.Language.Parser]::ParseFile("$PWD/lis/sb-lis.ps1",[ref]$null,[ref]$null)
foreach($n in 'Recent','Fill-Missing','Opd-Register','Opd-Cat','Opd-Out'){$f=$ast.Find({param($a)$a -is [Management.Automation.Language.FunctionDefinitionAst] -and $a.Name -eq $n},$true);Invoke-Expression $f.Extent.Text}
$ROOM='r';$script:DONE=@{};$script:CI=@{};$script:W=@();$script:X=$null
function NowMs{[DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()}
function Log($m){}
function Find-Card($no,[int]$a=0){$script:X}
function Fb($m,$p,$b){$script:W+=[pscustomobject]@{m=$m;p=$p;b=$b}}
function T($name,$card,$fn,$st){$script:DONE=@{};$script:W=@();$script:X=if($card){$card|ConvertFrom-Json}else{$null};& $fn ([pscustomobject]@{no='7';st=$st;name='초코'}) | Out-Null;[ordered]@{n=$name;w=@($script:W)}}
$now=NowMs
$o=@(
 (T 'out' '{"id":"c","category":"외래","chartNo":"7","name":"초코"}' 'Opd-Out' '수납완료')
 (T 'again' "{`"id`":`"c`",`"category`":`"외래`",`"paid`":{`"st`":`"수납완료`",`"t`":$now}}" 'Opd-Out' '수납완료')
 (T 'ok' "{`"id`":`"c`",`"category`":`"외래`",`"paid`":{`"ok`":$($now-60000)}}" 'Opd-Out' '귀가')
 (T 'okold' "{`"id`":`"c`",`"category`":`"외래`",`"paid`":{`"ok`":$($now-14400000)}}" 'Opd-Out' '귀가')
 (T 'hotel' '{"id":"c","category":"호텔"}' 'Opd-Out' '수납완료')
 (T 'none' '' 'Opd-Out' '수납완료')
 (T 're' "{`"id`":`"c`",`"category`":`"외래`",`"name`":`"초코`",`"paid`":{`"st`":`"수납완료`",`"t`":$now}}" 'Opd-Register' '접수')
 (T 'cu' '{"id":"c","category":"외래","name":"초코"}' { param($g) $g | Add-Member cust '4321'; Opd-Register $g } '접수')
 (T 'cusame' '{"id":"c","category":"외래","name":"초코","cust":"4321"}' { param($g) $g | Add-Member cust '4321'; Opd-Register $g } '접수')
 (T 'cunew' '' { param($g) $g | Add-Member cust '4321'; Opd-Register $g } '접수')
 (T 'cat' '{"id":"c","category":"외래","name":"초코"}' { param($g) Opd-Cat $g '호텔' } '호텔')
)
ConvertTo-Json $o -Depth 8 -Compress
"""
def lis():
    pw='/tmp/pwsh7/pwsh' if os.path.exists('/tmp/pwsh7/pwsh') else shutil.which('pwsh')
    if not pw: print('SKIP pwsh 없음 · 차트 읽기 부분');return
    r=subprocess.run([pw,'-NoProfile','-NonInteractive','-Command',PS],capture_output=True,text=True,env=dict(os.environ,DOTNET_SYSTEM_GLOBALIZATION_INVARIANT='1'))
    try: D={x['n']:x['w'] for x in json.loads(r.stdout.strip().splitlines()[-1])}
    except Exception: ok('차트 읽기 시험이 돌아감',False,(r.stdout+r.stderr)[-600:]);return
    o=D['out'];ok('수납완료 차트를 열면 표시만 하고 카드는 안 옮김',len(o)==1 and o[0]['m']=='Patch' and o[0]['p'].endswith('care_patients/c') and list(o[0]['b'])==['paid'] and o[0]['b']['paid']['st']=='수납완료',o)
    ok('어느 경우에도 카드를 지우거나 퇴원 명단에 쓰지 않음',not any(w['m']=='Delete' or 'discharged' in w['p'] for v in D.values() for w in v),D)
    ok('이미 표시된 카드는 다시 안 씀',D['again']==[]);ok('[아직 진료 중]을 누른 지 3시간 안이면 다시 안 물음',D['ok']==[],D['ok']);ok('3시간이 지나면 다시 표시',len(D['okold'])==1)
    ok('호텔 카드·없는 카드는 안 건드림',D['hotel']==[] and D['none']==[])
    ok('다시 접수하면 표시를 지움',[w['b'] for w in D['re']]==[{'paid':None}],D['re']);ok('호텔로 바뀌면 표시도 지움',D['cat'][0]['b'].get('category')=='호텔' and D['cat'][0]['b'].get('paid',1) is None,D['cat'])
    ok('차트를 열면 고객번호를 카드에 적음 · 같으면 다시 안 씀',[w['b'] for w in D['cu']]==[{'cust':'4321'}] and D['cusame']==[],[D['cu'],D['cusame']]);ok('새 카드에도 고객번호 숫자만',D['cunew'][0]['m']=='Put' and D['cunew'][0]['b'].get('cust')=='4321' and D['cunew'][0]['b'].get('owner')=='',D['cunew'])
NOW=int(time.time()*1000)
def card(i,name,no,cat='외래',**k): return {"id":i,"name":name,"species":"dog","chartNo":no,"category":cat,"adm":time.strftime('%Y-%m-%d'),"auto":"intovet",**k}
P={"st":"수납완료","t":NOW-600000}
C={"a":card("a","초코","801",paid=P),"b":card("b","나비","802",paid=P),"c":card("c","구름","803",paid=P,tasks=[{"id":"t1","text":"수액","times":["09:00"],"done":{}}]),"d":card("d","까미","804"),"e":card("e","보리","805",cat="호텔",paid=P)}
DB={"admins":{"U1":True},"devices":{"U1":{"name":"원장 PC","ok":True}}}
def node(ks,make=False):
    o=DB
    for k in ks:
        if not isinstance(o,dict): return None
        if k not in o:
            if not make: return None
            o[k]={}
        o=o[k]
    return o
def put(path,v,patch=False):
    ks=[x for x in path.split('/') if x]
    if patch:
        for k,x in v.items(): put(path+'/'+k,x)
        return
    o=node(ks[:-1],True)
    if v is None:o.pop(ks[-1],None)
    else:o[ks[-1]]=v
async def handle(route):
    r=route.request;u=r.url
    if 'accounts:signUp' in u: return await route.fulfill(json={"localId":"U1","idToken":"T","refreshToken":"R","expiresIn":"3600"})
    if 'securetoken' in u: return await route.fulfill(json={"user_id":"U1","id_token":"T","refresh_token":"R","expires_in":"3600"})
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if not m: return await route.abort()
    p=m.group(1);ks=[x for x in p.split('/') if x]
    if r.method=='GET':
        d=node(ks)
        if r.headers.get('accept')=='text/event-stream': return await route.fulfill(status=200,headers={"Content-Type":"text/event-stream"},body="event: put\ndata: "+json.dumps({"path":"/","data":d})+"\n\n")
        return await route.fulfill(json=d)
    v=json.loads(r.post_data) if r.post_data else None
    if r.method=='DELETE': put(p,None)
    else: put(p,v,r.method=='PATCH')
    await route.fulfill(json=v)
async def main():
    lis()
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');cx=await b.new_context(viewport={"width":1180,"height":900},service_workers='block');pg=await cx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await cx.route(lambda u:'localhost' not in u,handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');room=await pg.evaluate('S.code');put(f'/rooms/{room}/care_patients',json.loads(json.dumps(C)));await pg.reload(wait_until='domcontentloaded');await pg.wait_for_function("S.p.care&&S.p.care.length===5",timeout=15000);await pg.wait_for_timeout(1000)
        R=lambda k:node(['rooms',room]+k.split('/'))
        ids=lambda:pg.evaluate("S.p.care.map(p=>p.id).sort().join('')")
        await pg.evaluate("setRoom('care')");await pg.wait_for_timeout(300)
        ok('수납 끝난 외래만 셈 (호텔 카드는 뺌)','수납 끝난 외래 3' in await pg.locator('#dash').inner_text(),await pg.locator('#dash').inner_text())
        await pg.click('#dash [data-act=pdopen]');await pg.wait_for_timeout(300);await pg.screenshot(path='/tmp/paid_list.png');t=await pg.locator('#wpS').inner_text()
        ok('처치가 걸린 카드는 체크가 빠져 있고 까닭이 보임',await pg.locator('[data-pdk=c]').is_checked() is False and await pg.locator('[data-pdk=a]').is_checked() and '처치 1개가 걸려' in t,t)
        await pg.click('#wpS [data-act=pdx][data-id=b][data-v="호텔"]');await pg.wait_for_timeout(500)
        ok('호텔을 누르면 호텔로 바뀌고 목록에서 빠짐',await pg.evaluate("(()=>{const p=S.p.care.find(x=>x.id==='b');return p.category==='호텔'&&p.catBy==='manual'&&!p.paid})()") and await pg.locator('[data-pdk=b]').count()==0)
        await pg.click('#wpS [data-act=pdall]');await pg.wait_for_timeout(900)
        ok('체크한 아이만 퇴원 명단으로',await ids()=='bcde' and [d for d in (R('discharged_patients') or {})]==['a'],R('discharged_patients'))
        ok('서버에도 그대로 저장됨 (표시 지움 포함)',set(R('care_patients'))==set('bcde') and 'paid' not in R('care_patients')['b'],R('care_patients'))
        await pg.evaluate("restore('a')");await pg.wait_for_timeout(900)
        ok('복원하면 표시 없이 돌아옴',await pg.evaluate("(()=>{const p=S.p.care.find(x=>x.name==='초코');return !!p&&!p.paid&&!p.dischargedTs})()"))
        await pg.evaluate("pdAct('c','ing')");await pg.wait_for_timeout(600)
        ok('[아직 진료 중]은 카드를 그대로 두고 표시만 거둠',not await pg.evaluate("pdL().length") and R('care_patients/c/paid/ok') and await pg.locator('#dash [data-act=pdopen]').count()==0)
        ok('표시가 없는 카드는 그대로',R('care_patients/d')=={**C['d']} or R('care_patients/d')['category']=='외래')
        await pg.evaluate("(()=>{const p=S.p.care.find(x=>x.id==='d');p.paid={st:'귀가',t:Date.now()};S.sel.care='d';render()})()");await pg.wait_for_timeout(300)
        ok('카드를 열면 안내와 버튼이 보임',await pg.locator('[data-act=pdx][data-id=d]').count()==4)
        await pg.screenshot(path='/tmp/paid_card.png')
        ok('errors []',not errs,errs);print('errors',errs);await b.close()
    raise SystemExit(0 if good else 1)
asyncio.run(main())
