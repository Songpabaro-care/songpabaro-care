# 처방 받는 문(sb-recv.ps1 /rx) + 읽기 프로그램(sb-rx.ps1 -Send) 시험: 읽기 → 보내기 → 가져가기 → 지우기
import subprocess,time,json,os,sys,shutil,base64,tempfile,urllib.request,urllib.error
pw='/tmp/pwsh7/pwsh' if os.path.exists('/tmp/pwsh7/pwsh') else shutil.which('pwsh')
ok=True
def check(n,c):
    global ok
    print(('PASS ' if c else 'FAIL ')+n)
    if not c: ok=False
if not pw: print('SKIP pwsh 없음'); sys.exit(0)
tmp=tempfile.mkdtemp(); shutil.rmtree('/tmp/sbhome2',ignore_errors=True)
U='http://127.0.0.1:18444'
def start(sec): return wait_up(subprocess.Popen([pw,'-NoProfile','-File','lab/sb-recv.ps1','-Prefix',U+'/','-Origin','https://songpabaro-care.github.io','-RxKey','SECRET1','-MaxSec',sec,'-NoUpdate','-TestHome','/tmp/sbhome2','-TestAuth'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))
def wait_up(p):
    for _ in range(60):
        try: urllib.request.urlopen(U+'/ping',timeout=1);break
        except Exception: time.sleep(0.5)
    return p
pr=start('90')
def jwt(uid):
    e=lambda d:base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip('=')
    return e({'alg':'none'})+'.'+e({'user_id':uid})+'.'+'x'*60+'TESTOK'
def rq(m,path,body=None,hd=None):
    r=urllib.request.Request(U+path,data=body,method=m,headers=hd or {})
    try: x=urllib.request.urlopen(r,timeout=8);return x.status,x.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
TOK=jwt('UID1234567890')
rec={'id':'abc123abc123','no':'9999','ow':'홍○동','t':'2026-12-20 18:20','sp':'Canine','bw':5,'items':[{'n':'Cephalexin 500mg','u':'mg/kg','q':20,'ea':0.4}]}
B=json.dumps(rec,ensure_ascii=False).encode()
s,_=rq('POST','/rx',B,{'X-SB-Key':'WRONG'});check('비밀글자가 틀리면 401',s==401)
s,_=rq('POST','/rx',B);check('비밀글자 없으면 401',s==401)
s,_=rq('GET','/rx');check('가져가기: 승인 안 된 기기는 401',s==401)
s,b=rq('POST','/rx',b'{bad',{'X-SB-Key':'SECRET1'});check('JSON 아니면 400',s==400)
s,b=rq('POST','/rx',B,{'X-SB-Key':'SECRET1'});check('정상이면 200',s==200 and json.loads(b)['q']==1)
rq('POST','/rx',B,{'X-SB-Key':'SECRET1'})
s,b=rq('GET','/rx',None,{'X-SB-Token':TOK});L=json.loads(b)['list'] if s==200 else []
check('승인된 기기는 2장을 받아요',len(L)==2 and L[0]['r']['no']=='9999' and L[0]['r']['ow']=='홍○동' and L[0]['q']==1 and L[1]['q']==2)
s,b=rq('POST','/rx/del',json.dumps({'q':[1]}).encode(),{'X-SB-Token':TOK});check('지우기 200',s==200 and json.loads(b)['n']==1)
s,b=rq('GET','/rx',None,{'X-SB-Token':TOK});L=json.loads(b)['list']
check('지운 것만 사라져요',len(L)==1 and L[0]['q']==2)
s,_=rq('POST','/rx/del',json.dumps({'q':[2]}).encode());check('지우기도 승인 안 된 기기는 401',s==401)
# 읽기 프로그램이 읽어서 보내요(-File 으로 가짜 처방 바이트)
def rxb(an='7777'):
    def line(s): return s.encode('cp949')
    o=b'\x1b@'+line('송파바로동물병원\n')+line('처 방 전\n')+line('==========\n')
    for k,v in (('담 당 의 ','가짜의사'),('고객 번호','1'),('고객 이름','김철수'),('동물 번호',an),('축     종','Canine'),('동물 이름','가나다'),('성     별','Castrated Male'),('나     이','11Y'),('몸 무 게 ','5 KG'),('처방 일수','1 일')):
        o+=line(k+' : '+v+'\n')
    o+=line('Unit Qty Qty_T EA Dy Tt RT\n')+line('Cephalexin 500mg\n')+line('  mg/kg 20 100 0.2 2 2 PO\n')
    o+=line('처방일 : 2026년 12월 20일 18시 20분 52초\n')+b'\x1bi'
    return o
f=os.path.join(tmp,'raw.bin');open(f,'wb').write(rxb())
r=subprocess.run([pw,'-NoProfile','-File','rx/sb-rx.ps1','-File',f,'-Send',U+'/rx','-Key','SECRET1','-Out',os.path.join(tmp,'o.jsonl')],capture_output=True,text=True,timeout=60)
s,b=rq('GET','/rx',None,{'X-SB-Token':TOK});L=json.loads(b)['list']
check('읽기 프로그램이 서버 PC로 보냈어요(대기 2장)',len(L)==2 and L[1]['r']['no']=='7777' and L[1]['r']['ow']=='김○수' and L[1]['r']['items'][0]['n']=='Cephalexin 500mg')
check('동물 이름은 오고, 보호자 전체 이름·담당의는 서버 PC에도 없어요','김철수' not in b.decode() and '가나다' in b.decode() and '가짜의사' not in b.decode())
# 보내는 설정이 있고 -Out 을 안 주면 이 PC엔 기록 파일을 안 남겨요
home=os.path.join(tmp,'appdata');os.makedirs(home+'/songpabaro-rx')
env=dict(os.environ,APPDATA=home)
r=subprocess.run([pw,'-NoProfile','-File','rx/sb-rx.ps1','-File',f,'-Send',U+'/rx','-Key','SECRET1'],capture_output=True,text=True,timeout=60,env=env)
check('보낼 땐 이 PC에 기록 파일을 안 남겨요',not os.path.exists(home+'/songpabaro-rx/rx-log.jsonl'))
# 서버 PC가 꺼져 있으면 못 보내고 메모리에만 모아요(죽지 않아요)
r=subprocess.run([pw,'-NoProfile','-File','rx/sb-rx.ps1','-File',f,'-Send','http://127.0.0.1:1/rx','-Key','x','-Out',os.path.join(tmp,'o2.jsonl')],capture_output=True,text=True,timeout=60)
check('서버 PC에 못 보내도 읽기는 계속돼요(경고만)','못 보냈어요' in r.stdout and '처방전 1장 기록' in r.stdout)
# 읽기 프로그램 살아있음 신호(/rx/hb)
s,b=rq('GET','/rx',None,{'X-SB-Token':TOK});check('신호 오기 전엔 hb 가 비어 있어요',s==200 and json.loads(b).get('hb') is None)
s,_=rq('POST','/rx/hb',b'{"st":"ok","v":"t"}',{'X-SB-Key':'WRONG'});check('신호도 비밀글자가 틀리면 401',s==401)
s,_=rq('POST','/rx/hb',b'{"st":"noport","v":"t"}',{'X-SB-Key':'SECRET1'});check('신호 받기 200',s==200)
s,b=rq('GET','/rx',None,{'X-SB-Token':TOK});H=json.loads(b).get('hb') or {}
check('가져가면 상태(noport)와 몇 초 전인지가 와요',H.get('st')=='noport' and 0<=H.get('age',-1)<30)
# 가짜 처방 보내기 도구(fake-send.ps1): 환자 정보 없이 여러 장
s,b=rq('GET','/rx',None,{'X-SB-Token':TOK});n0=len(json.loads(b)['list'])
r=subprocess.run([pw,'-NoProfile','-File','rx/fake-send.ps1','-Case','warn','-Url',U+'/rx','-Key','SECRET1','-Hb'],capture_output=True,text=True,timeout=60)
s,b=rq('GET','/rx',None,{'X-SB-Token':TOK});J=json.loads(b);L2=J['list']
check('가짜 처방 1장이 올라가요',len(L2)==n0+1 and L2[-1]['r']['no'] in('90001','90002'))
check('-Hb 를 주면 신호가 ok 로 바뀌어요',(J.get('hb') or {}).get('st')=='ok')
check('가짜 처방에도 큰 이름·번호 없이 가운데 가린 이름만',all('○' in x['r']['ow'] for x in L2[n0:]))
r=subprocess.run([pw,'-NoProfile','-File','rx/fake-send.ps1','-Case','cat','-Url',U+'/rx','-Key','SECRET1'],capture_output=True,text=True,timeout=60)
s,b=rq('GET','/rx',None,{'X-SB-Token':TOK});L3=json.loads(b)['list']
check('약이 하나뿐인 가짜 고양이 처방도 올라가요(400 오류 안 남)',len(L3)==len(L2)+1 and L3[-1]['r']['sp']=='Feline' and [i['n'] for i in L3[-1]['r']['items']]==['Cephalexin 500mg'])
# 처방 확인 사진(/rxpic): 승인 기기만 · JPEG만 · 폴더/파일 이름 = 번호_이름 / 번호_이름_지은사람_날짜 · 60일 지난 건 정리
import urllib.parse,datetime
RXD='/tmp/sbhome2/처방확인'
oldd=RXD+'/1_옛날';os.makedirs(oldd,exist_ok=True);oldf=oldd+'/1_옛날_x_20200101_000000.jpg';open(oldf,'wb').write(b'\xff\xd8old')
old=time.time()-70*86400;os.utime(oldf,(old,old))
JPG=b'\xff\xd8\xff\xe0'+b'0'*2000+b'\xff\xd9'
meta=urllib.parse.quote(json.dumps({'no':'20481','nm':'초 코','by':'김 간호','t':int(time.time()*1000)},ensure_ascii=False))
s,_=rq('POST','/rxpic',JPG,{'X-SB-Meta':meta});check('처방 확인 사진: 승인 안 된 기기는 401',s==401)
s,_=rq('POST','/rxpic',b'notjpeg123',{'X-SB-Token':TOK,'X-SB-Meta':meta});check('JPEG 아니면 415',s==415)
s,_=rq('POST','/rxpic',JPG,{'X-SB-Token':TOK,'X-SB-Meta':urllib.parse.quote('{"nm":"x"}')});check('번호 없으면 400',s==400)
s,b=rq('POST','/rxpic',JPG,{'X-SB-Token':TOK,'X-SB-Meta':meta});check('저장 200',s==200)
fs=[os.path.join(dp,f) for dp,_,fn in os.walk(RXD) for f in fn if f.startswith('20481_')]
check('폴더 20481_초코 안에 20481_초코_김간호_날짜시간.jpg 로 저장',len(fs)==1 and os.path.basename(os.path.dirname(fs[0]))=='20481_초코' and os.path.basename(fs[0]).startswith('20481_초코_김간호_') and fs[0].endswith('.jpg') and open(fs[0],'rb').read()==JPG)
check('60일 지난 파일(과 빈 폴더)은 정리돼요',not os.path.exists(oldf) and not os.path.exists(oldd))
# 짓는 중(/rx/start) · 다 지었어요 알림(/rx/done): 승인 기기만 · 가져가면 st/done 에 보여요
s,_=rq('POST','/rx/start',json.dumps({'k':'abc:1','by':'김간호'}).encode());check('짓기 시작도 승인 안 된 기기는 401',s==401)
s,_=rq('POST','/rx/start',b'{}',{'X-SB-Token':TOK});check('k 없으면 400',s==400)
s,_=rq('POST','/rx/start',json.dumps({'k':'abc123abc123:9999','by':'김 간호"\\','nm':'초코','no':'9999'},ensure_ascii=False).encode(),{'X-SB-Token':TOK});check('짓기 시작 200',s==200)
s,b=rq('GET','/rx',None,{'X-SB-Token':TOK});J=json.loads(b);ST=J.get('st',{}).get('abc123abc123:9999')
check('가져가면 st 에 누가 짓는 중인지 와요(이상한 글자는 걸러져요)',ST and ST['by']=='김 간호' and ST['nm']=='초코' and ST['no']=='9999' and ST['at']>0)
s,_=rq('POST','/rx/done',json.dumps({'k':'abc123abc123:9999','by':'김간호','nm':'초코','no':'9999'},ensure_ascii=False).encode(),{'X-SB-Token':TOK});check('다 지었어요 알림 200',s==200)
s,b=rq('GET','/rx',None,{'X-SB-Token':TOK});J=json.loads(b)
check('done 에 알림이 생기고 짓는 중 표시는 사라져요',J['done'] and J['done'][-1]['by']=='김간호' and J['done'][-1]['no']=='9999' and 'abc123abc123:9999' not in J['st'])
s,_=rq('POST','/rx/start',json.dumps({'k':'zz:1','by':'박'}).encode(),{'X-SB-Token':TOK});rq('POST','/rx/start',json.dumps({'k':'zz:1','cancel':1}).encode(),{'X-SB-Token':TOK})
s,b=rq('GET','/rx',None,{'X-SB-Token':TOK});check('취소하면 짓는 중이 풀려요','zz:1' not in json.loads(b)['st'])
# 📒 약 처방 이력: 화면에서 지워도 남고, 이름은 없고, 같은 처방은 한 번만
HD='/tmp/sbhome2/rx-history'
def hist(no):
    p=HD+'/'+no+'.jsonl'
    return [json.loads(x) for x in open(p,encoding='utf-8').read().splitlines()] if os.path.exists(p) else []
H=hist('9999')
check('두 번 보낸 같은 처방은 한 줄, 다 지었어요 한 줄(화면에서 지운 뒤에도 남아요)',len(H)==2 and H[0]['id']=='abc123abc123' and H[1].get('done')=='abc123abc123')
check('약·용량·체중·처방 시각이 그대로예요',H and H[0]['items'][0]['n']=='Cephalexin 500mg' and H[0]['items'][0]['q']==20 and H[0]['items'][0]['ea']==0.4 and H[0]['bw']==5 and H[0]['t']=='2026-12-20 18:20')
G=hist('7777')
check('읽기 프로그램이 보낸 처방도 남아요',len(G)==1 and G[0]['t']=='2026-12-20T18:20:52' and G[0]['items'][0]['dy']==2 and G[0]['items'][0]['rt']=='PO')
al=''.join(open(HD+'/'+f,encoding='utf-8').read() for f in os.listdir(HD)) if os.path.isdir(HD) else ''
check('이력에는 동물 이름·보호자 이름이 없어요',al and not any(w in al for w in('가나다','초코','나비','○','"nm"','"ow"')))
check('시험용 가짜 처방(90001·90002)은 이력에 안 남아요',not hist('90001') and not hist('90002'))
r2=dict(rec,id='fix000fix000',days=7,items=[{'n':'약 "A"\\B','u':'mg/kg','q':1,'dy':2,'rt':'PO','uf':'bid'},{'n':'읽기의심','raw':'mg/kg 1,2 3'}])
rq('POST','/rx',json.dumps(r2,ensure_ascii=False).encode(),{'X-SB-Key':'SECRET1'});H=hist('9999')
check('고쳐 다시 낸 처방은 따로 남고, 따옴표가 있어도 줄이 안 깨져요',len(H)==3 and H[2]['days']==7 and len(H[2]['items'])==2 and H[2]['items'][0]['uf']=='bid' and H[2]['items'][1]['raw']=='mg/kg 1,2 3')
s,_=rq('POST','/rx',json.dumps(dict(rec,id='nono',no='')).encode(),{'X-SB-Key':'SECRET1'});check('번호 없는 처방도 화면에는 떠요(이력만 건너뜀)',s==200)
# 📈 만성 관리(/chr): 승인 기기만 · 번호 앞 0이 있어도 같은 파일 · 직접 넣기·고치기·지우기는 덧붙이기만
s,_=rq('GET','/chr?no=9999');check('만성 관리도 승인 안 된 기기는 401',s==401)
s,_=rq('POST','/chr',b'{}');check('직접 넣기도 승인 안 된 기기는 401',s==401)
s,_=rq('GET','/chr?no=../x',None,{'X-SB-Token':TOK});check('번호가 아니면 400',s==400)
H2='/tmp/sbhome2';os.makedirs(H2+'/shot-history',exist_ok=True);os.makedirs(H2+'/data',exist_ok=True);os.makedirs(H2+'/checkup/700',exist_ok=True)
W=lambda f,t:open(H2+'/'+f,'w',encoding='utf-8').write(t)
W('rx-history/00700.jsonl','{"id":"r1","t":"2026-12-01 10:00","items":[{"n":"약 \\"A\\"\\\\B"}]}\r\n{깨진 줄\n');W('rx-history/1700.jsonl','{"id":"남의것"}\n');W('shot-history/700.jsonl','{"id":"s1","n":"피하수액 160"}\n');W('data/700.json','{"CHEM@1":{"t":1,"items":{"CRE":"2.1"}}}');W('checkup/700/index.json','{"2026-12-01":{"bp":150}}')
s,b=rq('GET','/chr?no=0700',None,{'X-SB-Token':TOK});C=json.loads(b) if s==200 else {}
check('처방(번호 앞 0 포함)·주사·혈액·검진을 한꺼번에, 글자가 안 깨져요',C.get('no')=='700' and json.loads(C['rx'].split('\n')[0])['items'][0]['n']=='약 "A"\\B' and '깨진 줄' in C['rx'] and '피하수액 160' in C['shot'] and json.loads(C['lab'])['CHEM@1']['items']['CRE']=='2.1' and json.loads(C['ck'])['2026-12-01']['bp']==150 and C['man'].strip()=='')
check('끝자리만 같은 다른 번호는 안 섞여요','남의것' not in C.get('rx',''))
man=lambda o:rq('POST','/chr',json.dumps(o,ensure_ascii=False).encode(),{'X-SB-Token':TOK})[0]
check('직접 넣기 200',man({'no':'00700','id':'mabc1','k':'food','f':'2026-12-02','to':'','n':'','q':'','w':'신장 "처방식"\\\n둘'})==200)
check('고치기·지우기 200',man({'no':'700','id':'mabc1','k':'food','f':'2026-12-03','w':'신장식'})==200 and man({'no':'700','id':'mabc1','del':1})==200)
check('이상한 값은 400',man({'no':'700','id':'mabc2','k':'food','f':'어제'})==400 and man({'no':'700','id':'../x','k':'food','f':'2026-12-02'})==400 and man({'no':'','id':'mabc2','del':1})==400)
C=json.loads(rq('GET','/chr?no=700',None,{'X-SB-Token':TOK})[1]);ML=[json.loads(x) for x in C['man'].split('\n') if x.strip()]
check('처음 줄도 안 지우고 차례로 쌓여요(따옴표·줄바꿈은 빼고 적어요)',len(ML)==3 and ML[0]['f']=='2026-12-02' and ML[0]['w'].startswith('신장 처방식') and ML[1]['f']=='2026-12-03' and ML[2]['del']==1)
s,b=rq('GET','/chr?no=123456',None,{'X-SB-Token':TOK});C=json.loads(b);check('기록이 없는 번호는 빈 글자로 200',s==200 and not any(C[k].strip() for k in('rx','shot','man','lab','ck')))
# 🔁 새 버전으로 다시 켜도 대기 처방·짓는 중·알림이 남아요 (1/2)
rq('POST','/rx/start',json.dumps({'k':'keep1:9999','by':'김간호','nm':'초코','no':'9999'},ensure_ascii=False).encode(),{'X-SB-Token':TOK})
b0=json.loads(rq('GET','/rx',None,{'X-SB-Token':TOK})[1]);KP='/tmp/sbhome2/rx-keep.txt'
open('/tmp/sbhome2/restart-now','w').close();pr.wait(timeout=20);check('다시 켜기 바로 전에만 파일이 생겨요',os.path.exists(KP))
open(KP,'a',encoding='utf-8').write('\nQ\t깨진줄\nQ\t7\t%d\t{"id":"old","items":[]}'%(int(time.time()*1000)-25*3600*1000))
pr=start('15');b1=json.loads(rq('GET','/rx',None,{'X-SB-Token':TOK})[1])
check('대기 처방이 번호·받은 시각·내용까지 그대로예요',len(b0['list'])>=4 and b1['list']==b0['list'])
check('짓는 중과 다 지은 알림도 그대로예요',b0['st'] and b0['done'] and b1['st']==b0['st'] and b1['done']==b0['done'] and b1['hb']['st']==b0['hb']['st'])
check('읽고 나면 파일을 바로 지워요',not os.path.exists(KP))
s,b=rq('POST','/rx',json.dumps(dict(rec,id='after1',no='')).encode(),{'X-SB-Key':'SECRET1'});check('새 처방은 이어지는 번호를 받아요',json.loads(b)['q']==max(x['q'] for x in b0['list'])+1)
shutil.rmtree(HD);open(HD,'w').write('x')
s,_=rq('POST','/rx',json.dumps(dict(rec,id='failfail')).encode(),{'X-SB-Key':'SECRET1'});check('이력 저장이 실패해도 처방 받기는 200',s==200)
os.remove(HD)
pr.wait(timeout=90)
print('ALL OK' if ok else 'SOME FAIL');sys.exit(0 if ok else 1)
