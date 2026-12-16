# 서버 PC(lab/sb-lab.ps1)가 labx/방/번호 로 쓰는 응답은 모두 자식 n 을 같이 보내야 해요 (Firebase 규칙: newData.hasChild('n')) · 파일 글자만 검사, 서버 불필요
import re,sys
s=open('lab/sb-lab.ps1',encoding='utf-8-sig').read()
bad=[]
def blk(prefix):
    i=s.index("\"$rk\" -like '%s'"%prefix); j=s.index("continue",i); return s[i:j]
for pre in ('dis-*','tr-*'):
    b=blk(pre)
    if "$body['n']" not in b: bad.append(pre+' 응답에 n 없음')
    if b.index("$body['n']")<b.index("$body['rec']") : bad.append(pre+' n 이 rec 판단보다 앞')
for pre in ('st-*','dp-*'):
    b=blk(pre)
    if not re.search(r'"n":|\bn\s*=',b+s[s.index('function Handle-StatusReq'):s.index('function Handle-Photos')]): bad.append(pre+' n 없음')
print('FAIL' if bad else 'OK',bad)
sys.exit(1 if bad else 0)
