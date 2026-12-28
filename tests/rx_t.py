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
    # 12/26 진짜 처방에서 나온 모양: 단위가 두 단어('mg/kg sid')면 그 약의 숫자 줄까지 다음 약 이름에 붙고, 맨 끝 약이면 사라지고, 그런 약만 있으면 한 장이 통째로 안 나왔어요
    def go(raw_):
        open(raw,'wb').write(raw_);o=os.path.join(tmp,'g.jsonl')
        if os.path.exists(o): os.remove(o)
        subprocess.run([PW,'-NoProfile','-File','rx/sb-rx.ps1','-File',raw,'-Out',o],capture_output=True,text=True,timeout=60)
        return [json.loads(x) for x in open(o,encoding='utf-8').read().splitlines() if x.strip()] if os.path.exists(o) else []
    FM=('Famotidine 10mg','mg/kg','0.5','18','1.8','2','6','PO');PD=('SID Prednisolone 5mg','mg/kg sid','1','18','3.6','1','3','PO')
    CM=('Camostat mesilate 200mg','mg/kg','3','108','0.54','2','6','PO');DX=('Doxycycline 100mg','mg/kg(bid)','5','180','1.8','2','6','PO')
    P=lambda d,**k:rx('90001',d,bw='6 KG',days='3 일',**k)
    val=lambda i:[i['u'],i['q'],i['qt'],i['ea'],i['dy'],i['tt'],i['rt']]
    flat=P([FM,PD,CM,DX]).replace(b'\n      ',b'\n').replace(b'\n     ',b'\n').replace(b'\n  mg',b'\nmg')   # 값 줄을 들여쓰지 않은 모양
    odd=P([('Famotidine 10mg','mg/kg','1/2','-','-','2','6','PO'),CM,('Carprofen 75mg','mg/kg','4.4','1,020','13.6','2','6','PO'),('Omeprazole 20mg','mg/kg','1~2','','','','','PO')])
    bare=P([FM,('Vitamin B 1 6 12 복합','T','1','6','6','2','6','PO'),CM]).replace('Vitamin'.encode(),'넥카라 5호\nVitamin'.encode('cp949'))   # 숫자 줄이 없는 품목 다음에, 이름에 숫자가 여러 개인 약
    G=go(P([FM,PD,CM,DX])+P([PD],day='2026년 12월 20일 18시 21분 00초')+flat+odd+bare)
    check('단위가 두 단어인 약이 있어도 약이 따로 나뉘어요',len(G)==5 and [i['n'] for i in G[0]['items']]==[x[0] for x in (FM,PD,CM,DX)])
    check('그 약과 다음 약의 숫자가 각자 제자리에 있어요',val(G[0]['items'][1])==['mg/kg',1,18,3.6,1,3,'PO'] and val(G[0]['items'][2])==['mg/kg',3,108,.54,2,6,'PO'])
    check('sid·bid 는 따로 떼어 남겨요(단위는 mg/kg 그대로)',[(i['u'],i.get('uf')) for i in G[0]['items']]==[('mg/kg',None),('mg/kg','sid'),('mg/kg',None),('mg/kg','bid')])
    check('맨 끝 약이어도 안 사라지고, 그런 약 하나뿐인 처방전도 나와요',G[0]['items'][-1]['n']=='Doxycycline 100mg' and len(G)>1 and [i['n'] for i in G[1]['items']]==['SID Prednisolone 5mg'])
    check('값 줄을 들여쓰지 않아도 똑같이 읽어요',len(G)>2 and G[2]['items']==G[0]['items'])
    O=G[3]['items'] if len(G)>3 else []
    check('숫자를 못 읽은 줄은 버리거나 옆 약에 붙이지 않고, 읽은 글자 그대로 그 약에 남겨요',[i['n'] for i in O]==['Famotidine 10mg','Camostat mesilate 200mg','Carprofen 75mg','Omeprazole 20mg'] and O[0].get('raw')=='mg/kg 1/2 - - 2 6 PO' and O[0]['ea']=='' and O[3].get('raw')=='mg/kg 1~2 PO' and 'raw' not in O[1])
    B=G[4]['items'] if len(G)>4 else []
    check('이름에 숫자가 여러 개여도 값 줄로 헷갈리지 않아요',[i['n'] for i in B]==['Famotidine 10mg','넥카라 5호 Vitamin B 1 6 12 복합','Camostat mesilate 200mg'] and val(B[1])==['T',1,6,6,2,6,'PO'])
    # 추가조제·주사 줄(12/28): 앱은 경로(rt)가 PO인 줄만 계산해 봐요 → 경로가 빈 줄은 빈 채로, SC는 SC로 전해져야 하고 옆 약에 안 붙어야 해요
    FE=('추가조제','','1','1','1','1','1','');NJ=('Maropitant inj 10mg/ml','mg/kg','0','0','1','1','1','SC')
    E=(go(P([FM,FE,NJ,CM,('추가조제(SID)','','1','-','-','1','1','')])) or [{}])[0].get('items',[])
    check('추가조제·주사 줄도 따로 한 줄이고, 경로는 적힌 그대로예요(없으면 빈칸)',[(i['n'],i['rt']) for i in E]==[('Famotidine 10mg','PO'),('추가조제',''),('Maropitant inj 10mg/ml','SC'),('Camostat mesilate 200mg','PO'),('추가조제(SID)','')] and val(E[1])==['',1,1,1,1,1,''] and val(E[2])==['mg/kg',0,0,1,1,1,'SC'] and E[4].get('raw')=='1 - - 1 1')
    check('천 단위 쉼표가 있는 숫자도 숫자로 읽어요',len(O)>2 and O[2]['qt']==1020 and O[2]['ea']==13.6)
    check('원래 잘 읽던 처방은 묶음 id 까지 그대로예요',a['id']=='20b485688c33' and a['v'][:4].isdigit() and 'raw' not in a['items'][0] and 'uf' not in a['items'][0])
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
