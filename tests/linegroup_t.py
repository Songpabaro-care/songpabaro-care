# 📋 차트 글: 병변 하나 = 한 줄 (눈 궤양·구강 종괴·같은 치아 소견·복부/유선 겹침·피부 종괴 번호) — `python3 -m http.server 8123` 후 실행
import asyncio,re,sys,json
src=open('tests/ckrep_t.py',encoding='utf-8').read().split('async def main(')[0];exec(src)
PE={"ulcer_a":"+","ulcloc_a":"central","ulcclk_a":"6","ulcpc_a":"20","ulcsz_a":"3","ulcdp_a":"superficial","ulcer_b":"+","ulcloc_b":"paracentral","ulcsz_b":"2",
 "mam":"nodule / mass","mam_m":"LM4, 1.2 x 1.0 cm, firm, mobile","mamloc":"LM4 1.2cm, RM3 0.5cm","abd":"mass","abdm":"cranial, 3cm",
 "smass":"메모; #1 L flank, 2 x 1 cm, firm; #2 R thigh, 1 cm",
 "oms":{"a":{"n":208,"s":"b","w":"1.2","h":"0.8","d":["pedunculated","ulcerated"]},"b":{"n":308,"n2":309,"s":"l","w":"0.5","h":"0.5","d":["suspected melanoma"]}},
 "omloc":"208 outer side, 308-309 interdental inner side","omass":"#1 1.2 x 0.8 cm, #2 0.5 x 0.5 cm","omdesc":"pedunculated, ulcerated, suspected melanoma",
 "tfx":"108, 208","tmob":"208","ppk":"208, 309"}
async def main():
    bad=[]
    def check(n,c):
        print(("PASS " if c else "FAIL ")+n)
        if not c: bad.append(n)
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"0012345","species":"dog","sex":"F","pe":PE},
        "c2":{"id":"c2","name":"나비","chartNo":"0012346","species":"dog","sex":"F","pe":{"omloc":"208 outer side","omass":"직접 쓴 크기","omdesc":"firm","oms":PE["oms"],"ulcer_a":"-","ulcer_b":"-","abd":"mass","mam":"nodule / mass"}}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context()).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(1200)
        cb=lambda t,id:pg.evaluate("([t,id])=>catBlock(OSC.find(c=>c.t===t),find('checkup',id),[])",[t,id])
        e=await cb('Eye','c1')
        check('eye: one line per eye',e.count('\n')==2 and 'Corneal ulcer OS: + (central, 6 o\'clock, 20% of cornea, 3 mm, superficial)' in e and 'Corneal ulcer OD: + (paracentral, 2 mm)' in e)
        d=await cb('Dent','c1')
        check('oral mass: one line per mass',"Oral mass #1: 208 outer side, 1.2 x 0.8 cm, pedunculated, ulcerated" in d and "Oral mass #2: 308-309 interdental inner side, 0.5 x 0.5 cm, suspected melanoma" in d and 'description' not in d)
        check('tooth 208 on one line, single-finding teeth keep finding lines','- Tooth 208: fracture, mobility, periodontal pocket / attachment loss' in d and 'Tooth fx · tooth #: 108' in d and 'attachment loss · tooth #: 309' in d)
        a=await cb('Abd/UG','c1')
        check('abd/mammary: no duplicate lines',a.count('\n')==2 and 'mass (cranial, 3cm)' in a and 'LM4, 1.2 x 1.0 cm, firm, mobile; LM4 1.2cm, RM3 0.5cm' in a)
        s=await cb('Skin/LN','c1')
        check('skin mass numbered lines','- Skin mass / lump: 메모' in s and '- Skin mass #1: L flank, 2 x 1 cm, firm' in s and '- Skin mass #2: R thigh, 1 cm' in s)
        d2=await cb('Dent','c2')
        check('hand-edited oral mass falls back to old 3 lines','Oral mass · size: 직접 쓴 크기' in d2 and 'Oral mass · description: firm' in d2)
        check('no ulcer detail keeps old format',"Corneal ulcer: OS - / OD -" in await cb('Eye','c2'))
        check('blank mass template kept when no location', 'mass (location: ___, size: ___ x ___ cm)' in await cb('Abd/UG','c2'))
        check('no page errors',not errs)
        await b.close()
    print('errors',errs); sys.exit(1 if bad else 0)
asyncio.run(main())
