# 🔢 처방 스캐너 용량 칸 두 번째 읽기(rxsDigits) + mg/cat 줄: 점만 되살리고 숫자는 바꾸지 않는지 (가짜 글자 인식기로 시험, tesseract 필요 없음)
import json,re,asyncio,os,sys
sys.argv=[sys.argv[0]]
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'rxscan_t.py'),encoding='utf-8').read().split('\nasync def main():')[0]
exec(src)
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=(__import__('glob').glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0],args=['--no-sandbox']);errs=[]
        ctx=await b.new_context(viewport={"width":1280,"height":760});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://(?!cdn\.jsdelivr)'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        r=await pg.evaluate("""async()=>{
          const mk=(t)=>({t,b:{x0:0,x1:500,y0:5,y1:25},w:[{text:t.split(' ')[0],bbox:{x0:0,x1:80,y0:5,y1:25}},{text:'mg/kg',bbox:{x0:200,x1:240,y0:5,y1:25}},{text:'PO',bbox:{x0:400,x1:420,y0:5,y1:25}}]});
          const kept=[mk('Famotidine 10mg mg/kg 05 0825 3 2 6 PO 0 0'),mk('Lefotil 25mg mg/kg 125 0702 3 2 6 PO 0 0'),mk('Amlodipine 5mg mg/kg 25 066 3 2 6 PO 0 0'),mk('Pimobendan 10mg mg/kg 0.35 0578 3 2 6 PO 0 0'),mk('Theophylline 200mg mg/kg 15 1238 3 2 6 PO 0 0'),{t:'내복약-가루약 mg 0 0 1 1 1',b:{x0:0,x1:500,y0:5,y1:25},w:[]}];
          const outs=['0.5','12507023','0.5','3.5','15'];let i=0,wl=[];
          const w={setParameters:async o=>{wl.push(o)},recognize:async()=>({data:{text:outs[i++]+'\\n'}})};
          const cv=document.createElement('canvas');cv.width=520;cv.height=40;cv.getContext('2d').fillStyle='#fff';
          const n=await rxsDigits(w,cv,kept);
          const cat=rxsParse('Metoclopramide 5mg mg/cat 9.375 15 60 2 120 PO 0 0\\nBenazepril 10mg mg/kg 0.25 8.55 60 2 120 PO 0 0');
          const j=cat.length?rxsJudge(cat[0],28.5,false):null;
          return {n,t:kept.map(k=>k.t),wl:wl.map(o=>o.tessedit_char_whitelist),cat:cat.map(c=>[c.name,c.unit,c.d]),j:j&&[j.lv,j.msg]}}""")
        print(json.dumps(r,ensure_ascii=False))
        t=r['t']
        ok('점 빠진 용량은 점을 되살림 (05 → 0.5)','mg/kg 0.5 ' in t[0],t[0])
        ok('두 번째 읽기 숫자가 다르면(12507023) 바꾸지 않음','mg/kg 125 ' in t[1],t[1])
        ok('숫자가 다르면(25 vs 0.5) 바꾸지 않음','mg/kg 25 ' in t[2],t[2])
        ok('첫 읽기에 이미 점이 있으면 그대로(0.35)','mg/kg 0.35 ' in t[3],t[3])
        ok('점 없는 정수(15)는 그대로','mg/kg 15 ' in t[4],t[4])
        ok('고친 줄 수 1',r['n']==1,r['n'])
        ok('읽은 뒤 숫자·점 제한을 풀어 둠',r['wl'][-1]=="" and "0123456789." in r['wl'],r['wl'])
        ok('mg/cat 줄이 빠지지 않고 읽힘',any(c[1]=='mg/cat' and abs(c[2]-9.375)<1e-9 for c in r['cat']),r['cat'])
        ok('mg/cat 줄은 판정 못 함(-1) + 안내',r['j'] and r['j'][0]==-1 and 'mg/cat' in r['j'][1],r['j'])
        ok('mg/kg 줄은 그대로 읽힘',any(c[1]=='mg/kg' for c in r['cat']),r['cat'])
        print('\n'.join(LOG));print('errors',errs);await b.close()
asyncio.run(main())
