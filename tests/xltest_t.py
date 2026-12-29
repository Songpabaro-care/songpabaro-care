# 🧪 인투벳 엑셀 자동 저장 시험 프로그램(intovet/sbxltest.ps1): 가르쳐 준 단추만 누르는지, 사람이 움직이면 멈추는지, 다른 창이면 안 누르는지, 이름이 안 새는지
#  ⚠ 윈도우 화면(실제 창·마우스·PowerShell 5.1)은 여기서 못 돌려요. 화면을 건드리는 함수는 가짜로 바꿔 순서만 봐요
# 실행: 저장소 폴더에서 python3 tests/xltest_t.py (PowerShell 7 필요)
import json,os,shutil,subprocess,sys,tempfile,zipfile
PW=shutil.which('pwsh') or next((p for p in ('/tmp/pwsh/pwsh','/tmp/pwsh7/pwsh') if os.path.exists(p)),None)
if not PW: print('SKIP pwsh 가 없어요');sys.exit(0)
good=True
def check(n,c,x=''):
    global good
    print(('PASS ' if c else 'FAIL ')+n+('' if c else f' → {str(x)[:700]}'));good=good and bool(c)
F='intovet/sbxltest.ps1';raw=open(F,'rb').read();src=raw.decode('utf-8-sig')
check('한글이 안 깨지게 BOM이 있어요',raw[:3]==b'\xef\xbb\xbf');check('설치 파일(.bat)은 영어만',open('intovet/songpabaro-excel-test.bat','rb').read().isascii())
import re
check('시험 프로그램은 인터넷·케어 노트로 안 보내요',not re.search(r'Invoke-(Web|Rest)|WebClient|firebase|https?://',src,re.I))
T=tempfile.mkdtemp()
def xl(n,s):
    with zipfile.ZipFile(f'{T}/{n}','w') as z: z.writestr('xl/sharedStrings.xml',s)
xl('ros.xlsx','<si><t>고객번호</t></si><si><t>퇴원예정일</t></si>');xl('etc.xlsx','<si><t>수납</t></si>');open(f'{T}/old.xls','wb').write(b'\xd0\xcf\x11\xe0'+b'0'*20);open(f'{T}/h.xls','w').write('<html></html>')
PS=r'''
$ErrorActionPreference='Stop'; $e=$null;$tk=$null;[void][Management.Automation.Language.Parser]::ParseFile("$PWD/intovet/sbxltest.ps1",[ref]$tk,[ref]$e)
. "$PWD/intovet/sbxltest.ps1" -Lib
$cerr=''; try { Add-Type -TypeDefinition $CS -CompilerOptions '/langversion:5' } catch { $cerr="$_" }
function Write-Host { }
function Nap($m){ $script:clk++ ; if($script:clk -eq $script:hAt){$script:hum=$true} }
function Mark{ $script:hum=$false }
function Moved{ $script:hum }
function Get-Tops{ ,@($script:wins | ForEach-Object { $_.h }) }
function Win-Info($h){ $script:all[$h] }
function Get-Kids($h){ ,@($script:kids[$h]) }
function Look($x,$y){ $script:look }
function Click-At($x,$y){ $script:act+="click $x,$y"; foreach($w in $script:pop){$script:wins+=$w}; $true }
function Set-Name($h,$t){ $script:act+="name $h"; $script:base=$t; $script:setok }
function Press-Btn($h){ $script:act+="press $h"; $true }
function Find-File($d,$b){ if($script:file -and ($script:act -match '^press')){ [pscustomobject]@{Length=$script:len;FullName="$d/$b.xlsx"} } }
function Can-Open($f){ $true }
function W($h,$c,$t,$p){ [pscustomobject]@{h=$h;cls=$c;title=$t;procId=$p} }
function K($h,$c,$i,$t){ [pscustomobject]@{h=$h;cls=$c;id=$i;text=$t} }
$btn=[pscustomobject]@{x=5;y=6;root=1;procId=9;type='Button';name='엑셀'}
function Go($pop,$set){ $script:L.Clear();$script:clk=0;$script:hAt=-1;$script:hum=$false;$script:act=@();$script:look=$btn;$script:setok=$true;$script:file=$true;$script:len=100
 $script:all=@{1=(W 1 'WindowsForms10' 'IntoVet - 홍길동가짜' 9);2=(W 2 '#32770' '다른 이름으로 저장' 9);3=(W 3 '#32770' '초코 (홍길동가짜) 퇴원 확인' 9);4=(W 4 '#32770' '다른 이름으로 저장' 77);5=(W 5 '#32770' '열기' 9)}
 $script:kids=@{2=@((K 21 'Edit' 1001 'a'),(K 22 'Button' 1 '저장(&S)'),(K 23 'Button' 2 '취소'));3=@((K 31 'Button' 1 '확인'));4=@((K 41 'Edit' 1001 ''),(K 42 'Button' 1 '저장(&S)'));5=@((K 51 'Edit' 1148 ''),(K 52 'Button' 1 '열기(&O)'))}
 $script:wins=@($script:all[1]);$script:pop=@($pop | Where-Object {$_} | ForEach-Object { $script:all[$_] }); if($set){. $set}
 $r=Try-Save $btn '/x' 'sbtest_1' 3 10; [ordered]@{r=$r;act=@($script:act);log=($script:L -join "`n");got="$($script:got)"} }
$o=[ordered]@{ err=@($e|ForEach-Object{"$_"}); cs=$cerr
 ok=(Go 2); other=(Go 3); alien=(Go 4); open=(Go 5); none=(Go 0)
 h0=(Go 2 {$script:hum=$true}); h1=(Go 2 {$script:hAt=1}); h2=(Go 2 {$script:hAt=2}); h3=(Go 2 {$script:hAt=3})
 diff=(Go 2 {$script:look=[pscustomobject]@{x=5;y=6;root=1;procId=9;type='DataItem';name='초코'}}); admin=(Go 2 {$script:setok=$false}); nofile=(Go 2 {$script:file=$false}); empty=(Go 2 {$script:len=0})
 judge=@((Judge 'Button' '엑셀 저장'),(Judge 'Button' 'Excel'),(Judge 'Button' '퇴원'),(Judge 'Button' '엑셀 삭제'),(Judge 'DataItem' '초코'),(Judge 'Pane' ''),(Judge 'Button' '저장'))
 mask=@((Mask-Title '초코 (홍길동가짜) 저장'),(Mask-Title '홍길동가짜'),(Mask-Title ''),(Mask-El 'DataItem' '홍길동가짜'),(Mask-El 'Button' '엑셀 12345'))
 kind=@('ros.xlsx','etc.xlsx','old.xls','h.xls'|ForEach-Object{File-Kind "$env:TT/$_"}); ros=@((Is-Roster "$env:TT/ros.xlsx"),(Is-Roster "$env:TT/etc.xlsx"))
 into=$(Go 0 | Out-Null; @((Is-Into 1 9),(Is-Into 4 77))) }
$o | ConvertTo-Json -Depth 6 -Compress
'''
r=subprocess.run([PW,'-NoProfile','-NonInteractive','-Command',PS],capture_output=True,text=True,env=dict(os.environ,DOTNET_SYSTEM_GLOBALIZATION_INVARIANT='1',TT=T),timeout=100)
try: D=json.loads(r.stdout.strip().splitlines()[-1])
except Exception: print('FAIL 시험이 돌아감',(r.stdout+r.stderr)[-1500:]);sys.exit(1)
check('문법 오류 없음 · C# 5로도 컴파일',D['err']==[] and D['cs']=='',(D['err'],D['cs']))
A=lambda k:(D[k]['r'],D[k]['act'])
check('가르쳐 준 단추 → 파일 이름 → [저장]만 누르고 끝',A('ok')==('ok',['click 5,6','name 21','press 22']) and D['ok']['got'].endswith('sbtest_1.xlsx'),D['ok'])
check('다른 창(확인 창·열기 창·다른 프로그램의 저장 창)이 뜨면 아무것도 더 안 눌러요',all(A(k)==('other',['click 5,6']) for k in ('other','alien','open')),[D[k] for k in ('other','alien','open')])
check('아무 창도 안 뜨면 멈춰요',A('none')==('nodlg',['click 5,6']),D['none'])
check('시작 전에 사람이 움직이면 하나도 안 눌러요',A('h0')==('human',[]),D['h0'])
check('도는 중에 움직이면 그 자리에서 멈춰요',[A('h1'),A('h2'),A('h3')]==[('human',['click 5,6']),('human',['click 5,6']),('human',['click 5,6','name 21'])],[D['h1'],D['h2'],D['h3']])
check('가르쳐 준 자리의 단추가 달라졌으면 안 눌러요',A('diff')==('moved',[]),D['diff'])
check('파일 이름이 안 들어가면 저장을 안 눌러요',A('admin')==('name',['click 5,6','name 21']),D['admin'])
check('파일이 없거나 비어 있으면 됐다고 안 해요',D['nofile']['r']==D['empty']['r']=='nofile',D['empty'])
check('퇴원·삭제 단추와 표의 칸은 안 눌러요 · 이름을 모르면 물어봐요',D['judge']==['ok','ok','no','no','no','ask','ask'],D['judge'])
check('결과 글에 환자·보호자 이름이 안 나와요','홍길동' not in json.dumps([D[k]['log'] for k in ('ok','other','alien','open')],ensure_ascii=False) and not [m for m in D['mask'] if '홍길동' in m or '초코' in m or '12345' in m],(D['mask'],D['other']['log']))
check('파일 종류와 입원/호텔 명단인지 알아봐요',D['kind']==['xlsx','xlsx','xls','other'] and D['ros']==[True,False],(D['kind'],D['ros']))
check('인투벳 창인지 확인해요',D['into']==[True,False],D['into'])
print('errors []' if good else 'SOME FAILED');sys.exit(0 if good else 1)
