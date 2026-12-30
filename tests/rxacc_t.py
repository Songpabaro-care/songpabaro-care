# 💊 처방 스캐너 정확도·입원 처치표 연동: 함량·총량 두 번째 읽기(가짜 글자 인식기) · 약 줄 못 읽음 세기 · 보조제 · 하루 총량/마리당/2단계 상한 판정 틀 · 입원 카드에만 경구약 넣기(호텔·접은 카드 제외, 외래는 입원비 체크 때만, 같은 약은 고침) · 퇴원 안내문 약 이름이 깨끗한지
import json,re,asyncio,os,sys,time
sys.argv=[sys.argv[0]]
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'rxscan_t.py'),encoding='utf-8').read().split('\nasync def main():')[0]
exec(src)
now=int(time.time()*1000)
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
     "a1":{"id":"a1","name":"초코","chartNo":"1","species":"dog","bw":"2.75","category":"입원","logs":[],"tasks":[]},
     "a2":{"id":"a2","name":"퇴원한애","chartNo":"2","species":"dog","bw":"5","category":"입원","out":True,"logs":[],"tasks":[]},
     "h1":{"id":"h1","name":"호텔애","chartNo":"3","species":"dog","bw":"5","category":"호텔","logs":[],"tasks":[]},
     "o1":{"id":"o1","name":"외래애","chartNo":"4","species":"cat","bw":"4","category":"외래","logs":[],"tasks":[]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=(__import__('glob').glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0],args=['--no-sandbox']);errs=[]
        ctx=await b.new_context(viewport={"width":1280,"height":760});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://(?!cdn\.jsdelivr)'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        # ---- 1) 두 번째 읽기 (가짜 글자 인식기: 읽는 순서 = 함량 → 용량 → 총량)
        r=await pg.evaluate("""async()=>{
          const W=(t,ws)=>({t,b:{x0:0,x1:1013,y0:5,y1:25},w:ws.map(([x,a,c])=>({text:x,bbox:{x0:a,x1:c,y0:5,y1:25}}))});
          const l1=W('Torsemide 25mg mg/kg 018 118 3 2 6 PO 0 0',[['Torsemide',17,87],['25mg',92,132],['mg/kg',435,478],['018',508,535],['118',572,606],['3',633,639],['2',674,682],['6',706,714],['PO',732,752]]);
          const l2=W('Amlodipine 5mg mg/kg 02 066 3 2 6 PO 0 0',[['Amlodipine',17,87],['5mg',92,112],['mg/kg',435,478],['02',508,525],['066',572,606],['3',633,639],['2',674,682],['6',706,714],['PO',732,752]]);
          const outs=['2.5mg','0.18','1.188', '5.5mg','0.2','12.66'];let i=0;
          const w={setParameters:async()=>{},recognize:async()=>({data:{text:outs[i++]+'\\n'}})};
          const cv=document.createElement('canvas');cv.width=1020;cv.height=40;
          const n=await rxsDigits(w,cv,[l1,l2]);
          return {n,t1:l1.t,t2:l2.t,sub:[rxsSub('085','0825'),rxsSub('118','1188'),rxsSub('066','1266'),rxsSub('12','21')]}}""")
        print(json.dumps(r,ensure_ascii=False))
        ok('함량 점 되살림 (25mg → 2.5mg)','Torsemide 2.5mg ' in r['t1'],r['t1'])
        ok('용량 점 되살림 (018 → 0.18)','mg/kg 0.18 ' in r['t1'],r['t1'])
        ok('총량 잘린 끝자리·점 되살림 (118 → 1.188)',' 0.18 1.188 3 2 6' in r['t1'],r['t1'])
        ok('함량 숫자가 다르면(5 vs 5.5) 안 바꿈','Amlodipine 5mg ' in r['t2'],r['t2'])
        ok('용량은 같은 숫자라 점만 되살림','mg/kg 0.2 ' in r['t2'],r['t2'])
        ok('총량이 부분 일치가 아니면(066 vs 1266) 안 바꿈',' 066 3 2 6' in r['t2'],r['t2'])
        ok('고친 줄 수 2',r['n']==2,r['n'])
        ok('rxsSub: 빠진 글자만 있으면 참, 아니면 거짓',r['sub']==[True,True,False,False],r['sub'])
        # ---- 2) 약 줄 못 읽음 세기
        r=await pg.evaluate("""()=>{rxsAnalyze('Famotidine 10mg mg/kg 0.5 0.825 3 2 6 PO 0 0\\n강아지 레날독 sid 0 0 3 1 3PO 0 0\\nDarbepoetin Inj. mg/kg 0.000 0 1 1 1 SC 0 0\\n내복약-가루약 mg 0 0 1 1 1 0 0');return {nl:RXSC.nl,miss:RXSC.miss}}""")
        ok('약 줄 3개 중 2개 못 읽음(단위가 다른 줄 · 용량 0 줄), 한글 일반 줄은 세지 않음',r['nl']==3 and r['miss']==2,r)
        # ---- 3) 판정 틀
        r=await pg.evaluate("""()=>{RXS.push(["테스트약A",["testdrugaa"],1,3,{hi2:19}],["테스트약B",["testdrugbb"],1,2,{dayRg:[1,4]}],["테스트약C",["testdrugcc"],1,2,{catMgDay:[10,20],catMg:[5,10]}],["테스트약D",["testdrugdd"],1,2,{catMg:[5,10]}]);
          const J=(n,d,fq,u,cat)=>{const r={name:n,line:n,unit:u||"mg/kg",d,st:10,fq,days:3,tot:1,dq:String(d),tq:"1",route:"PO"};return rxsJudge(r,10,!!cat)};
          return {sup:J("Lefotil 25mg",1.25,2),sup2:J("biodistase 50mg",2.5,2),a1:J("testdrugaa",6.5,1),a2:J("testdrugaa",25,1),a0:J("testdrugaa",2,1),
            b1:J("testdrugbb",1.5,2),b2:J("testdrugbb",3,2),b3:J("testdrugbb",5,2),
            c1:J("testdrugcc",9.375,2,"mg/cat",true),c2:J("testdrugcc",30,2,"mg/cat",true),c3:J("testdrugcc",9.375,2,"mg/cat",false),
            d1:J("testdrugdd",6.25,2,"mg/cat",true),d2:J("testdrugdd",25,1,"mg/cat",true)}}""")
        print(json.dumps({k:[v.get('lv'),v.get('msg')] for k,v in r.items()},ensure_ascii=False))
        ok('보조제(Lefotil·biodistase): 판정 안 함 · 보조제 표시',r['sup']['lv']==-1 and r['sup'].get('sup') and r['sup2'].get('sup') and '보조제' in r['sup']['msg'])
        ok('2단계 상한: 통상 위 · 최대 이내는 ⚠(1), 최대 초과는 ⛔(2), 통상 안은 정상',r['a1']['lv']==1 and r['a2']['lv']==2 and r['a0']['lv']==0,[r['a1']['msg'],r['a2']['msg']])
        ok('하루 총량 판정: BID로 나눠도 하루 총량(3→6 mg/kg/일은 기준 1~4 위)으로 비교',r['b1']['lv']==0 and r['b2']['lv']==1 and r['b3']['lv']==2,[r['b1']['msg'],r['b2']['msg'],r['b3']['msg']])
        ok('고양이 mg/cat 하루 총량: 9.375×2=18.75는 10~20 안 · 30×2는 위',r['c1']['lv']==0 and r['c2']['lv']==2,[r['c1']['msg'],r['c2']['msg']])
        ok('mg/cat은 마리당 단위라 고양이 토글과 상관없이 마리당 기준으로 판정',r['c3']['lv']==0,r['c3']['msg'])
        ok('mg/cat 한 번 용량 기준(catMg)',r['d1']['lv']==0 and r['d2']['lv']==2,[r['d1']['msg'],r['d2']['msg']])
        # ---- 3-2) 실제 기준표(잠정값): 트릴로스탄 · 클로피도그렐 · 아테놀롤
        r=await pg.evaluate("""()=>{const J=(n,d,fq,u,st)=>rxsJudge({name:n,line:n,unit:u||"mg/kg",d,st:st||10,fq,days:3,tot:1,dq:String(d),tq:"1",route:"PO"},10,false);
          return {t3:J("trilostane",3,2),t65:J("trilostane",6.5,2),t9:J("trilostane",9,2),t17:J("trilostane",17,1),t20:J("trilostane",20,1),
            cd2:J("clopidogrel",2,2),cd5:J("clopidogrel",5,2),cc:J("clopidogrel",9.375,2,"mg/cat",75),cc2:J("clopidogrel",18.75,2,"mg/cat",75),cc3:J("clopidogrel",37.5,2,"mg/cat",75),
            a1:J("atenolol",6.25,2,"mg/cat",50),a2:J("atenolol",12.5,2,"mg/cat",50),a3:J("atenolol",25,2,"mg/cat",50),ad:J("atenolol",.5,2)}}""")
        print(json.dumps({k:[v.get('lv'),v.get('msg')] for k,v in r.items()},ensure_ascii=False))
        ok('트릴로스탄: 통상 3까지 정상, 그 위는 "더 확인 필요"(⚠), 하루 17 넘으면 ⛔',r['t3']['lv']==0 and r['t65']['lv']==1 and '더 확인 필요' in r['t65']['msg'] and r['t9']['lv']==2 and r['t17']['lv']==1 and r['t20']['lv']==2,[r['t65']['msg'],r['t9']['msg']])
        ok('클로피도그렐 개: BID로 나눠도 하루 합(1~4 mg/kg/일)으로 비교',r['cd2']['lv']==0 and r['cd5']['lv']==2,[r['cd2']['msg'],r['cd5']['msg']])
        ok('클로피도그렐 고양이: 9.375 mg/cat BID = 18.75/일은 정상, 18.75 BID(37.5/일)는 ⚠, 37.5 BID(75/일)는 ⛔',r['cc']['lv']==0 and r['cc2']['lv']==1 and r['cc3']['lv']==2,[r['cc']['msg'],r['cc2']['msg'],r['cc3']['msg']])
        ok('아테놀롤 고양이 마리당 한 번 용량 6.25~12.5 정상, 25는 ⚠',r['a1']['lv']==0 and r['a2']['lv']==0 and r['a3']['lv']==1,[r['a1']['msg'],r['a3']['msg']])
        ok('아테놀롤 개 mg/kg 기준은 그대로',r['ad']['lv']==0)
        # ---- 3-2-2) 토르세미드(12/30): 병원은 푸로세미드에 반응이 적을 때 0.2~0.3 BID로 시작 → 하루 합(강아지 0.6 · 고양이 0.3 mg/kg/일)으로 비교
        r=await pg.evaluate("""()=>{const J=(d,fq,cat,x)=>rxsJudge({name:"Torsemide 5mg",line:"",unit:"mg/kg",d,st:5,fq,days:7,tot:1,dq:String(d),tq:"1",route:"PO",...x},5,!!cat);
          return {b2:J(.2,2),b25:J(.25,2),b3:J(.3,2),t2:J(.2,3),s4:J(.4,1),s6:J(.6,1),t3:J(.3,3),b4:J(.4,2),b7:J(.7,2),lo:J(.04,1),c1:J(.2,1,true),c3:J(.3,1,true),cb:J(.2,2,true),cb4:J(.4,2,true),n3:J(.3,0),n5:J(.5,0),dot:J(3,2),amb:J(1.9,2,false,{dq:"19",ambD:[1.9,19]}),uns:J(.3,2,false,{unsure:1})}}""")
        print(json.dumps({k:[v.get('lv'),v.get('msg')] for k,v in r.items()},ensure_ascii=False))
        ok('토르세미드 강아지: 병원 용량 0.2~0.3 BID와 하루 합 0.6까지는 경고 없음(0.2 TID · 0.4 SID · 0.6 SID)',all(r[k]['lv']==0 for k in ('b2','b25','b3','t2','s4','s6')),{k:r[k]['msg'] for k in ('b3','t2','s6')})
        ok('토르세미드 강아지: 하루 합이 0.6을 넘으면 ⚠(0.3 TID · 0.4 BID), 두 배를 넘으면 ⛔(0.7 BID), 너무 적어도 ⚠',r['t3']['lv']==1 and r['b4']['lv']==1 and r['b7']['lv']==2 and r['lo']['lv']==1 and '하루 총량 0.9' in r['t3']['msg'],[r['t3']['msg'],r['b7']['msg'],r['lo']['msg']])
        ok('토르세미드 고양이: 하루 합 0.3까지 정상(0.2 SID · 0.3 SID), 넘으면 ⚠(0.2 BID), 두 배를 넘으면 ⛔(0.4 BID)',r['c1']['lv']==0 and r['c3']['lv']==0 and r['cb']['lv']==1 and r['cb4']['lv']==2,[r['cb']['msg'],r['cb4']['msg']])
        ok('토르세미드: 하루 몇 번인지 못 읽었으면 한 번 용량(0.1~0.3)으로 봄',r['n3']['lv']==0 and r['n5']['lv']==1 and '하루' not in r['n5']['msg'],[r['n3']['msg'],r['n5']['msg']])
        ok('토르세미드: 소수점이 빠져 읽힌 줄(3 → 0.3?)·둘 다 맞는 줄·총량으로 못 확인한 줄의 안내가 하루 합 기준에서도 그대로',r['dot']['lv']==2 and '0.3?' in r['dot']['msg'] and r['amb']['lv']>=1 and '1.9 또는 19' in r['amb']['msg'] and '확인 못 했어요' in r['uns']['msg'],[r['dot']['msg'],r['amb']['msg'],r['uns']['msg']])
        # ---- 3-3) mg/cat 줄 총량 검증 (체중 없이 용량/함량×횟수×일수 = 총량)
        r=await pg.evaluate("""()=>{const R=rxsParse('Clopidogrel 75mg mg/cat 9.375 15 60 2 120 PO 0 0\\nAtenolol 50mg mg/cat 6.25 15 60 2 120 PO 0 0\\nAtenolol 50mg mg/cat 6.25 99 60 2 120 PO 0 0');return R.map(r=>[r.unit,r.chk||0])}""")
        ok('mg/cat 줄도 총량으로 검증(맞으면 ✓, 안 맞으면 ⚠)',r==[['mg/cat',1],['mg/cat',1],['mg/cat',0]],r)
        # ---- 4) 입원 처치표 연동
        r=await pg.evaluate("""()=>{
          const txt='Famotidine 10mg mg/kg 0.5 0.825 3 2 6 PO 0 0\\nSAMe 200mg mg/kg 10 0.825 3 2 6 PO 0 0\\nLefotil 25mg mg/kg 1.25 0.825 3 2 6 PO 0 0\\nDexamethasone Inj. mg/kg 0.1 0 1 1 1 SC 0 0\\nAtenolol 50mg mg/cat 6.25 15 60 2 120 PO 0 0';
          RXSC.txt=txt;RXSC.bw=2.75;RXSC.cat=false;RXSC.rows=rxsParse(txt);RXSC.J=RXSC.rows.map(r=>rxsJudge(r,2.75,false));RXSC.ch={id:"",fee:false};
          const nm=a=>a.map(p=>p.name).join(",");
          const o={oral:rxsOral().map(j=>j.name),cards0:nm(rxsCards(false)),cards1:nm(rxsCards(true)),html:rxsChartHtml().length>50};
          rxsToChart();o.noPick=(find("care","a1").tasks||[]).length;
          RXSC.ch={id:"o1",fee:false};rxsToChart();o.outpatientNoFee=(find("care","o1").tasks||[]).length;
          RXSC.ch={id:"h1",fee:true};rxsToChart();o.hotel=(find("care","h1").tasks||[]).length;
          RXSC.ch={id:"a1",fee:false};rxsToChart();const p=find("care","a1");o.names=p.tasks.map(t=>t.name);o.sc=p.tasks.map(t=>scTxt(t.sc));o.every=p.tasks.map(t=>t.every);
          rxsToChart();o.after2=p.tasks.length;o.log=(p.logs[0]||{}).text;
          o.dn=dnMeds(p).map(x=>x.n);o.isPO=p.tasks.every(isPO);
          RXSC.ch={id:"o1",fee:true};rxsToChart();o.outFee=(find("care","o1").tasks||[]).length;
          return o}""")
        print(json.dumps(r,ensure_ascii=False))
        ok('경구 줄만 올림 (주사 SC 제외)',len(r['oral'])==4 and not any('덱사' in x or 'Dexa' in x for x in r['oral']),r['oral'])
        ok('카드 목록: 입원 카드만 (호텔·접은 카드 제외), 외래는 입원비 체크 때만','초코' in r['cards0'] and '외래애' not in r['cards0'] and '호텔애' not in r['cards1'] and '퇴원한애' not in r['cards1'] and '외래애' in r['cards1'],[r['cards0'],r['cards1']])
        ok('카드를 안 골랐거나 외래(체크 없음)·호텔이면 아무것도 안 올림',r['noPick']==0 and r['outpatientNoFee']==0 and r['hotel']==0,r)
        ok('입원 카드에 경구약 4줄 (한 약에 한 줄, 이름 안 깨짐)',len(r['names'])==4 and all(n.startswith('경구약 PO · ') for n in r['names']) and any('파모티딘 10mg (BID)' in n for n in r['names']),r['names'])
        ok('주기 BID=12시간',all(e==12 for e in r['every']),r['every'])
        ok('칩 표시: 용량 + 확인(✓) / 보조제 / mg/cat 확인',any('0.5mg/kg ✓' in x for x in r['sc']) and any('보조제' in x for x in r['sc']) and any('6.25mg/cat' in x for x in r['sc']),r['sc'])
        ok('같은 약을 다시 읽으면 새로 안 만들고 고침',r['after2']==4,r['after2'])
        ok('처치 로그에 남음',r['log'] and '경구약' in r['log'],r['log'])
        ok('퇴원 안내문 약 이름이 깨끗함 (⚠·✓ 안 섞임)',len(r['dn'])>=3 and not any(re.search('[⚠✓⛔]',x) for x in r['dn']),r['dn'])
        ok('경구약으로 인식(isPO)',r['isPO'])
        ok('외래 + 입원비 체크면 올림',r['outFee']==4,r['outFee'])
        # ---- 5) 중간에 처방이 바뀌면 최신으로 (함량 바뀐 약도 같은 약 · 횟수가 바뀌면 다음 시각도)
        r=await pg.evaluate("""()=>{
          const txt='Famotidine 10mg mg/kg 1 3.3 3 3 9 PO 0 0\\nZorbexin 100mg mg/kg 2.5 0.4 3 2 6 PO 0 0';
          RXSC.txt=txt;RXSC.bw=2.75;RXSC.rows=rxsParse(txt);RXSC.J=RXSC.rows.map(r=>rxsJudge(r,2.75,false));RXSC.ch={id:"a1",fee:false};
          const p=find("care","a1"),before=p.tasks.length;
          RXSC.rows=[{name:"Zorbexin 50mg",unit:"mg/kg",d:2.5,st:50,fq:2,days:3,tot:0.4,route:"PO",line:"z"}];RXSC.J=RXSC.rows.map(r=>rxsJudge(r,2.75,false));RXSC.ch={id:"a1",fee:false};rxsToChart();
          const n1=p.tasks.length,z1=p.tasks.filter(t=>/Zorbexin/.test(t.name)).map(t=>t.name);
          RXSC.rows=[{name:"Zorbexin 100mg",unit:"mg/kg",d:2.5,st:100,fq:3,days:3,tot:0.4,route:"PO",line:"z"},{name:"Famotidine 10mg",unit:"mg/kg",d:1,st:10,fq:3,days:3,tot:0.8,route:"PO",line:"f"}];
          RXSC.J=RXSC.rows.map(r=>rxsJudge(r,2.75,false));rxsToChart();
          const z2=p.tasks.filter(t=>/Zorbexin/.test(t.name)),fa=p.tasks.find(t=>/파모티딘/.test(t.name));
          return {before,n1,z1,n2:p.tasks.length,z2:z2.map(t=>[t.name,t.every]),fa:[fa.name,fa.every,fa.sc.d],log:p.logs[0].text}}""")
        print(json.dumps(r,ensure_ascii=False))
        ok('함량만 바뀐 약은 새로 안 만들고 같은 약으로 고침 (Zorbexin 50mg → 100mg)',r['n1']==r['before']+1 and r['n2']==r['n1'] and len(r['z2'])==1 and '100mg' in r['z2'][0][0],r)
        ok('횟수가 바뀌면 주기도 바뀜 (BID 12h → TID 8h)',r['z2'][0][1]==8 and r['fa'][1]==8,r['z2'])
        ok('용량이 바뀌면 최신 값으로 (파모티딘 0.5 → 1)',r['fa'][2]==1,r['fa'])
        ok('로그에 바뀐 것이 남음',r['log'] and '바뀐 것' in r['log'],r['log'])
        print('\n'.join(LOG));print('errors',errs);await b.close()
asyncio.run(main())
