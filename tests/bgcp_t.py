# 혈액가스 수액 판단: 🩺 폐수종·쿠싱 고르면 수액 종류·속도·보충·모니터링에 반영
import re,asyncio,os
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
ROOT=os.path.abspath(os.path.dirname(__file__)+'/..')
CASES=[
 ("기본 대사성 산증",{"bg_ph":"7.25","bg_pc":"30","bc_h":"14","na_m":"146","kc_k":"3.4","bg_cl":"112","bg_dh":"7"},"",["플라즈마라이트","합계 속도"],["폐수종","쿠싱"]),
 ("폐수종",{"bg_ph":"7.48","bg_pc":"28","bc_h":"22","na_m":"148","kc_k":"3.4","bg_cl":"110","bg_dh":"7"},"pe",["0.45% NaCl + 2.5% 덱스트로스","× ½ · 폐수종","폐수종 풀릴 때까지 미루기","호흡성 알칼리증이 흔함","B-line"],["볼루스"]),
 ("폐수종+쇼크",{"bc_h":"20","na_m":"148","kc_k":"4"},"pe,shock",["기본은 주지 않기","2~3 mL/kg"],["15~20 mL/kg"]),
 ("폐수종+저Na",{"bc_h":"20","na_m":"132","kc_k":"4"},"pe",["IV 수액 보류 권장"],[]),
 ("폐수종+저Cl 알칼리증",{"bg_ph":"7.52","bg_pc":"42","bc_h":"30","na_m":"146","kc_k":"3.0","bg_cl":"95"},"pe,vom",["푸로세미드","이뇨제 용량 재검토","0.45% NaCl"],["0.9% 생리식염수 + KCl"]),
 ("쿠싱 애디슨 의심",{"bc_h":"20","na_m":"135","kc_k":"6.2"},"cush",["Na/K 비","애디슨","혈압 재기"],[]),
 ("쿠싱 저K 알칼리증",{"bg_ph":"7.47","bg_pc":"40","bc_h":"27","na_m":"153","kc_k":"3.2","bg_glu":"250"},"cush",["염류코르티코이드","인슐린 저항","혈압"],["Na/K 비"]),
]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[];bad=[]
        pg=await (await b.new_context(viewport={'width':390,'height':844})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file://'+ROOT+'/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        for name,cv,f,want,nowant in CASES:
            r=await pg.evaluate("([cv,f])=>{S.cw=Object.assign(S.cw||{},{bw:'10',sp:'dog',pid:''});S.cv=Object.assign({},cv,{bg_f:f});const c=CALCS.find(c=>c.k==='bgf');return resText('t',c.res())}",[cv,f])
            miss=[w for w in want if w not in r];extra=[w for w in nowant if w in r]
            print('==',name,'OK' if not(miss or extra) else ('MISS',miss,'EXTRA',extra))
            if miss or extra: bad.append(name);print(r)
        for k in ["fluid","kcl","na","bic","ins"]:
            r=await pg.evaluate("(k)=>{S.cw=Object.assign(S.cw||{},{bw:'10',sp:'dog'});S.cv={bg_f:'pe,cush',fl_r:'2',kc_k:'3',na_m:'130',bc_h:'10',in_bg:'300'};return cfxNotes(k)}",k)
            ok=any('폐수종' in str(x) for x in r) and any('쿠싱' in str(x) for x in r) if k not in("bic",) else any('폐수종' in str(x) for x in r)
            print('== notes',k,'OK' if ok else ('BAD',r))
            if not ok: bad.append(k)
        chips=await pg.evaluate("BGF.map(x=>x[1]).join(',')");print('chips',chips)
        print('bad',bad);print('errors',errs);await b.close()
asyncio.run(main())
