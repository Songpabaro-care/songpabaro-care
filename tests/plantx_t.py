# 📖 인투벳 처치(TX) 이름표로 Plan 읽기: 실제 검사 이름(환자 정보·값 없음)이 맞는 의뢰로 가는지, 깨진 글자는 비슷한 이름이 하나뿐일 때만 고르고 엉뚱한 검사는 안 고르는지
# 저장소 폴더에서 `python3 -m http.server 8123` 후 실행
import asyncio,re,sys
src=open('tests/ivxls_t.py',encoding='utf-8').read().split("\nOWN='홍길동가짜'")[0];exec(src)
ok=True
def check(n,c,x=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+('' if c else ' → '+str(x)[:900]),flush=True)
    if not c: ok=False
WANT={'검사-귀-도말(염색현미경)':'피부·귀 도말','검사-도말검사(현미경)':'피부·귀 도말','검사-세침흡입검사(FNA)':'FNA 세포검사','검사-실험실-FNA cytology-KVL':'FNA 세포검사','검사-수혈-혈액형검사':'혈액형','검사-안과-안압/염색 검사':'안압+형광 염색','검사-X-ray-단순방사선-복부(3컷)':'복부 방사선','검사-안과-안압검사':'안압','처치-레이저':'레이저','검사-혈액-SDMA':'SDMA',
 '검사-초음파-방광':'방광 초음파','검사-초음파-복부':'복부 초음파','검사-초음파-심장':'심장 초음파','검사-분변검사':'분변검사',
 # 고르면 안 되는 것
 '검사-X-ray-단순방사선-컷당':'','수술-외과-종괴(종양)제거-레이저':'','검사-실험실-Renal Profile(CBC+renal pannel+UA+UPC+cystatin B)- IDEXX':'','검사-일반신체검사':'','검사-혈액-채혈':'','검사-혈액-도말검사(현미경)':'','검사-초음파-일반':'','검사-초음파-안구':'','검사-현미경-피부소파검사(skin scraping,taping)':'','검사-혈액(기타)-심장사상충 자충검사':'','검사-수혈-헐역형검사':''}
GOOD={'검사-초음파-밤광':'방광 초음파','검사-분번검사':'분변검사','검사-수혈-헐액형검사':'혈액형','검사-세친흡인검사(FN4)':'FNA 세포검사'}
JS='''()=>{const C={"혈":"헐털일","액":"역맥엑","검":"겁감","사":"시샤","압":"암업","염":"영엽","초":"조","음":"응","키":"기","트":"드","형":"헝","눈":"는","물":"믈","량":"랑","호":"흐","르":"로","갑":"감","선":"산","도":"노","말":"발","요":"묘","스":"소","비":"버","중":"종","심":"십","장":"잠","췌":"훼","흉":"흄","복":"북","실":"싣","험":"럼","침":"짐","측":"촉","정":"성","전":"진","레":"래","이":"어","A":"4","S":"5","D":"O","I":"l","T":"7","B":"8","C":"G","P":"F","-":"—"};
 let sd=11;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647,one=n=>planParse({rows:[{c:[{x:10,t:n},{x:300,t:'1'}]}],qx:300},null);let near=0,n=0;const bad=[];
 PLNAMES.forEach(m=>{const g=one(m);for(let e=1;e<4;e++)for(let q=0;q<12;q++){const a=[...m];for(let z=0,k=0;z<e&&k<40;k++){const i=Math.floor(rnd()*a.length),c=C[a[i]];if(c){a[i]=c[Math.floor(rnd()*c.length)];z++}}const r=one(a.join(''));n++;if(r.raw.some(x=>x[4])){near++;const w=[...r.tests].filter(x=>!g.tests.has(x));if(w.length)bad.push(m+' → '+a.join('')+' = '+w)}}});return{n,near,bad}}'''
async def main():
    DB.clear();DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"간호폰","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{"p1":{"id":"p1","name":"초코","chartNo":"00700","species":"dog","category":"외래","logs":[]}}}}});errs=[]
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=await b.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_function("typeof OKD!=='undefined'&&OKD&&S.p.care.length",timeout=20000)
        run=lambda N:pg.evaluate("N=>Object.fromEntries(N.map(n=>[n,[...planParse({rows:[{c:[{x:10,t:n},{x:300,t:'1'}]}],qx:300},null).tests].join('+')]))",N)
        r=await run(list(WANT));check('인투벳 이름이 맞는 의뢰로 가고, 아닌 것은 안 골라요',r==WANT,{k:(v,WANT[k]) for k,v in r.items() if v!=WANT[k]})
        r=await run(list(GOOD));check('깨진 글자도 이름표로 맞춰요',r==GOOD,r)
        r=await run(['검사-실험실-5DN4','검사-알수없는새검사','검사-키트-ㅁㅁ']);check('처음 보는 이름은 짐작하지 않아요',r['검사-알수없는새검사']=='' and r['검사-키트-ㅁㅁ']=='',r)
        g=await pg.evaluate(JS);check('글자를 일부러 깨뜨려도 이름표가 엉뚱한 검사를 고르지 않아요',g['near']>50 and not g['bad'],g)
        await pg.evaluate("qomOpen(null);Q.sel=new Set(['방광 초음파','분변검사']);qomRender()")
        c=await pg.evaluate("[...document.querySelectorAll('#qom .qsel')].map(x=>x.textContent.trim())");check('의뢰 창에 방광 초음파·분변검사 칸이 있고 골라져 보여요',any('방광 초음파' in x for x in c) and any(x.startswith('분변검사') or x=='검사' for x in c),c)
        d=await pg.evaluate("[tDept('방광 초음파'),tDept('분변검사'),qCompress(new Set(['방광 초음파','분변검사'])).sort().join()]");check('방광 초음파는 영상실, 분변검사는 검사실로 가요',d==['img','lab','방광 초음파,분변검사'],d)
        h=await pg.evaluate("plmRow(['혈액형','x',0,0,1],0)+plmRow(['CBC','x'],1)");check('비슷해서 맞춘 줄은 확인하라고 보여요',h.count('비슷한 이름으로 맞춤 · 확인')==1,h)
        await b.close()
    check('화면 오류 없음',not errs,errs);print('errors',errs);print('ALL OK' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
asyncio.run(main())
