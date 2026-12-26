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
print('ALL OK' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
