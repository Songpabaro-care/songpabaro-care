# 🔐 인증서 바꾸기(lab/sb-cert.ps1 의 Bind): 새 인증서가 멀쩡할 때만 바꾸고, 안 되면 쓰던 것으로 되돌리는지 (netsh 와 인증서 저장소는 흉내)
# 실행: 저장소 폴더에서 python3 tests/cert_t.py
import subprocess,os,shutil,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
pw='/tmp/pwsh7/pwsh' if os.path.exists('/tmp/pwsh7/pwsh') else shutil.which('pwsh')
if not pw: print('SKIP pwsh 없음'); sys.exit(0)
src=open('lab/sb-cert.ps1',encoding='utf-8-sig').read().replace('\r\n','\n');i=src.index('function Bound-Hash');fn=src[i:src.index('\ntry {\n',i)]
OLD='a'*40;NEW='b'*40
def run(a):
    bound,cert,bad=a
    ps='''$ErrorActionPreference='Stop';$IPPORT='x';$APPID='y';$script:B='%s';$script:D=0;$CERT=%s;$BAD='%s'
function Log($m){ Write-Host "LOG $m" }
function netsh { if($args[1] -eq 'show'){ "Certificate Hash : $($script:B)" } elseif($args[1] -eq 'delete'){ $script:D++; $script:B='' } else { $h="$($args[4])" -replace '.*=',''; if($h -ne $BAD){ $script:B=$h } else { 'error 1312' } } }
function Get-Item { $CERT }
'''%(bound,cert,bad)+fn+"\ntry { Bind '"+NEW.upper()+"' } catch { \"ERR $($_.Exception.Message)\" }\n\"END $($script:B) $($script:D)\""
    f=tempfile.mktemp(suffix='.ps1');open(f,'w',encoding='utf-8-sig').write(ps);r=subprocess.run([pw,'-NoProfile','-File',f],capture_output=True,text=True,timeout=60);os.remove(f);return r.stdout+r.stderr
C=lambda key='$true',end=60,st=-1:"([pscustomobject]@{HasPrivateKey=%s;NotAfter=(Get-Date).AddDays(%d);NotBefore=(Get-Date).AddDays(%d)})"%(key,end,st)
T=[('새 인증서가 멀쩡하면 바꿔요',(OLD,C(),''),lambda r:f'END {NEW} 1' in r and 'ERR' not in r),
 ('이미 묶여 있으면 그대로',(NEW,C(),''),lambda r:f'END {NEW} 0' in r and '이미' in r)]
T+=[(n+' 쓰던 것을 건드리지 않아요',(OLD,c,''),lambda r:f'END {OLD} 0' in r and 'ERR' in r) for n,c in (('저장소에 없으면','$null'),('개인 키가 없으면',C('$false')),('만료됐으면',C(end=0)),('아직 시작 전이면',C(st=2)))]
T+=[('묶기에 실패하면 쓰던 것으로 되돌려요',(OLD,C(),NEW),lambda r:f'END {OLD} 2' in r and 'ERR 묶기 실패' in r and '되돌렸어요' in r),
 ('처음 설치(묶인 것 없음)도 돼요',('',C(),''),lambda r:f'END {NEW} 1' in r and 'ERR' not in r)]
ok=True
with ThreadPoolExecutor(3) as ex:
    for (n,_,f),r in zip(T,ex.map(run,[t[1] for t in T])):
        c=f(r);ok=ok and c;print(('PASS ' if c else 'FAIL ')+n+('' if c else ' → '+r[:400]))
print('ALL OK' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
