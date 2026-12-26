# 📄 보호자 검진 안내문 · PNG 데이터 내장 · 서버 PC 보관(ckq) · 지난 검진 비교 테스트 (가짜 Firebase)
import json,re,asyncio,time,random,string,sys
from playwright.async_api import async_playwright
DB={};LOG=[];ARCH={'mode':'ok'};REQ=[];BADK=[]
def get(path):
    o=DB
    for k in [x for x in path.split('/') if x]:
        if not isinstance(o,dict) or k not in o: return None
        o=o[k]
    return o
def setp(path,v,patch=False):
    ks=[x for x in path.split('/') if x];o=DB
    for k in ks[:-1]: o=o.setdefault(k,{})
    if v is None: o.pop(ks[-1],None)
    elif patch:
        d=o.setdefault(ks[-1],{})
        for kk,vv in v.items():
            sub=[x for x in kk.split('/') if x];t=d
            for s in sub[:-1]: t=t.setdefault(s,{})
            if vv is None: t.pop(sub[-1],None)
            else: t[sub[-1]]=vv
    else: o[ks[-1]]=v
async def handle(route):
    r=route.request;u=r.url
    if 'accounts:signUp' in u: return await route.fulfill(json={"localId":"UIDtest99ZZ","idToken":"T","refreshToken":"R","expiresIn":"3600"})
    if 'securetoken' in u: return await route.fulfill(json={"user_id":"UIDtest99ZZ","id_token":"T","refresh_token":"R","expires_in":"3600"})
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if not m: return await route.abort()
    from urllib.parse import unquote
    path=unquote(m.group(1));LOG.append(r.method+' '+path)
    if path.startswith('/labx/') and ARCH['mode']=='deny':
        return await route.fulfill(status=401,json={"error":"Permission denied"})
    if r.method=='GET':
        if r.headers.get('accept')=='text/event-stream':
            return await route.fulfill(status=200,headers={"Content-Type":"text/event-stream"},body="event: put\ndata: "+json.dumps({"path":"/","data":get(path)})+"\n\n")
        return await route.fulfill(status=200,headers={"Content-Type":"application/json"},body=json.dumps(get(path)))
    body=r.post_data
    def badk(o):
        if isinstance(o,dict):
            return any((k!='.sv' and re.search(r'[.$#\[\]/]',k)) or badk(v) for k,v in o.items())
        if isinstance(o,list): return any(badk(v) for v in o)
        return False
    if r.method in ('PUT','PATCH','POST') and body:
        try: jb=json.loads(body)
        except Exception: jb=None
        if r.method=='PATCH' and isinstance(jb,dict): jb={k.replace('/','_'):v for k,v in jb.items()}
        if badk(jb): BADK.append(path);return await route.fulfill(status=400,json={"error":"Invalid key"})
    mm=re.match(r'/rooms/songpa-baro-care/labreq/(\w+)$',path)
    if mm and r.method=='PUT' and ARCH['mode']=='ok':
        no=mm.group(1);REQ.append(json.loads(body))
        setp('/labx/songpa-baro-care/'+no,{"t":1,"n":0,"ck":{"2025-06-10":{"wt":5.1,"bcs":6,"crea":1.1,"sdma":12,"bun":20,"alt":60},"2026-01-05":{"wt":5.4,"bcs":7,"crea":1.3,"sdma":15,"bun":24,"alt":95}}})
        return await route.fulfill(json={})
    if r.method=='POST':
        key='-N'+''.join(random.choice(string.ascii_letters) for _ in range(10));setp(path+'/'+key,json.loads(body));return await route.fulfill(json={'name':key})
    v=json.loads(body) if body else None
    setp(path,v if r.method!='DELETE' else None,patch=r.method=='PATCH')
    return await route.fulfill(json=v)

async def main():
    now=int(time.time()*1000)
    pe={"wt":"5.8","bcs":"7/9","mcs":"NRF","ment":"BAR","mm":"pink","crt":"<1.5sec","mur":"Grade II/VI","lung":"Clear","bp":"165",
        "crea":"1.6","bun":"31","sdma":"19","alt":"130","alp":"210","alb":"3.1","tp":"6.6","sg":"1.018","crys":"Struvite",
        "calc":"2","tfx":"104 204","miss":"306","mpl_a":"G2","mpl_b":"-","lame":"1/5","menace_a":"+","menace_b":"+"}
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"0012345","species":"dog","breed":"말티즈","sex":"M","neu":True,"birth":"2016-03-01","pe":pe,
         "soap":{"s":"","o":"","a":"CKD IRIS Stage 2, Hepatopathy r/o (elevated liver enzymes), MPL Grade 2","p":"SDMA & Urinalysis, Weight management plan, Recheck in 3 months"}}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n);ok=ok and c
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1280,'height':1000});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("ckPre=()=>{};setRoom('checkup')");await pg.wait_for_timeout(1500)
        await pg.evaluate("S.sel.checkup='c1';render()");await pg.wait_for_timeout(400)
        bar=await pg.evaluate("(document.querySelector('.ckrep')||{}).innerText||''");print('bar:',bar.replace('\n',' | '))
        check('report bar with progress', '안내문' in bar and '체중' in bar)
        check('bar all done', await pg.evaluate("!!document.querySelector('.ckrep.ok')"))
        await pg.evaluate("ckRepOpen('c1')");await pg.wait_for_timeout(9000)
        st=await pg.evaluate("(document.getElementById('ckrSt')||{}).textContent");print('status:',st)
        check('history loaded from archive', '2회' in (st or ''))
        check('request asked for ck', bool(REQ) and REQ[-1].get('ck')==1)
        h=await pg.evaluate("S.ckr.c.height");print('height',h);check('canvas tall', h>1500)
        # 이미지 저장해서 보기
        import base64
        du=await pg.evaluate("S.ckr.c.toDataURL('image/png')");open('/tmp/ckrep.png','wb').write(base64.b64decode(du.split(',')[1]))
        # PNG 내장 데이터 왕복
        rt=await pg.evaluate("(async()=>{const p=find('checkup','c1');const b=await ckRepBlob(p);return await sbPngData(b)})()")
        check('png carries data', rt and rt.get('no')=='12345' and rt['pe']['crea']=='1.6' and rt['sum']['bcs']==7 and 'CKD IRIS Stage 2' in rt['sum']['dx'])
        check('png ddx', 'Hepatopathy (elevated liver enzymes)' in rt['sum'].get('ddx',''))
        # 복사·저장 → ckq 로 보관 요청
        await pg.evaluate("ckArcPut(find('checkup','c1'))");await pg.wait_for_timeout(500)
        q=(get('/rooms/songpa-baro-care/ckq') or {});print('ckq keys',list(q))
        k=[x for x in q if x.startswith('12345_')]
        check('ckq written', len(k)==1 and q[k[0]]['sum']['sdma']==19)
        # 동물번호 없으면 안 보냄
        await pg.evaluate("(()=>{const p=find('checkup','c1');const o=p.chartNo;p.chartNo='';ckArcPut(p);p.chartNo=o})()");await pg.wait_for_timeout(300)
        check('no key -> no ckq', len(get('/rooms/songpa-baro-care/ckq') or {})==1)
        # 고치기: 빼기·문구·한마디 → 그림에 반영, 원본 SOAP 그대로
        await pg.evaluate("ckRepOpen('c1')");await pg.wait_for_timeout(1500)
        check('edit panel', await pg.evaluate("!!document.querySelector('.cked [data-ckh]')"))
        h0=await pg.evaluate("S.ckr.c.height")
        await pg.evaluate("""(()=>{const q=s=>document.querySelector(s);q('.cked').open=true;
          const cb=[...document.querySelectorAll('[data-ckh]')].find(x=>x.dataset.ckh==='trend');cb.checked=false;cb.dispatchEvent(new Event('change',{bubbles:true}));
          const t=[...document.querySelectorAll('[data-ckt]')].find(x=>x.dataset.ckt.startsWith('a|CKD'));t.value='신장 수치 경계 (재검 필요)';t.dispatchEvent(new Event('input',{bubbles:true}));
          const n=q('[data-ckn]');n.value='3개월 뒤 소변 검사와 함께 다시 볼게요.';n.dispatchEvent(new Event('input',{bubbles:true}))})()""")
        await pg.wait_for_timeout(1500)
        h1=await pg.evaluate("S.ckr.c.height");print('h',h0,h1)
        rp=await pg.evaluate("find('checkup','c1').rep");print(rp)
        check('edits stored', rp['hide'].get('trend')==1 and any('신장 수치 경계' in v for v in rp['txt'].values()) and '3개월' in rp['note'])
        check('soap untouched', 'CKD IRIS Stage 2' in await pg.evaluate("find('checkup','c1').soap.a"))
        check('trend removed -> shorter', h1<h0)
        du=await pg.evaluate("S.ckr.c.toDataURL('image/png')");open('/tmp/ckrep2.png','wb').write(base64.b64decode(du.split(',')[1]))
        # 랩 확장: 소견·제안
        r=await pg.evaluate("""(()=>{const mk=(sp,pe,birth)=>({id:'x',name:'t',species:sp,birth:birth||'2018-01',pe,soap:{a:'',p:''}});
          const d1=mk('dog',{na:'132',k:'6.1',cort:'1.2',hct:'24',plt:'80',wbc:'25',crp:'40',tcho:'420',tg:'300',alp:'800',lip:'400',ca:'13.5',sg:'1.012'});
          const c1=mk('cat',{plt:'60',glu:'220',saa:'30',hct:'30',k:'3.0'});
          const y1=mk('dog',{alp:'300',phos:'7.5',ca:'12.4'},'2026-06');
          return {d:labFind(d1).L,ds:aSugAll(d1).map(x=>x[0]),c:labFind(c1).L,cs:aSugAll(c1).map(x=>x[0]),y:labFind(y1).L,ys:aSugAll(y1).map(x=>x[0])}})()""")
        for k in 'd','ds','c','cs','y','ys': print(k,r[k])
        check('dog addison suggested', 'Suspected hypoadrenocorticism' in r['ds'])
        check('dog anemia/plt/wbc/crp/lip/lipid/cushing', all(x in r['ds'] for x in ['Suspected anemia','Suspected thrombocytopenia','Suspected leukocytosis','Suspected systemic inflammation (elevated CRP/SAA)','Suspected pancreatitis','Suspected hyperlipidemia','Suspected hyperadrenocorticism','Suspected hypercalcemia']))
        check('cat plt 60 not suggested (clumping)', 'Suspected thrombocytopenia' not in r['cs'] and any('뭉쳐' in x for x in r['c']))
        check('cat glu 220 stress wording, no DM', 'Suspected diabetes mellitus' not in r['cs'] and any('스트레스' in x for x in r['c']))
        check('young dog: alp/phos growth, no hypercalcemia sugg', 'Suspected hypercalcemia' not in r['ys'] and any('성장기' in x for x in r['y']))
        check('no auto-A for lab (suggest only)', await pg.evaluate("(()=>{const p=find('checkup','c1');p.pe.hct='20';autoA(p);return !/Anemia/.test(p.soap.a)})()"))
        # LIS 이름 매핑
        check('labKey maps', await pg.evaluate("[labKey('Na'),labKey('K'),labKey('iCa'),labKey('Ca'),labKey('TCHO-P'),labKey('v-LIP'),labKey('HCT'),labKey('CRE-PIII')].join()")=='na,k,ica,ca,tcho,lip,hct,crea')
        m2=await (await b.new_context(viewport={'width':420,'height':900})).new_page();m2.on('pageerror',lambda e:errs.append(str(e)));await m2.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await m2.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await m2.wait_for_timeout(3000)
        await m2.evaluate("ckPre=()=>{};setRoom('checkup')");await m2.wait_for_timeout(1200);await m2.evaluate("S.sel.checkup='c1';render()");await m2.wait_for_timeout(500)
        for k in 'AP':
            el=await m2.query_selector('#sec-%s-c1'%k)
            g=await el.evaluate_handle('e=>e.closest(".grp")');await g.as_element().screenshot(path='/tmp/ap_%s.png'%k)
        await pg.evaluate("(()=>{const p=find('checkup','c1');p.soap.a+=', UTI r/o';p.soap.ax={};p.soap.ax['UTI r/o']='Dx';ckEd(p).hide['f|파행 (1/5) 1.5']=1;save('checkup')})()");await pg.wait_for_timeout(800)
        await pg.evaluate("ckArcPut(find('checkup','c1'))");await pg.wait_for_timeout(600)
        print('bad key rejections',BADK);check('no invalid firebase keys sent', not BADK)
        sv=get('/rooms/songpa-baro-care/checkup_patients') or {};print('saved ax',[x.get('soap',{}).get('ax') for x in (sv.values() if isinstance(sv,dict) else sv) if x])
        check('Dx toggle kept after key fix', await pg.evaluate("axOf(find('checkup','c1').soap,'Suspected UTI')")=='Dx')
        # r/o → suspected: 예전 기록(r/o)이 새 문구로 읽히고, 차트 A)에는 r/o·Suspected 없이 DDx로
        # 저장 직후엔 서버의 옛 글자(r/o)와 합쳐진 값이 잠깐 보이고, 다음 다시 읽기(3초마다)에서 새 문구로 바뀌어요. 그래서 최대 8초 기다렸다가 확인해요
        try: await pg.wait_for_function("!find('checkup','c1').soap.a.includes('r/o')",timeout=8000)
        except Exception: pass
        sa=await pg.evaluate("find('checkup','c1').soap.a");print('soap.a',sa)
        check('old r/o record migrated', 'r/o' not in sa and 'Suspected hepatopathy (elevated liver enzymes)' in sa and 'Suspected UTI' in sa)
        asec=await pg.evaluate("aSec(find('checkup','c1').soap)");print(asec)
        check('chart A: suspected -> DDx, clean name', '[DDx]\n- Hepatopathy (elevated liver enzymes)' in asec and 'r/o' not in asec and 'Suspected' not in asec)
        check('ko for suspected item', await pg.evaluate("koA('Suspected dermatitis / pyoderma')")=='피부염 · 농피증' and await pg.evaluate("koA('Suspected degenerative mitral valve disease (MMVD)')")=='이첨판 폐쇄부전증 의심')
        mp=await pg.evaluate("(()=>{const p={pe:{omdesc:'pigmented, r/o melanoma',xab:'foreign body r/o',note:'free text r/o melanoma'},soap:{a:'Otitis externa r/o, my own r/o note',aAuto:['KCS r/o'],ax:{'IVDD r%2Fo':'Dx'}},rep:{hide:{'a%7CAnemia r%2Fo':1}}};roMig(p);return p})()");print(mp)
        check('roMig pe/soap/ax/rep', mp['pe']['omdesc']=='pigmented, suspected melanoma' and mp['pe']['xab']=='suspected foreign body' and mp['pe']['note']=='free text r/o melanoma' and mp['soap']['a']=='Suspected otitis externa, my own r/o note' and mp['soap']['aAuto']==['Suspected KCS'] and mp['soap']['ax']=={'Suspected IVDD':'Dx'} and list(mp['rep']['hide'])==[await pg.evaluate("fk('a|Suspected anemia')")])
        sk=await pg.evaluate("(()=>{const p={pe:{skm:JSON.stringify([{n:1,t:'m',ro:['r/o lipoma','r/o MCT']}]),smass:'#1 firm · r/o lipoma'}};roMig(p);return p.pe})()");print(sk)
        check('skin map r/o migrated', 'r/o' not in sk['skm'] and 'suspected lipoma' in sk['skm'] and sk['smass']=='#1 firm · suspected lipoma' and await pg.evaluate("SKF.m.flatMap(x=>x[2]).filter(v=>/\\br\\/o\\b/.test(v))")==[])
        check('no r/o option left in exam tabs', await pg.evaluate("OSC.flatMap(c=>c.r).flatMap(r=>r.o||[]).filter(o=>/\\br\\/o\\b/.test(o))")==[])
        await b.close();print('errors',errs);print('ALL OK' if ok and not errs else 'SOME FAILED')
asyncio.run(main())
