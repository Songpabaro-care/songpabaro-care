# 🧾 인투벳 화면 읽기 프로그램(intovet/splan.ps1)을 가짜 인투벳 창·가짜 클립보드로 실제로 돌려 봄
#  ① 차트 번호·이름 ② 🔑 창 맨 아래 줄에서 로그인한 사람 글자 ③ 케어 노트가 복사를 마치면 인투벳을 앞으로 ④ 예전 방식(SBMODE:id, Plan)이 그대로인지
#  ⚠ 윈도우 전용 부분(실제 창 찾기, 글자 인식, PowerShell 5.1)은 여기서 못 돌려요 · 문법(PowerShell, C# 5)만 봐요
# 실행: 저장소 폴더에서 python3 tests/splan_t.py  (PowerShell 7 필요: PATH 의 pwsh 또는 /tmp/pwsh/pwsh)
import json,os,shutil,subprocess,sys,tempfile
PW=shutil.which('pwsh') or next((p for p in ('/tmp/pwsh/pwsh','/tmp/pwsh7/pwsh') if os.path.exists(p)),None)
if not PW: print('SKIP pwsh 가 없어요');sys.exit(0)
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','intovet','splan.ps1')
TMPD=tempfile.gettempdir();ENV=dict(os.environ,TEMP=os.environ.get('TEMP') or TMPD,DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=os.environ.get('DOTNET_SYSTEM_GLOBALIZATION_INVARIANT','1'))
ok=True
def check(n,c,x=''):
    global ok
    print(('PASS ' if c else 'FAIL ')+n+('' if c else f'  ← {x}'))
    if not c: ok=False
STUB=r'''
using System; using System.Collections.Generic;
namespace System.Windows.Automation {
  public class Condition { public static readonly Condition TrueCondition = new Condition(); }
  public class PropertyCondition : Condition { public PropertyCondition(object p, object v) { } }
  public class ControlType { public static readonly ControlType Window = new ControlType(); }
  [Flags] public enum TreeScope { Element = 1, Children = 2, Descendants = 4 }
  public struct Box { public double X, Y, Width, Height; public bool IsEmpty { get { return Width == 0; } } }
  public class Info { public string Name = ""; public long NativeWindowHandle; public Box BoundingRectangle; }
  public class AutomationElement {
    public static readonly object ControlTypeProperty = new object(); public static AutomationElement RootElement = new AutomationElement();
    public static Dictionary<long, AutomationElement> H = new Dictionary<long, AutomationElement>();
    public Info Current = new Info(); public List<AutomationElement> Kids = new List<AutomationElement>();
    public AutomationElement Add(string n, long h) { var e = new AutomationElement(); e.Current.Name = n; e.Current.NativeWindowHandle = h; Kids.Add(e); if (h != 0) H[h] = e; return e; }
    void All(List<AutomationElement> L) { foreach (var k in Kids) { L.Add(k); k.All(L); } }
    public List<AutomationElement> FindAll(TreeScope s, Condition c) { if (s == TreeScope.Children) return Kids; var L = new List<AutomationElement>(); All(L); return L; }
    public static AutomationElement FromHandle(IntPtr h) { AutomationElement e; if (!H.TryGetValue(h.ToInt64(), out e)) throw new Exception("no element"); return e; }
  }
}
public static class SbNote { public static void Pop(string t, string d, bool g, int l, int top, int r, int b) { SbPl.Notes.Add((g ? "✔ " : "⚠ ") + t + " / " + d + " @" + (r - l)); SbPl.Order.Add("알림"); if (SbPl.Boom) throw new Exception("boom"); } }
/* 그림 도구 껍데기 (리눅스엔 System.Drawing 이 없어서 시험용 복사본에서만 이름을 SbFake 로 바꿔 부름): 맨 아래 줄을 어디서 얼마나 잘라 붙이는지만 적어 둠 */
namespace SbFake {
  public enum GraphicsUnit { World, Display, Pixel } public class Color { public static readonly Color White = new Color(); }
  public class Rectangle { public int X, Y, Width, Height; public Rectangle(int x, int y, int w, int h) { X = x; Y = y; Width = w; Height = h; } }
  public class Bitmap : IDisposable { public int Width, Height; public Bitmap(int w, int h) { Width = w; Height = h; } public void Save(string p, object f) { System.IO.File.WriteAllText(p, "x"); SbPl.Log.Add("그림 " + Width + "x" + Height); } public void Dispose() { } }
  public class Graphics : IDisposable { public float DpiY = 96; public string InterpolationMode = ""; public static Graphics FromHwnd(IntPtr h) { return new Graphics(); } public static Graphics FromImage(Bitmap b) { return new Graphics(); }
    public void Clear(Color c) { } public void DrawImage(Bitmap b, Rectangle d, Rectangle s, GraphicsUnit u) { SbPl.Cuts.Add(s.X + "," + s.Y + "," + s.Width + "," + s.Height + ">" + d.X + "," + d.Y + "," + d.Width + "," + d.Height); } public void Dispose() { } }
}
namespace SbFake.Imaging { public class ImageFormat { public static readonly ImageFormat Png = new ImageFormat(); } }
public static class SbPl {
  public static List<string> Notes = new List<string>(), Order = new List<string>(); public static bool Boom = false, HasPip = false; public const long SMALL = 250;
  public static IntPtr Pip() { return HasPip ? (IntPtr)SMALL : IntPtr.Zero; }
  public static List<string> Cuts = new List<string>();
  public const long IV = 100, CARE = 200; public static long Fg = 300; public static uint Seq = 7; public static bool Ic = false, HasCare = true;
  public static List<string> Log = new List<string>(); public static Dictionary<long, string> T = new Dictionary<long, string>(); public static List<IntPtr> L = new List<IntPtr>();
  static string Nm(IntPtr h) { return h.ToInt64() == IV ? "인투벳" : h.ToInt64() == CARE ? "케어노트" : h.ToInt64() == SMALL ? "작은채팅창" : h.ToString(); }
  public static bool SetProcessDPIAware() { return true; } public static bool IsIconic(IntPtr h) { return Ic && h.ToInt64() == IV; }
  public static bool ShowWindow(IntPtr h, int c) { Log.Add("펼침:" + Nm(h)); return true; }
  public static bool SetForegroundWindow(IntPtr h) { Fg = h.ToInt64(); Log.Add(Nm(h)); Order.Add(Nm(h)); return true; }
  public static IntPtr GetForegroundWindow() { return (IntPtr)Fg; } public static uint GetClipboardSequenceNumber() { return Seq; }
  public static void keybd_event(byte v, byte s, uint f, UIntPtr e) { }
  public static int[] Rect(IntPtr h) { return h.ToInt64() == IV ? new int[] { 0, 0, 1920, 1040 } : new int[] { 0, 1016, 1920, 1040 }; }
  public static bool IsChild(IntPtr p, IntPtr c) { return p.ToInt64() == 501 && c.ToInt64() == 502; }
  public static int Foot(IntPtr h) { return 1040; } public static IntPtr[] Low(IntPtr h, int hi) { return L.ToArray(); }
  public static string Txt(IntPtr h) { string s; return T.TryGetValue(h.ToInt64(), out s) ? s : ""; }
  public static SbFake.Bitmap Cap(IntPtr h) { Log.Add("화면찍기"); return new SbFake.Bitmap(1920, 1040); }
  public static IntPtr Find(string part, string not) { return part == "케어 노트" && HasCare ? (IntPtr)CARE : IntPtr.Zero; }
}
'''
RUN=r'''
param($Script, $Cfg, $Stub, $Out)
Microsoft.PowerShell.Utility\Add-Type -TypeDefinition (Get-Content $Stub -Raw)
$global:FAKE = Get-Content $Cfg -Raw | ConvertFrom-Json
$R = [System.Windows.Automation.AutomationElement]::RootElement
if ($global:FAKE.lis) { [void]$R.Add('IntoVET_LIS', 90) }
if ($global:FAKE.iv) { $w = $R.Add('IntoVet GE - 가짜병원', 100); foreach ($n in $global:FAKE.names) { [void]$w.Add($n, 0) }
  # 맨 아래 줄: 글자 값(txt) 또는 칸들의 이름(kids)
  if ($null -ne $global:FAKE.txt) { [SbPl]::L.Add([IntPtr]501); [SbPl]::T[501] = $global:FAKE.txt; $b = $w.Add('', 501); foreach ($n in $global:FAKE.kids) { [void]$b.Add($n, 0) }
    if ($global:FAKE.sub) { [SbPl]::L.Add([IntPtr]502); [SbPl]::T[502] = $global:FAKE.sub; [void]$b.Add('', 502) } } }
[SbPl]::Ic = [bool]$global:FAKE.min; [SbPl]::HasCare = -not $global:FAKE.nocare; [SbPl]::HasPip = [bool]$global:FAKE.small; [SbPl]::Boom = [bool]$global:FAKE.boom
$global:CB = $global:FAKE.clip; $global:T = 0; $global:PLAN = ''; $global:RD = 0; $global:ANS = 0
function global:Invoke-WebRequest { [CmdletBinding()] param([switch]$UseBasicParsing, [int]$TimeoutSec, [string]$Uri, [string]$OutFile) Copy-Item $global:FAKE.new $OutFile -Force }
function global:Add-Type { param([string[]]$AssemblyName, [string[]]$ReferencedAssemblies, [string]$TypeDefinition) }
function global:Get-Clipboard { [CmdletBinding()] param([switch]$Raw) $global:CB }
function global:Set-Clipboard { [CmdletBinding()] param([AllowNull()]$Value) $global:CB = "$Value"; [SbPl]::Seq += 2 }
# 가짜 케어 노트: 초점이 있는 창(작은 채팅창 또는 큰 창)에서 0.25초마다 클립보드를 보고, 결과를 읽으면 답을 씀
function global:Start-Sleep { [CmdletBinding()] param([int]$Milliseconds) $global:T += $Milliseconds
  if (-not $global:PLAN -and $global:T - $global:RD -ge 250) { $global:RD = $global:T
    if ($global:CB.StartsWith('SBPLAN:') -and ($global:FAKE.pip -or [SbPl]::Fg -eq 200 -or ([SbPl]::Fg -eq 250 -and -not $global:FAKE.deaf)) -and $global:FAKE.answer) { $global:PLAN = $global:CB; Set-Clipboard -Value $global:FAKE.answer; $global:ANS = $global:T } } }
& $Script
if (-not $global:PLAN) { $global:PLAN = $global:CB }
@{ plan = $global:PLAN; clip = $global:CB; log = @([SbPl]::Log); cuts = @([SbPl]::Cuts); notes = @([SbPl]::Notes); order = @([SbPl]::Order); t = $global:T; ans = $global:ANS } | ConvertTo-Json -Depth 4 | Set-Content $Out -Encoding utf8
'''
tmp=tempfile.mkdtemp()
def run(**c):
    d=dict(iv=1,names=['차트','20411','SOAP (진료:구름)','5.2 kg'],txt='',kids=[],clip='',pip=1,answer='');d.update(c)
    s=os.path.join(tmp,'splan.ps1');open(s,'wb').write(open(SRC,'rb').read().replace(b'System.Drawing.',b'SbFake.'))   # 방금 만든 파일 → 새 버전 받기는 건너뜀
    if 'new' in d: n=os.path.join(tmp,'new.ps1');open(n,'wb').write(d['new']);d['new']=n;os.utime(s,(1,1))   # 오래된 파일 → 새 버전을 받으러 감
    for n,t in (('stub.cs',STUB),('run.ps1','\ufeff'+RUN),('cfg.json',json.dumps(d,ensure_ascii=False))): open(os.path.join(tmp,n),'w',encoding='utf-8').write(t)
    o=os.path.join(tmp,'out.json')
    if os.path.exists(o): os.remove(o)
    r=subprocess.run([PW,'-NoProfile','-File',os.path.join(tmp,'run.ps1'),s,os.path.join(tmp,'cfg.json'),os.path.join(tmp,'stub.cs'),o],capture_output=True,text=True,timeout=90,env=ENV)
    global LAST;LAST=open(s,'rb').read()
    if not os.path.exists(o): print(r.stdout[-600:],r.stderr[-900:]);raise SystemExit('프로그램이 끝까지 못 갔어요')
    x=json.load(open(o,encoding='utf-8-sig'));p=x['plan'];x['j']=json.loads(p[7:]) if p.startswith('SBPLAN:') else {};return x
try:
    # 문법: PowerShell + C# 5 (윈도우 기본 PowerShell 5.1 의 컴파일러)
    chk=r'''param($f)$t=$null;$e=$null;[void][System.Management.Automation.Language.Parser]::ParseFile($f,[ref]$t,[ref]$e);"PS $($e.Count) $(@($t|?{$_.Kind -in 'QuestionQuestion','QuestionQuestionEquals','QuestionDot','AndAnd','OrOr','QuestionMark'}).Count)"
$s=Get-Content $f -Raw;$cs=[regex]::Match($s,'(?s)-TypeDefinition @"\r?\n(.*?)\r?\n"@').Groups[1].Value
$d='namespace System.Drawing { public class Bitmap : System.IDisposable { public Bitmap(int w,int h){} public void Dispose(){} } public class Graphics : System.IDisposable { public static Graphics FromImage(Bitmap b){return null;} public System.IntPtr GetHdc(){return System.IntPtr.Zero;} public void ReleaseHdc(System.IntPtr d){} public void Dispose(){} } }'
$n=[regex]::Match($s,"(?s)\$NOTE = @'\r?\n(.*?)\r?\n'@").Groups[1].Value;Add-Type 'public class SbZ{}'   # 알림 창: 윈도우 화면 도구가 없어서 C# 5 문법만
$nt=[Microsoft.CodeAnalysis.CSharp.CSharpSyntaxTree]::ParseText($n,[Microsoft.CodeAnalysis.CSharp.CSharpParseOptions]::new([Microsoft.CodeAnalysis.CSharp.LanguageVersion]::CSharp5))
"NOTE $($n.Length -gt 1500) $(@($nt.GetDiagnostics()).Count)"
try{Add-Type -TypeDefinition ($cs+"`n"+$d) -CompilerOptions '/langversion:5' -ErrorAction Stop;'CS OK'}catch{"CS $($_.Exception.Message)"}'''
    open(os.path.join(tmp,'chk.ps1'),'w',encoding='utf-8').write(chk)
    r=subprocess.run([PW,'-NoProfile','-File',os.path.join(tmp,'chk.ps1'),os.path.abspath(SRC)],capture_output=True,text=True,timeout=90,env=ENV).stdout
    check('문법: PowerShell 오류 0 · 5.1에 없는 문법 0','PS 0 0' in r,r);check('문법: 알림 창 C#도 C# 5 문법',"NOTE True 0" in r,r[-400:]);check('문법: 안에 든 C#이 C# 5로 컴파일돼요','CS OK' in r,r[-400:])
    # 🔑 로그인한 사람
    x=run(clip='SBMODE:id+u+copy',txt='사용자 : 박간호',kids=['사용자 : 박간호','2026-12-24','NUM'],answer='[IntoVet 입원/간호 기록 - 구름]');j=x['j']
    check('🧾 차트 번호·동물 이름을 읽어요',j.get('pet')=='구름' and '20411' in j.get('nums',[]),j)
    check('🔑 맨 아래 줄 글자를 같이 넘겨요 (겹치는 글자는 한 번만)',j.get('bot')==['사용자 : 박간호','2026-12-24','NUM'],j.get('bot'))
    check('이름 같은 글자가 있으면 화면을 찍지 않아요(글자 인식 안 함)','화면찍기' not in x['log'],x['log'])
    check('새 프로그램 표시 v=3',j.get('v')==3,j.get('v'))
    check('복사가 끝나면 인투벳만 앞으로 와요 (케어 노트 큰 창은 안 튀어나옴)',x['log']==['인투벳'],x['log'])
    check('복사한 글이 클립보드에 그대로 있어요',x['clip'].startswith('[IntoVet 입원/간호 기록'),x['clip'])
    check('답을 받은 뒤 0.3초 안에 인투벳이 앞으로 와요',x['t']-x['ans']<=300,(x['t'],x['ans']))
    x=run(clip='SBMODE:id+u+copy',txt='',kids=['NUM'],sub='박간호',answer='글');check('칸 안의 입력칸에 든 이름도 글자 값으로 읽어요',x['j'].get('bot')==['NUM','박간호'] and x['j'].get('bn')==2 and '화면찍기' not in x['log'],x['j'])
    x=run(clip='SBMODE:id+u+copy',txt='',kids=['NUM','CAPS','오전 08:36'],answer='글')
    check('맨 아래 줄에 이름 같은 글자가 없으면 그 줄을 찍어 글자 인식을 해 봐요 · 실패해도 차트 번호는 넘겨요','화면찍기' in x['log'] and x['j'].get('pet')=='구름' and x['j'].get('boe'),x['j'])
    check('글자 인식용 그림: 맨 아래 24px 줄만, 800px씩 100px 겹쳐 잘라 3배로 키운 한 장(폭 2400)',x['cuts']==['0,1016,800,24>0,15,2400,72','700,1016,800,24>0,117,2400,72','1400,1016,520,24>0,219,1560,72'] and '그림 2400x306' in x['log'],(x['cuts'],x['log']))
    x=run(clip='SBMODE:id+u+ocr+copy',txt='박간호',answer='글');check('+ocr 이면 글자 값이 있어도 글자 인식을 해 봐요','화면찍기' in x['log'] and '박간호' in x['j'].get('bot',[]),x['log'])
    x=run(clip='SBMODE:id+copy',txt='박간호',answer='글');check('+u 가 없으면(이 PC는 항상 …) 맨 아래 줄을 읽지 않아요','bot' not in x['j'],x['j'])
    # 창 앞으로 가져오기
    x=run(clip='SBMODE:id+u+copy',txt='박간호',pip=0,answer='글');check('작은 채팅창이 못 읽으면 1.5초 뒤 케어 노트 큰 창 → 복사가 끝나면 다시 인투벳',x['log']==['케어노트','인투벳'] and 1300<=x['t']<=2400,(x['log'],x['t']))
    x=run(clip='SBMODE:id+u+copy',txt='박간호',answer='SBMODE:stay|원래 있던 글');check('답 stay: 창은 그대로, 클립보드는 원래 내용으로',x['log']==[] and x['clip']=='원래 있던 글',(x['log'],x['clip']))
    x=run(clip='SBMODE:id+u+copy',txt='박간호',answer='SBMODE:show|');check('답 show: 케어 노트를 앞으로, 원래 비어 있었으면 비움',x['log']==['케어노트'] and x['clip']=='',(x['log'],x['clip']))
    x=run(clip='SBMODE:id+u+copy',txt='박간호',nocare=1,pip=0,answer='');check('케어 노트가 답이 없으면 7초쯤 뒤 조용히 끝나요',x['log']==[] and x['t']<=8000,(x['log'],x['t']))
    # 🔔 인투벳 위 알림
    CP='[IntoVet 입원/간호 기록 - 구름 (20411)] 이어서\n- [10:00] 기록';Z=dict(clip='SBMODE:id+u+copy',txt='박간호')
    x=run(**Z,answer=CP);check('🔔 복사가 끝나면 인투벳을 앞으로 한 뒤 알림: 누구의 무슨 기록인지',x['order']==['인투벳','알림'] and x['notes']==['✔ 구름 (20411) · 간호 기록 복사됨 / 앞에 붙인 글은 두고 그 아래에 Ctrl+V @1920'] and x['clip']==CP,(x['order'],x['notes']))
    x=run(**Z,answer='[IntoVet 건강검진 - 초코 (1001)]\n');check('🔔 검진 기록',x['notes'][0].startswith('✔ 초코 (1001) · 건강검진 복사됨 / 차트 칸'),x['notes'])
    x=run(**Z,answer='https://example.com');check("🔔 케어 노트 글이 아니면 '복사됨'이라고 하지 않아요",len(x['notes'])==1 and x['notes'][0].startswith('⚠ ') and '복사됨' not in x['notes'][0],x['notes'])
    x=run(**Z,answer='SBMODE:stay;구름 · 새 기록이 없어요¶12/28까지|원래|글');check('🔔 stay에 붙은 이유를 알림으로 · 클립보드는 원래 내용 그대로',x['notes']==['⚠ 구름 · 새 기록이 없어요 / 12/28까지 @1920'] and x['clip']=='원래|글' and x['log']==[],x)
    x=run(**Z,answer=CP,boom=1);check('🔔 알림이 잘못돼도 복사와 창 이동은 그대로',x['log']==['인투벳'] and x['clip']==CP,x)
    x=run(**Z,pip=0,small=1,answer=CP);check('작은 채팅창이 있으면 케어 노트 큰 창 대신 그 창만 앞으로 → 인투벳',x['log']==['작은채팅창','인투벳'] and x['notes'][0].startswith('✔'),x['log'])
    x=run(**Z,pip=0,small=1,answer='SBMODE:stay;없어요|원래');check('작은 채팅창을 앞으로 했다가 복사할 것이 없으면 다시 인투벳',x['log']==['작은채팅창','인투벳'],x['log'])
    x=run(**Z,pip=0,small=1,deaf=1,answer=CP);check('작은 채팅창에서도 답이 없으면 3초쯤 뒤 큰 창',x['log']==['작은채팅창','케어노트','인투벳'] and 2800<=x['t']<=4000,(x['log'],x['t']))
    x=run(**Z,pip=0,nocare=1,answer='');check('🔔 끝까지 답이 없으면 복사 못 했다고 알려요',x['notes'] and x['notes'][0].startswith('⚠ 복사하지 못했어요'),x['notes'])
    x=run(clip='SBMODE:id+u+copy',iv=0,small=1);check('🔔 인투벳이 없으면 작은 채팅창만 앞으로 + 알림',x['log']==['작은채팅창'] and x['notes'][0].startswith('⚠ 인투벳 창을 못 찾았어요'),x)
    x=run(clip='복사해 둔 글');check('🔔 📋 Plan 읽기에는 알림이 안 떠요',x['notes']==[],x['notes'])
    # 예전 방식 그대로
    x=run(clip='SBMODE:id',txt='박간호',answer='');check('예전 앱(SBMODE:id)이 부르면 예전처럼 케어 노트를 앞으로 · 맨 아래 줄은 안 읽음',x['log']==['케어노트'] and 'bot' not in x['j'] and x['j'].get('pet')=='구름',(x['log'],x['j']))
    x=run(clip='복사해 둔 글');check('📋 Plan 방식: 차트에 Plan 표가 없으면 noplan · 원래 클립보드 내용을 같이 넘김',x['j'].get('err')=='noplan' and x['j'].get('prev')=='복사해 둔 글' and x['log']==['케어노트'],x['j'])
    x=run(clip='SBMODE:id+u+copy',iv=0);check('인투벳이 없으면 novet',x['j'].get('err')=='novet' and x['log']==['케어노트'],x['j'])
    x=run(clip='SBMODE:id+u+copy',min=1);check('인투벳이 최소화돼 있으면 min',x['j'].get('err')=='min',x['j'])
    x=run(clip='SBMODE:id+u+copy',lis=1,txt='박간호',answer='글');check('검사 장비 프로그램(IntoVET_LIS)이 먼저 떠 있어도 차트 창을 골라요',x['j'].get('pet')=='구름',x['j'])
    # 스스로 새 버전 받기
    good=open(SRC,'rb').read()+b'\r\n# next version\r\n';run(clip='SBMODE:id',new=good);check('새 버전을 받아 두고 다음 실행부터 씀',LAST==good)
    bad=open(SRC,'rb').read()+b'\r\nif ($true) {\r\n';run(clip='SBMODE:id',new=bad);check('받은 파일이 깨져 있으면(문법 오류) 바꾸지 않음',LAST!=bad and b'function Read-Bottom' in LAST)
finally: shutil.rmtree(tmp,ignore_errors=True)
print('ALL OK' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
