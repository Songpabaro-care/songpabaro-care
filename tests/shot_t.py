# 💉 완료한 주사 이력(lab/sb-lab.ps1 의 Sh-*): 방 백업·퇴원 기록·지운 카드에서 ✓ 완료한 주사만 이름 없이 모으는지 · 진짜 코드에서 함수를 꺼내 돌려요
# 서버·크롬 불필요. pwsh 7 이 없으면 건너뛰어요 (서버 PC 의 윈도우 PowerShell 5.1 에서는 확인하지 못해요)
import glob,json,os,shutil,subprocess,sys,tempfile,time,zipfile
pw='/tmp/pwsh7/pwsh' if os.path.exists('/tmp/pwsh7/pwsh') else shutil.which('pwsh')
if not pw: print('SKIP (pwsh 없음)');sys.exit(0)
PS=r'''
param([string]$Lab, [string]$Dir, [int]$Snaps)
$ErrorActionPreference = 'Stop'
$t = $null; $e = $null; $ast = [System.Management.Automation.Language.Parser]::ParseFile($Lab, [ref]$t, [ref]$e)
$names = 'NoKey','NowMs','SafeId','Write-Atomic','Sh-Q','Sh-Vals','Sh-Fl','Sh-Is','Sh-Of','Sh-Merge','Sh-Card','Sh-Snap','Sh-First','Sh-Trash','Handle-Discharges','Handle-TrashQ','Daily-Backup'
$f = @($ast.FindAll({ $args[0] -is [System.Management.Automation.Language.FunctionDefinitionAst] }, $true) | Where-Object { $names -contains $_.Name })
if ($f.Count -ne $names.Count) { throw '함수를 못 찾았어요' }
. ([scriptblock]::Create((($f | ForEach-Object { $_.Extent.Text }) -join "`n")))
function Log([string]$m) { Write-Output "LOG $m" | Out-Host }
function ErrTxt($e) { "$e" }
function Send-J { }
function Get-J([string]$p) { $x = Join-Path $Dir (($p -split '/')[-1] + '.q'); if (Test-Path $x) { return $JS.DeserializeObject([IO.File]::ReadAllText($x)) }; return $null }
# 윈도우 전용 JSON 도구 자리를 대신함
$JS = New-Object psobject
$JS | Add-Member ScriptMethod DeserializeObject { param($s) ConvertFrom-Json $s -AsHashtable }
$JS | Add-Member ScriptMethod Serialize { param($o) ConvertTo-Json $o -Compress -Depth 20 }
$ROOM = 'test'; $LISBK = "$Dir/lis"; $SHD = "$Dir/shot-history"; $RXHD = "$Dir/rx-history"; $CHD = "$Dir/chronic"; $DISD = "$Dir/discharge"; $TRD = "$Dir/trash"; $DATA = "$Dir/data"; $CKD = "$Dir/checkup"; $BKD = "$Dir/bk"
Sh-First
for ($i = 0; $i -lt $Snaps; $i++) { Sh-Snap }
Handle-Discharges; Handle-TrashQ; Daily-Backup
'''
ok=True
def check(n,c):
    global ok
    print(('PASS ' if c else 'FAIL ')+n);ok=ok and bool(c)
D=tempfile.mkdtemp(prefix='sbshot')
for x in('lis','discharge','trash','data','bk'): os.makedirs(D+'/'+x)
open(D+'/t.ps1','w',encoding='utf-8-sig').write(PS)
def run(n=1):
    r=subprocess.run([pw,'-NoProfile','-File',D+'/t.ps1','-Lab',os.path.abspath('lab/sb-lab.ps1'),'-Dir',D,'-Snaps',str(n)],capture_output=True,text=True,timeout=60)
    if r.returncode or '⚠' in r.stdout: print(r.stdout[-900:],r.stderr[-900:]);check('오류 없이 돌아요',False)
def rows(no):
    p=f'{D}/shot-history/{no}.jsonl'
    return [json.loads(l) for l in open(p,encoding='utf-8').read().splitlines()] if os.path.exists(p) else []
def cur(no):
    o={}
    for r in rows(no): o[r['id']]=r
    return {k:v for k,v in o.items() if not v.get('undo')}
NOW=int(time.time()*1000);H=3600000
lid=lambda t,s='ab':f'l{t}{s}'
def h(t,s='ab',**k): return {'due':t,'t':t,'by':'가짜직원','lid':lid(t,s),'dev':'PC',**k}
def lg(t,name,s='ab',x='',m='✓'): return {'id':lid(t,s),'at':t,'time':'09:00','d':'2026-12-27','text':f'{m} {name}{x} · 처치: 가짜직원'}
def snap(name,t,cards):
    f=f'{D}/lis/care-{name}.json';json.dump({'care_patients':cards},open(f,'w',encoding='utf-8'),ensure_ascii=False);os.utime(f,(t/1000,t/1000))
CEF='세파졸린 IV 0.45mL (20mg/kg BID)';DEX='덱사메타손 SC 0.07mL (0.1mg/kg SID)'
a,b,c,d=NOW-30*H,NOW-20*H,NOW-10*H,NOW-9*H
card={'id':'p-care-1','name':'초코','owner':'홍길동','chartNo':'00123','bw':5.2,'tasks':[
 {'id':'t1','name':CEF,'h':[h(a),h(b),h(c,skip=True)]},
 {'id':'t2','name':'체온 측정','h':[h(a,'cd')]},{'id':'t3','name':'🧪 CRI 확인 · 푸로세마이드 IV','h':[h(a,'ef')]},
 {'id':'t4','name':'경구약 PO · 프레드니솔론 5mg','h':[h(a,'gh')]},{'id':'t5','name':'IV 카테터 확인','h':[h(a,'ij')]}],
 'logs':[lg(a,CEF),lg(b,CEF,x=' (12/27 09:40 체크)'),lg(d,DEX,'kl'),lg(d,'식이 급여','mn'),lg(c,CEF,m='✕')]}
snap('2026-12-27_10',NOW-8*H,{'k1':card,'k2':{'id':'p-care-2','name':'나비','tasks':[{'id':'z','name':CEF,'h':[h(a)]}]}})
os.makedirs(D+'/rx-history',exist_ok=True)
run()
R=rows('123');C=cur('123')
check('완료한 주사만 3건(처치를 뺐어도 기록 글에서 찾음) · 생략·측정·먹는 약·CRI 확인·카테터는 빠짐',len(R)==3 and set(C)=={lid(a),lid(b),lid(d,'kl')})
check('이름·용량·경로·체중·시각이 그대로',C[lid(d,'kl')]['n']==DEX and C[lid(d,'kl')]['rt']=='SC' and C[lid(a)]['rt']=='IV' and C[lid(a)]['bw']==5.2 and C[lid(b)]['t']==b and C[lid(b)]['n']==CEF and R==sorted(R,key=lambda x:x['t']))
al=open(D+'/shot-history/123.jsonl',encoding='utf-8').read()
check('동물·보호자·직원 이름은 없음',not any(w in al for w in('초코','홍길동','가짜직원')))
check('번호 없는 카드는 안 적음',[os.path.basename(x) for x in glob.glob(D+'/shot-history/*.jsonl')]==['123.jsonl'])
run(1);check('새 백업이 없으면 그대로(두 번 안 적음)',len(rows('123'))==3)
# 시각을 고치고(b), 완료를 취소하고(d), 용량을 바꾼 뒤(지난 기록은 그대로) · Firebase 가 배열로 줄 때
b2=b-H;card2=json.loads(json.dumps(card));card2['tasks'][0]['h'][1]['t']=b2;card2['tasks'][0]['name']='세파졸린 IV 0.9mL (40mg/kg BID)';card2['logs']=[l for l in card2['logs'] if l['id']!=lid(d,'kl')]
snap('2026-12-27_18',NOW-4*H,[None,card2]);run()
C=cur('123');check('시각을 고치면 고친 시각, 취소하면 빠짐, 처치 용량을 나중에 바꿔도 지난 기록은 그때 용량',set(C)=={lid(a),lid(b)} and C[lid(b)]['t']==b2 and C[lid(a)]['n']==CEF)
# 퇴원: 백업에 없던 새 주사도 퇴원 기록에서 · 그 뒤에 처리되는 옛 백업이 취소로 만들지 않음
n=NOW-600000-60000;full=dict(card2);full['tasks']=[{'id':'t9','name':DEX,'h':[h(n,'zz')]}];full['chartNo']=123
json.dump({'p-care-1':full},open(D+'/disq.q','w'));run(0);os.remove(D+'/disq.q')
check('퇴원 기록에서 새 주사 추가',lid(n,'zz') in cur('123') and len(cur('123'))==3)
snap('2026-12-27_20',NOW-3*H,{'k1':card2});run()
check('퇴원보다 옛 백업을 나중에 읽어도 새 주사가 안 사라짐',set(cur('123'))=={lid(a),lid(b),lid(n,'zz')})
# 목록이 길어 오래된 줄이 빠진 것(이틀 넘음)은 취소가 아님
old=NOW-30*24*H;snap('2026-11-28_10',old+H,{'k':{'id':'c9','chartNo':'77','tasks':[{'id':'x','name':DEX,'h':[h(old)]}]}});os.remove(D+'/shot-history/.last')
snap('2026-12-27_22',NOW-2*H,{'k':{'id':'c9','chartNo':'77','tasks':[]}});run(9)
check('오래된 백업(30일)의 주사도 채우고, 목록에서 밀려난 것은 그대로 둠',set(cur('77'))=={lid(old)})
check('처음부터 다시 읽어도 결과가 같음',set(cur('123'))=={lid(a),lid(b),lid(n,'zz')} and cur('123')[lid(b)]['t']==b2)
json.dump({'tr1':{'t':NOW,'kind':'patient','data':{'room':'care','p':{'id':'c5','chartNo':'55','logs':[lg(a,CEF)]}}}},open(D+'/trq.q','w'));run(0)
check('지운 카드의 주사도 남음',set(cur('55'))=={lid(a)})
# 이미 있던 퇴원 기록(처음 켤 때)
os.remove(D+'/shot-history/.first-done3');json.dump({'id':'c6','chartNo':'66','logs':[lg(a,CEF)]},open(D+'/discharge/c6.json','w'));run(0)
check('처음 켤 때 이미 있던 퇴원 기록에서도 채움',set(cur('66'))=={lid(a)})
# SC 를 안 적은 피하수액·조혈 주사 (12/28)
YES=['피하수액 160','피하수액 160mL','피하 수액 (H/S) 160','💧 피하수액 160cc','SC 수액 160','다베포이에틴','다베','에포 0.2mL','Darbepoetin 5mcg','에리스로포이에틴','어리스로포이에틴 0.3mL','Erythropoietin','EPO','Darbepoetin alfa inj 25mcg','Darbepoietin','Darbopoetin SC','Aranesp','Erythropoetin 4000IU/ml','Epoetin alfa','Epokine','수액 SC 100']
NO=['💧 수액 확인','피하수액 확인','피하수액 교육','피하수액 세트 챙기기','수액 교체','세포독심 PO','💧 수액 5mL/hr']
snap('2026-12-27_23',NOW-H,{'k':{'id':'c8','chartNo':'88','tasks':[{'id':f'y{i}','name':n,'h':[h(a+i,'y%d'%i)]} for i,n in enumerate(YES+NO)]}});run(9)
G=cur('88');got={v['n'] for v in G.values()}
check('SC를 안 적은 피하수액·조혈 주사도 남고, 확인·교육·일반 수액은 빠짐',got==set(YES))
check('피하수액은 경로가 비어도 SC로 적음',next(v for v in G.values() if v['n']=='피하수액 160')['rt']=='SC' and next(v for v in G.values() if v['n']=='다베포이에틴')['rt']=='')
# 옛 규칙으로 이미 다 훑은 PC: 새 버전이 켜지면 백업을 처음부터 다시 읽어 빠진 것을 채움 · 있던 것은 두 번 안 적음
keep=[x for x in rows('88') if x['n'] not in('피하수액 160','다베')];open(D+'/shot-history/88.jsonl','w',encoding='utf-8').write(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in keep))
os.remove(D+'/shot-history/.first-done3');n0=len(rows('123'));run(9)
check('전에 훑은 백업도 한 번 다시 읽어 빠진 피하수액을 되찾음(있던 것은 그대로)',{v['n'] for v in cur('88').values()}==set(YES) and len(rows('88'))==len(YES) and len(rows('123'))==n0)
for z in glob.glob(D+'/bk/*.zip'): os.remove(z)
run(0);z=glob.glob(D+'/bk/*.zip');check('하루 백업 zip에 주사 이력이 들어감',z and any('shot-history/123.jsonl' in x.replace('\\','/') for x in zipfile.ZipFile(z[0]).namelist()))
shutil.rmtree(D,ignore_errors=True)
print('ALL PASS' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
