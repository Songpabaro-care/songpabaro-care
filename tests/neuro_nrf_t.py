# Neuro NRF 채우기: 차트에 Lab 단위(10^3/µL)가 안 붙음 · Lab PLT 단위는 그대로 · 모든 탭 NRF 값이 고를 수 있는 값
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/neuro_nrf_t.py
import asyncio,json,sys
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    try: b=await p.chromium.launch()
    except Exception: b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--no-sandbox'])
    pg=await b.new_page()
    await pg.route(lambda u:'firebase' in u or 'googleapis' in u or 'gstatic' in u,lambda r:r.abort())
    await pg.goto('http://localhost:8123/index.html');await pg.wait_for_timeout(1200)
    r=await pg.evaluate("""()=>{const out={};
 const neuro=OSC.find(c=>c.t==="Neuro"),pe={};Object.entries(neuro.z).forEach(([k,v])=>{pe[k+"_a"]=v;pe[k+"_b"]=v});pe.plt="250";pe.iop_a="15";pe.iop_b="16";
 const p={id:"tNRF",name:"t",species:"dog",pe,soap:{s:"",o:"",a:"",p:""}};
 out.neuro=catBlock(neuro,p,[]);out.lab=catBlock(OSC.find(c=>c.t==="Lab"),p,[]);out.eye=catBlock(OSC.find(c=>c.t==="Eye"),p,[]);
  const bad=[];OSC.forEach(c=>Object.entries(c.z||{}).forEach(([k,v])=>{const r=c.r.find(x=>x.k===k);if(!r||(r.o&&!r.o.map(String).includes(String(v))))bad.push(c.t+":"+k)}));out.badz=bad;
 S.p.checkup=S.p.checkup||[];S.p.checkup.push(p);peOpen("tNRF","plt_a","plt");out.openTitle=document.querySelector("#wpS b").textContent;return out}""")
    print(json.dumps(r,ensure_ascii=False,indent=1))
    ok=True
    def chk(c,m):
      nonlocal ok
      print(("✓ " if c else "✗ ")+m);ok=ok and c
    chk("10^3" not in r['neuro'] and "µL" not in r['neuro'],"Neuro 차트에 단위 안 붙음")
    chk("- Placing (tactile): LT normal / RT normal" in r['neuro'],"Placing (tactile) 줄 정상")
    chk("PLT: 250 10^3/µL" in r['lab'],"Lab PLT 단위는 그대로")
    chk("IOP: OS 15 / OD 16 mmHg" in r['eye'],"Eye IOP 단위는 그대로")
    chk(not r['badz'],"모든 탭 NRF 값이 고를 수 있는 값")
    chk(r['openTitle'].startswith("Placing (tactile)"),"Neuro Placing (tactile) 누르면 그 창")
    await b.close();sys.exit(0 if ok else 1)
asyncio.run(main())
