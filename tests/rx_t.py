# 📖 처방전 읽기(rx/sb-rx.ps1): 가짜 처방전 글자(ESC/POS + 한글 CP949)를 넣어 약·용량이 맞게 나뉘는지, 이름이 기록에 안 남는지
# 실행: python3 tests/rx_t.py  (PowerShell 7 필요: /tmp/pwsh7/pwsh 또는 PATH 의 pwsh · 실제 서버 PC 는 Windows PowerShell 5.1 이라 거기서의 동작은 못 확인)
import json,os,shutil,subprocess,sys,tempfile
PW=shutil.which('pwsh') or '/tmp/pwsh7/pwsh'
ok=True
def check(n,c):
    global ok
    print(('PASS ' if c else 'FAIL ')+n)
    if not c: ok=False
ESC=b'\x1b';GS=b'\x1d'
def rx(an,drugs,name='홍길동',pet='가나다',day='2026년 12월 20일 18시 20분 52초',sp='Canine',bw='5 KG',days='1 일'):
    t=ESC+b'@'+ESC+b'a\x01'+GS+b'!\x11'+'가짜동물병원\n\n'.encode('cp949')+ESC+b'a\x01'+'처 방 전\n'.encode('cp949')
    t+=GS+b'!\x00'+ESC+b'a\x00'+('='*42+'\n').encode()
    for k,v in (('담 당 의 ','가짜의사'),('고객 번호','1'),('고객 이름',name),('동물 번호',an),('축     종',sp),('동물 이름',pet),('성     별','Castrated Male'),('나     이','11Y'),('몸 무 게 ',bw),('처방 일수',days)):
        t+=f'{k} : {v}\n'.encode('cp949')
    t+=('-'*42+'\n').encode()+b'       Unit  Qty  Qty_T     EA  Dy  Tt  RT\n'+('-'*42+'\n').encode()
    for n,u,q,qt,ea,dy,tt,rt in drugs:
        t+=f'{n}\n      {u:>5}  {q:>4}  {qt:>5}  {ea:>5}  {dy:>2}  {tt:>2} {rt}\n'.encode('cp949')
    t+=('-'*42+'\n').encode()+f'처방일 : {day}\n\n\n'.encode('cp949')+ESC+b'i'
    return t
D1=[('Amoxicillin 250mg','mg/kg','20','100','0.4','2','2','PO'),('Famotidine 10mg','mg/kg','0.5','5','0.5','2','2','PO')]
D2=[('Tramadol 50mg','mg/kg','2','20','0.4','2','2','PO')]
tmp=tempfile.mkdtemp()
try:
    raw=os.path.join(tmp,'s.bin');out=os.path.join(tmp,'o.jsonl')
    open(raw,'wb').write(rx('9999',D1)+rx('8888',D2,day='2026년 12월 20일 18시 30분 01초',bw='3.4 KG',sp='Feline'))
    r=subprocess.run([PW,'-NoProfile','-File','rx/sb-rx.ps1','-File',raw,'-Out',out],capture_output=True,text=True,timeout=60)
    print(r.stdout.strip()[-300:],r.stderr.strip()[-300:])
    L=[json.loads(x) for x in open(out,encoding='utf-8').read().splitlines() if x.strip()]
    check('처방전 2장이 따로 기록돼요',len(L)==2)
    a,b=L[0],L[1]
    check('종·나이',a['sp']=='Canine' and a['age']=='11Y')
    check('체중·처방 일수·처방 시각',a['bw']==5 and a['days']==1 and a['t']=='2026-12-20T18:20:52')
    check('약 2개 이름·용량',len(a['items'])==2 and a['items'][0]['n']=='Amoxicillin 250mg' and a['items'][0]['q']==20 and a['items'][0]['qt']==100)
    check('알 수·하루 횟수·경로',a['items'][0]['ea']==0.4 and a['items'][0]['dy']==2 and a['items'][0]['tt']==2 and a['items'][0]['rt']=='PO')
    check('소수 용량 0.5',a['items'][1]['q']==0.5)
    check('둘째 처방전: 고양이 3.4kg 약 1개',b['sp']=='Feline' and b['bw']==3.4 and len(b['items'])==1)
    s=open(out,encoding='utf-8').read()
    check('동물 이름은 남기고, 보호자 전체 이름·담당의·고객 번호는 기록에 없어요','홍길동' not in s and '"nm":"가나다"' in s and '가짜의사' not in s and '"vet"' not in s and '"cn"' not in s)
    check('동물 번호는 기록에 있고, 보호자 이름은 가운데가 가려져요',a['no']=='9999' and b['no']=='8888' and a['ow']=='홍○동')
    check('처방마다 id 가 있고 서로 달라요',len(a['id'])==12 and a['id']!=b['id'])
    # 같은 처방전을 여러 번 출력하면 같은 id 로 여러 줄 남아요(고르는 화면에서 묶어 보여 주려고)
    open(raw,'wb').write(rx('7777',D2)+rx('7777',D2)+rx('6666',D2))
    out2=os.path.join(tmp,'o2.jsonl')
    subprocess.run([PW,'-NoProfile','-File','rx/sb-rx.ps1','-File',raw,'-Out',out2],capture_output=True,text=True,timeout=60)
    L2=[json.loads(x) for x in open(out2,encoding='utf-8').read().splitlines() if x.strip()]
    check('같은 처방전 3번 출력 → 3줄',len(L2)==3)
    check('같은 처방은 id 가 같아요(환자 번호가 달라도 내용·시각이 같으면 같은 처방으로 묶여요)',L2[0]['id']==L2[1]['id']==L2[2]['id'])
    # 처방전이 아닌 글자(영수증)는 무시
    open(raw,'wb').write('영수증\n합계 10,000원\n'.encode('cp949')+ESC+b'i')
    out3=os.path.join(tmp,'o3.jsonl')
    subprocess.run([PW,'-NoProfile','-File','rx/sb-rx.ps1','-File',raw,'-Out',out3],capture_output=True,text=True,timeout=60)
    check('영수증은 기록 안 함',(not os.path.exists(out3)) or open(out3,encoding='utf-8').read().strip()=='')
    # COM3 은 거절
    r=subprocess.run([PW,'-NoProfile','-File','rx/sb-rx.ps1','-Port','COM3','-Out',out3],capture_output=True,text=True,timeout=60)
    check('COM3(인투벳 포트)은 열기를 거절',r.returncode==2 and 'COM3' in r.stdout)
finally:
    shutil.rmtree(tmp,ignore_errors=True)
print('ALL OK' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
