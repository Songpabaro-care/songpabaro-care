# 🧪 검사 결과 프로그램(lis/sb-lis.ps1): 인터넷이 끊긴 사이 온 결과도 나중에 처리, 재검 알림, 날짜가 바뀐 뒤 첫 결과, 이름 찾기 트래픽, 답이 없는 서버
# 실행: 저장소 폴더에서 python3 tests/lisq_t.py (pwsh 필요, 없으면 건너뜀) · 번호·이름은 모두 지어낸 것
import json,os,shutil,subprocess,sys,tempfile,threading,time
from urllib.parse import unquote,urlparse,parse_qs
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
pw='/tmp/pwsh7/pwsh' if os.path.exists('/tmp/pwsh7/pwsh') else shutil.which('pwsh')
if not pw: print('SKIP pwsh 없음'); sys.exit(0)
C={"a":{"id":"a","name":"초코","chartNo":"111"},"b":{"id":"b","name":"나비","chartNo":"0222"}};K={"k":{"id":"k","name":"두부","chartNo":"333"}}
REQ=[];MODE={'idx':True}
class H(BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def go(s):
        u=urlparse(s.path);p=unquote(u.path);q=parse_qs(u.query);n=int(s.headers.get('Content-Length') or 0);b=s.rfile.read(n);code=200;v=None
        if p.startswith('/hang'): time.sleep(40)
        room=[x for x in ('care_patients','checkup_patients') if p.endswith(x+'.json')]
        if room:
            full=C if room[0][1]=='a' else K
            if 'orderBy' in q:
                if not MODE['idx']: code=400;v={"error":"Index not defined, add \".indexOn\": \"chartNo\""}
                else: v={k:x for k,x in full.items() if '"%s"'%x['chartNo']==q['equalTo'][0]}
                REQ.append('idx')
            else: v=full;REQ.append('full')
        r=json.dumps(v).encode()
        try: s.send_response(code);s.send_header('Content-Type','application/json');s.send_header('Content-Length',str(len(r)));s.end_headers();s.wfile.write(r)
        except OSError: pass
    do_GET=do_PUT=do_PATCH=do_POST=do_DELETE=go
srv=ThreadingHTTPServer(('127.0.0.1',0),H);srv.daemon_threads=True;threading.Thread(target=srv.serve_forever,daemon=True).start();U='http://127.0.0.1:%d'%srv.server_port
W=tempfile.mkdtemp()
HEAD='''param([string]$Src,[string]$Dir,[string]$Fake)
$ErrorActionPreference='Stop';$DIR=$Dir;$LOGF=Join-Path $DIR 'log.txt';$Diag=$false;$ROOM='r';$DB=$Fake;$seen=@{}
$ast=[System.Management.Automation.Language.Parser]::ParseFile($Src,[ref]$null,[ref]$null)
foreach($f in $ast.FindAll({param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst]},$false)){ if($f.Name -in @('Log','NowMs','UnitKey','ErrTxt','Fb','NoKey','PetName','Handle','Hq-Save','Hq-Load','Hq-Add','Hq-Run','Is-New','LogFiles','Tail-Logs','Parse-LogText','Decode')){ . ([scriptblock]::Create($f.Extent.Text)) } }
foreach($s in $ast.EndBlock.Statements){ if($s.Extent.Text -match '^\\$(UN|LRX|IDRX|HQF|script:LPOS|script:LUNIT|script:HQ|script:QUIET|script:HAGAIN) ='){ . ([scriptblock]::Create($s.Extent.Text)) } }
function Get-Tok { return 'TOK' }; function Stk-Raw { }; function Lab-Feed { }
function Ck([string]$n,$c){ if($c){ "PASS $n" }else{ "FAIL $n" } }
'''
PART={
'q':'''$script:EV=@(); function Ev($a,$b,$c){ $script:EV+=$b }; $script:DOWN=$true; $real=${function:Fb}
function Fb([string]$m,[string]$p,$b){ if($script:DOWN){ throw 'net' }; $script:CALL+="$m $p|"; if($p -like '*/orders'){ return [pscustomobject]@{ o1=[pscustomobject]@{ chart='111'; pname='초코'; an=@('NX700'); parts=[pscustomobject]@{ lab=[pscustomobject]@{ s='new' } } } } }; if($script:BADPUT -and $m -eq 'Put'){ throw 'put' } }
function PetName($i){ return '이름' }
Hq-Add 'FDC_NX700' '111' ''; Hq-Add 'BC-2800' '222' '10:00:00'
$e=0; try{ Hq-Run }catch{ $e++ }; try{ Hq-Run }catch{ $e++ }
Ck '끊긴 동안에는 결과를 줄에 남겨 둬요' ($e -eq 2 -and $script:HQ.Count -eq 2 -and (Test-Path $HQF))
$script:HQ.Clear(); Hq-Load; Ck '다시 켜져도 이어받아요(기계·번호·시각)' ($script:HQ.Count -eq 2 -and $script:HQ[1].u -eq 'BC-2800' -and $script:HQ[1].id -eq '222' -and $script:HQ[1].tm -eq '10:00:00')
$script:DOWN=$false; Hq-Run
Ck '연결되면 모두 처리하고 줄을 비워요' ($script:HQ.Count -eq 0 -and -not (Test-Path $HQF) -and $script:CALL -match 'Put rooms/r/orders/o1/parts/lab' -and $script:EV.Count -eq 2)
Hq-Add 'FDC_NX700' '111' ''; $script:CALL=''; Hq-Run; Ck '3분 안에 또 온 같은 결과는 한 번만' ($script:CALL -notmatch 'rcnt')
$script:RECENT.Clear(); $script:BADPUT=$true; Hq-Add 'FDC_NX700' '111' ''; try{ Hq-Run }catch{}; Ck '적다가 실패한 결과는 두 번 세지 않게 다시 안 해요' ($script:HQ.Count -eq 0)
$script:BADPUT=$false; $script:HQ.Add(@{t=(NowMs)-7300000;u='FDC_NX700';id='9';tm=''}) | Out-Null; $script:CALL=''; Hq-Run; Ck '2시간 지난 것은 버려요' ($script:HQ.Count -eq 0 -and -not $script:CALL)
Ck '시각 없는 원문: 처음은 새 결과' (Is-New 'NX' '' '' '5'); Ck '바로 또 오면 같은 결과' (-not (Is-New 'NX' '' '' '5'))
$script:QUIET['NX|||5']=(Get-Date).AddMinutes(-15); Ck '15분 뒤도 같은 결과' (-not (Is-New 'NX' '' '' '5'))
$script:QUIET['NX|||5']=(Get-Date).AddMinutes(-21); Ck '20분 넘게 조용했다가 오면 재검' (Is-New 'NX' '' '' '5')
Ck '시각이 있는 줄은 예전처럼 시각으로' ((Is-New 'A' 'd' '1' '5') -and -not (Is-New 'A' 'd' '1' '5') -and (Is-New 'A' 'd' '2' '5'))''',
'log':'''$LOGDIRS=@((Join-Path $DIR 'lg')); New-Item -ItemType Directory $LOGDIRS[0] | Out-Null; $d=(Get-Date).ToString('dd'); $f=Join-Path $LOGDIRS[0] "$d.Log"
Ck '아직 기록 파일이 없을 때' (@(Tail-Logs -init).Count -eq 0)
$ln='[10:00:00] 자료 Unit[FDC_NX700] Date[2026-01-01][10:00:00] ID[111]'; [IO.File]::WriteAllText($f,$ln+"`n"); $r=@(Tail-Logs)
Ck '새로 생긴 오늘 파일의 첫 결과를 읽어요' ($r.Count -eq 1 -and $r[0].id -eq '111'); Ck '같은 줄을 또 읽지 않아요' (@(Tail-Logs).Count -eq 0)
[IO.File]::AppendAllText($f,($ln -replace '111','222')+"`n"); $r=@(Tail-Logs); Ck '그다음 줄만 이어 읽어요' ($r.Count -eq 1 -and $r[0].id -eq '222')
$script:LPOS=@{}; Ck '켤 때 이미 있던 내용은 안 읽어요' (@(Tail-Logs -init).Count -eq 0 -and @(Tail-Logs).Count -eq 0)
$script:LPOS=@{}; function Get-Item($p){ [pscustomobject]@{ Length=(New-Object IO.FileInfo $p).Length; CreationTime=(Get-Date).AddHours(-5) } }; Ck '오래된 파일이 이제야 보이면 지난 결과를 쏟아내지 않아요' (@(Tail-Logs).Count -eq 0)''',
'name':'''"N1 $(PetName '00111')"; "N1 $(PetName '111')"; "N2 $(PetName '333')"; "N3 $(PetName '222')"; "N4 [$(PetName '999')]"; "N4 [$(PetName '999')]"''',
'hang':'''$DB=$Fake+'/hang'; $t=Get-Date; $e=''; try{ Fb 'Get' 'x' $null }catch{ $e='x' }; $s=((Get-Date)-$t).TotalSeconds; Ck '답이 없는 서버는 20초 뒤 포기해요' ($e -and $s -lt 28)'''}
def run(k,sub=''):
    d=W+'/'+k+sub;os.mkdir(d);f=d+'/h.ps1';open(f,'w',encoding='utf-8-sig').write(HEAD+PART[k])
    r=subprocess.run([pw,'-NoProfile','-File',f,'-Src',os.path.abspath('lis/sb-lis.ps1'),'-Dir',d,'-Fake',U],capture_output=True,text=True,timeout=90,env=dict(os.environ,DOTNET_SYSTEM_GLOBALIZATION_INVARIANT='1',NO_PROXY='127.0.0.1',no_proxy='127.0.0.1'));return r
bad=0
def check(n,c,x=''):
    global bad
    print(('PASS ' if c else 'FAIL ')+n+('' if c else ' → '+str(x)[:500]));bad+=not c
try:
    hang={};th=threading.Thread(target=lambda:hang.update(r=run('hang')));th.start()
    for k,n in (('q',11),('log',6)):
        r=run(k);print('\n'.join(l for l in r.stdout.split('\n') if l[:5] in('PASS ','FAIL ')));good=r.stdout.count('PASS ')==n and 'FAIL ' not in r.stdout and r.returncode==0
        if not good: bad+=1;print('FAIL',k,r.stdout[-600:],r.stderr[-900:])
    want=['N1 초코','N1 초코','N2 두부','N3 나비','N4 []','N4 []']
    r=run('name');got=[l for l in r.stdout.split('\n') if l[:1]=='N'];check('이름 찾기: 앞자리 0·검진 카드·없는 번호',got==want,(got,r.stderr))
    check('이름 여섯 번에 전체 목록은 입원·검진 한 번씩만',REQ.count('full')==2,REQ)
    REQ.clear();MODE['idx']=False;r=run('name','2');got=[l for l in r.stdout.split('\n') if l[:1]=='N'];check('색인이 없어도 이름은 같고, 전체 목록은 한 번씩만',got==want and REQ.count('full')==2 and REQ.count('idx')<=2,(got,REQ,r.stderr))
    th.join();print(hang['r'].stdout.strip());bad+='PASS ' not in hang['r'].stdout
finally: shutil.rmtree(W,ignore_errors=True)
print('ALL OK' if not bad else 'SOME FAILED');sys.exit(1 if bad else 0)
