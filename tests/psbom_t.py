# 🪟 서버 PC 프로그램(.ps1)은 Windows PowerShell 5.1이 읽어요: 한글이 들어 있으면 파일 맨 앞에 UTF-8 BOM이 있어야 해요
# (없으면 한글이 깨져 "문자열에 종결자가 없습니다" 문법 오류로 아예 안 켜져요 — sb-recv.ps1에서 실제로 겪음)
# 실행: 저장소 폴더에서 python3 tests/psbom_t.py
import glob,sys
ok=True
for f in sorted(glob.glob('**/*.ps1',recursive=True)):
    b=open(f,'rb').read();na=any(c>127 for c in b);bom=b.startswith(b'\xef\xbb\xbf')
    good=bom or not na
    print(('PASS ' if good else 'FAIL ')+f+(' (BOM)' if bom else ' (ASCII만)' if not na else ' · 한글이 있는데 BOM이 없어요'))
    ok=ok and good
# 함수 이름이 PowerShell 기본 별명과 같으면 함수 대신 그 명령이 돌아요 (12/29: 읽기 함수 이름이 Rd 라서 읽을 파일이 지워졌어요 — 시험 중에 잡음)
import re
AL=set('''ac asnp cat cd chdir clc clear clhy cli clp cls clv cnsn compare copy cp cpi cpp curl cvpa dbp del diff dir dnsn ebp echo epal epcsv epsn erase etsn exsn fc fl foreach ft fw gal gbp gc gci gcm gcs gdr ghy gi gjb gl gm gmo gp gps gpv group gsn gsnp gsv gu gv gwmi h history icm iex ihy ii ipal ipcsv ipmo ipsn irm ise iwmi iwr kill lp ls man md measure mi mount move mp mv nal ndr ni nmo npssc nsn nv ogv oh popd ps pushd pwd r rbp rcjb rcsn rd rdr ren ri rjb rm rmdir rmo rni rnp rp rsn rsnp rujb rv rvpa rwmi sajb sal saps sasv sbp sc select set shcm si sl sleep sls sort sp spjb spps spsv start sujb sv swmi tee trcm type wget where wjb write'''.split())
bad=[f+' · '+n for f in glob.glob('**/*.ps1',recursive=True) for n in re.findall(r'(?im)\bfunction\s+([\w-]+)',open(f,encoding='utf-8-sig',errors='replace').read()) if n.lower() in AL]
print('FAIL 명령 별명과 같은 함수 이름: '+', '.join(bad) if bad else 'PASS 명령 별명과 같은 함수 이름 없음');ok=ok and not bad
print('ALL OK' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
