# 📖 처방전 읽기(rx/sb-rx.ps1)의 포트 듣기: 업데이트를 확인하는 동안 나온 처방도 안 놓치고, 새 버전으로는 조용할 때만 다시 켜는지
# 실행: 저장소 폴더에서 python3 tests/rxport_t.py (pwsh 필요, 없으면 건너뜀) · 가짜 포트(pty)와 가짜 서버 · 처방 내용은 모두 지어낸 것
import os,pty,tty,time,json,shutil,subprocess,sys,tempfile,threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
pw='/tmp/pwsh7/pwsh' if os.path.exists('/tmp/pwsh7/pwsh') else shutil.which('pwsh')
if not pw: print('SKIP pwsh 없음'); sys.exit(0)
ok=True
def check(n,c,x=''):
    global ok
    print(('PASS ' if c else 'FAIL ')+n+('' if c else ' → '+str(x)[:600]));ok=ok and bool(c)
W=tempfile.mkdtemp();GOT=[];HB=[];UP=[];NEW=[b''];SLOW=[6]
class H(BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def do_GET(s):
        UP.append(time.time());time.sleep(SLOW[0]);b=NEW[0];s.send_response(200);s.send_header('Content-Length',str(len(b)));s.end_headers();s.wfile.write(b)
    def do_POST(s):
        b=s.rfile.read(int(s.headers['Content-Length']));(HB if s.path.endswith('/hb') else GOT).append((time.time(),json.loads(b),s.headers.get('X-SB-Key')))
        s.send_response(200);s.send_header('Content-Length','8');s.end_headers();s.wfile.write(b'{"ok":1}')
srv=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start();U='http://127.0.0.1:%d'%srv.server_port
# 시험용으로 주소·기다리는 시간만 짧게 (한 시간 → 12초, 20초 → 4초)
s=open('rx/sb-rx.ps1',encoding='utf-8-sig').read()
for a,b in (("https://songpabaro-care.github.io/songpabaro-care/rx/sb-rx.ps1",U+'/new'),("$buf.Length -eq 0 -and ((Get-Date) - $script:LASTUPD).TotalMinutes -ge 60","$buf.Length -eq 0 -and ((Get-Date) - $script:LASTUPD).TotalSeconds -ge 12"),("$last).TotalSeconds -gt 20","$last).TotalSeconds -gt 4")):
    assert s.count(a)==1,a;s=s.replace(a,b)
f=W+'/sb-rx.ps1';open(f,'w',encoding='utf-8-sig',newline='').write(s);NEW[0]=open(f,'rb').read();os.utime(f,(1,1))
# 다시 켜기(powershell 부르기)는 적어 두기만
os.mkdir(W+'/bin');open(W+'/bin/powershell','w').write('#!/bin/sh\ndate +%%s >> %s/restart\n'%W);os.chmod(W+'/bin/powershell',0o755)
m,sl=pty.openpty();tty.setraw(m);tty.setraw(sl)
def rx(no,n=1):
    L=['처 방 전','==========','동물 번호 : '+no,'고객 이름 : 가나다','축     종 : Canine','몸 무 게  : 5 KG','Unit Qty Qty_T EA Dy Tt RT']
    for i in range(n): L+=['Fakecef %dmg'%(i+1),'  mg/kg 20 100 0.2 2 2 PO']
    return b'\x1b@'+('\n'.join(L)+'\n처방일 : 2026년 12월 20일 18시 20분 52초\n').encode('cp949')+b'\x1bi'
env=dict(os.environ,PATH=W+'/bin:'+os.environ['PATH'],APPDATA=W,DOTNET_SYSTEM_GLOBALIZATION_INVARIANT='1',NO_PROXY='127.0.0.1',no_proxy='127.0.0.1')
pr=subprocess.Popen([pw,'-NoProfile','-File',f,'-Port',os.ttyname(sl),'-Send',U+'/rx','-Key','K1'],stdout=open(W+'/out','w'),stderr=subprocess.STDOUT,env=env)
def wait(fn,t):
    e=time.time()+t
    while time.time()<e:
        if fn(): return True
        time.sleep(.1)
    return False
try:
    check('켤 때 새 버전을 먼저 확인하고 포트를 열어요',wait(lambda:HB,30) and len(UP)==1 and HB[0][1]['st']=='ok' and HB[0][2]=='K1',open(W+'/out').read())
    os.write(m,rx('7001'));check('처방이 서버 PC로 가요',wait(lambda:GOT,10) and GOT[0][1]['no']=='7001' and GOT[0][2]=='K1',GOT)
    check('한 시간마다 확인해요(시험은 12초)',wait(lambda:len(UP)==2,20));NEW[0]=NEW[0]+b'\r\n# new\r\n'
    big=rx('7002',60);os.write(m,big[:3000]);time.sleep(1);os.write(m,big[3000:])   # 답이 6초 걸리는 동안 나온 긴 처방
    check('확인하는 동안 나온 긴 처방도 온전히 읽어요',wait(lambda:len(GOT)==2,15) and GOT[1][1]['no']=='7002' and len(GOT[1][1]['items'])==60,[(g[1]['no'],len(g[1]['items'])) for g in GOT])
    SLOW[0]=0
    if open(f,'rb').read()!=NEW[0]: wait(lambda:len(UP)>=3,20)
    check('새 버전을 받아 두어요',wait(lambda:open(f,'rb').read()==NEW[0],8))
    t0=time.time();k=0
    while time.time()-t0<6: k+=1;os.write(m,rx(str(7100+k)));time.sleep(2)
    check('처방이 계속 나오는 동안에는 다시 켜지 않아요',not os.path.exists(W+'/restart') and pr.poll() is None)
    check('조용해지면 다시 켜요 · 그 앞의 처방은 모두 보냈어요',wait(lambda:os.path.exists(W+'/restart'),20) and wait(lambda:pr.poll() is not None,5) and [g[1]['no'] for g in GOT[2:]]==[str(7101+i) for i in range(k)],[g[1]['no'] for g in GOT])
    # 새로 켜진 쪽: 방금 받은 새 버전이면 또 확인하지 않고 바로 포트를 열어요
    n=len(UP);h=len(HB);SLOW[0]=6;t0=time.time();pr=subprocess.Popen([pw,'-NoProfile','-File',f,'-Port',os.ttyname(sl),'-Send',U+'/rx','-Key','K1'],stdout=open(W+'/out2','w'),stderr=subprocess.STDOUT,env=env)
    check('다시 켜진 뒤에는 바로 포트를 열어요',wait(lambda:len(HB)>h,10) and len(UP)==n,(len(UP),n))
finally:
    if pr.poll() is None: pr.kill()
    if not ok: print(open(W+'/out').read()[-1500:])
    shutil.rmtree(W,ignore_errors=True)
print('ALL OK' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
