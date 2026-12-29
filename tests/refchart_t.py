# 📄 전원 차트 정리: PDF(글꼴 든 것·글꼴 없는 한글·사진 쪽·비밀번호)·엑셀·붙여넣기 → 날짜와 종류로 나누기, 모든 줄이 한 곳에 남는지, 보호자 정보 빼기, 다른 아이 경고, 인투벳 복사
# 저장소 폴더에서 `python3 -m http.server 8123` 후 실행 (자료는 모두 가짜) · 화면을 저장하려면 뒤에 폴더 이름
import asyncio,re,sys,json,datetime,os,zlib
src=open('tests/ivxls_t.py',encoding='utf-8').read().split("\nOWN='홍길동가짜'")[0];exec(src)
OUT=sys.argv[1] if len(sys.argv)>1 else ''
def pdf(name,pages,img=(),enc=False,rot=False,line=()):
    # 글꼴을 안 넣은 한글 PDF(KSCms-UHC-H): 한글 표(cmaps)가 없으면 못 읽어요
    O=[None,None];K=[]
    def add(b): O.append(b);return len(O)
    F=add(b'<</Type/Font/Subtype/Type0/BaseFont/HYSMyeongJo-Medium/Encoding/KSCms-UHC-H/DescendantFonts[<</Type/Font/Subtype/CIDFontType0/BaseFont/HYSMyeongJo-Medium/CIDSystemInfo<</Registry(Adobe)/Ordering(Korea1)/Supplement 1>>/DW 1000/FontDescriptor<</Type/FontDescriptor/FontName/HYSMyeongJo-Medium/Flags 6/FontBBox[0 -200 1000 900]/ItalicAngle 0/Ascent 880/Descent -120/CapHeight 720/StemV 80>>>>]>>')
    I=add(b'<</Type/XObject/Subtype/Image/Width 1/Height 1/ColorSpace/DeviceGray/BitsPerComponent 8/Length 1>>stream\n\x80\nendstream')
    for n,ls in enumerate(pages):
        c=''
        for y,l in enumerate(ls):
            for x,t in (l if isinstance(l,list) else [(40,l)]): c+=(f'BT /F1 11 Tf 0 1 -1 0 {40+y*18} {x} Tm <' if rot else f'BT /F1 11 Tf {x} {780-y*18} Td <')+f'{t.encode("cp949").hex()}> Tj ET\n'
        if n in line: c+='50 50 m 300 300 l S\n'
        if n in img: c+='q 400 0 0 500 50 50 cm /I1 Do Q\n'
        z=zlib.compress(c.encode());s=add(b'<</Filter/FlateDecode/Length %d>>stream\n'%len(z)+z+b'\nendstream')
        K.append(add(b'<</Type/Page/Parent 2 0 R'+(b'/Rotate 90' if rot else b'')+b'/MediaBox[0 0 595 842]/Resources<</Font<</F1 %d 0 R>>/XObject<</I1 %d 0 R>>>>/Contents %d 0 R>>'%(F,I,s)))
    O[0]=b'<</Type/Catalog/Pages 2 0 R>>';O[1]=b'<</Type/Pages/Count %d/Kids[%s]>>'%(len(K),b' '.join(b'%d 0 R'%k for k in K));T=b''
    if enc: T=b'/Encrypt %d 0 R/ID[<00><00>]'%add(b'<</Filter/Standard/V 1/R 2/Length 40/P -4/O<'+b'11'*32+b'>/U<'+b'22'*32+b'>>>')
    b=b'%PDF-1.4\n';X=[]
    for i,o in enumerate(O,1): X.append(len(b));b+=b'%d 0 obj\n'%i+o+b'\nendobj\n'
    x=len(b);b+=b'xref\n0 %d\n0000000000 65535 f \n'%(len(O)+1)+b''.join(b'%010d 00000 n \n'%q for q in X)+b'trailer<</Size %d/Root 1 0 R%s>>\nstartxref\n%d\n%%%%EOF'%(len(O)+1,T,x)
    f=os.path.join(TMP,name);open(f,'wb').write(b);return f
FT='행복한미래동물병원 진료기록부'
P1=[FT,'보호자명: 홍길순   연락처: 010-1234-5678','동물명: 초코','생년월일: 2018-04-05','2025-03-02 (일) 10:30','어제부터 구토 3회, 식욕 없음','[혈액검사]',[(40,'BUN'),(200,'45.2'),(300,'mg/dL'),(400,'9~29')],[(40,'크레아티닌'),(200,'2.1'),(300,'mg/dL'),(400,'0.5~1.8')],'진단: 췌장염 의심','Maropitant 1mg/kg SC SID 3일','홍길순님 통화함','메모 가나다라','1/3']
P2=[FT,'2024-11-10','DHPPL 추가접종','페니실린 알러지 있음','복부 초음파: 담낭 슬러지','중성화 수술 완료','2/3']
KP=pdf('kr.pdf',[P1,P2,[FT,'3/3']],img=(2,));SCAN=pdf('scan.pdf',[[]],img=(0,));ENC=pdf('enc.pdf',[['비밀']],enc=True)
XL=xlsx('ref.xlsx',[['환자명','초코','','',''],['검사항목','결과','단위','참고치','검사일자'],['ALT','88','U/L','10-100',45000],['Albumin','2.9','g/dL','2.3-4.0','2024-05-06']])
XO=xlsx('own.xlsx',[['진료일자','고객명','휴대폰번호','주소','환자명','진료내용'],['2024-07-08','남궁가짜','','어느집 3','초코','기침 심함']])
BADF=os.path.join(TMP,'photo.jpg');open(BADF,'wb').write(b'\xff\xd8\xff\xe0'+b'0'*50)
PASTE='''보호자: 어제부터 구토함
2025.01.05 재진 활력 양호 <img src=x onerror="window.HACK=1">
주소: 서울특별시 송파구 가짜로 12
주소: 기침 3일째
보호자: 김가짜  환자명: 나비
구토함 지속
	BUN	20	30	40
접종 2023-02-03 광견병
2023-02-04 켄넬코프 2차
활력 좋음
다음 예정 2025-02-01
알 수 없는 줄 @@'''
REP=pdf('rep.pdf',[[FT,'동물명: 초코','페니실린 알러지',f'2025-0{i}-01','[처방]','Famotidine 10mg BID','단골 할인 대상'] for i in(1,2,3)])
CUM=pdf('cum.pdf',[[[(40,'항목'),(200,'2024-01-02'),(320,'2024-05-06'),(440,'2024-09-10')],[(40,'BUN'),(200,'20'),(320,'30'),(440,'40')],[(40,'CREA'),(200,'1.1'),(440,'1.9')]]])
ROT=pdf('rot.pdf',[[FT,'2025-05-05',[(40,'BUN'),(200,'45.2'),(300,'mg/dL')],'구토 있음 오늘']],rot=True)
LINE=pdf('line.pdf',[[],['2025-01-01 구토 심하게 함 오늘 아침부터']],line=(0,),img=(1,))
CX=xlsx('cx.xlsx',[['항목',45000,45100,45200],['BUN','20','','40']])
VX=xlsx('vx.xlsx',[['접종일','생년월일','환자명','내용'],[45000,43000,'나비','광견병 접종']])
CSV=os.path.join(TMP,'a.csv');open(CSV,'wb').write('검사일자,항목,결과\n2024-03-03,PLT,"1,250"\n'.encode('cp949'))
ok=True
def check(n,c,x=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+('' if c else ' → '+str(x)[:900]),flush=True)
    if not c: ok=False
async def main():
    DB.clear();DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"간호폰","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{"p1":{"id":"p1","name":"초코","chartNo":"00700","species":"dog","category":"외래","logs":[]}}}}})
    errs=[];NET=[]
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        async def op(w,h,dark=False):
            ctx=await b.new_context(viewport={'width':w,'height':h},timezone_id='Asia/Seoul',has_touch=w<761,device_scale_factor=2 if OUT else 1);await ctx.grant_permissions(['clipboard-read','clipboard-write'],origin='http://127.0.0.1:8123');pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.dlg=[];pg.yes=True
            async def dl(d): pg.dlg.append(d.message);await (d.accept() if pg.yes else d.dismiss())
            pg.on('dialog',lambda d:asyncio.ensure_future(dl(d)));pg.on('request',lambda r:NET.append((r.method,r.url,r.post_data or '')))
            await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2);await pg.route(re.compile(r'https://(photo|cdn)\.'),lambda r:r.abort())
            await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_function("typeof OKD!=='undefined'&&OKD&&S.p.care.length",timeout=20000)
            if dark: await pg.evaluate("document.documentElement.dataset.theme='dark'")
            return pg
        pg=await op(1280,950);txt=lambda:pg.evaluate("document.querySelector('#jwS').innerText")
        async def pick(*f): await pg.set_input_files('#jwF',list(f));await pg.wait_for_function("!JW.busy",timeout=20000)
        async def run(): await pg.evaluate("document.querySelector('.jwl').open=true");await pg.click('[data-act=jwrun]')
        V=lambda k:pg.evaluate("k=>(document.querySelector('#jwT_'+k)||{}).value||''",k)
        async def whole(n):
            r=await pg.evaluate("()=>{const A=JW.raw.split('\\n').filter(x=>x.trim()&&!/^=== .+ ===$/.test(x)),T=JWC.map(([k])=>jwText(JW.R,k,'')).join('\\n').split('\\n').filter(x=>x.startsWith('- ')).length,o=JW.R.L.filter(e=>e.c==='out').length,d=JW.R.L.filter(e=>e.c==='date').length;return [A.length,T+o+d,T,o,d]}");check(n+': 모든 줄이 꼭 한 곳에 있어요',r[0]==r[1],r)
        await pg.evaluate("pMore('p1')");await pg.click('[data-act=jwopen]');check('카드 ⋯ 메뉴에서 열려요','전원 차트 정리 · 초코' in await txt())
        n0=len(NET);await pick(KP);t=await txt();raw=await pg.evaluate("JW.raw")
        check('글꼴이 안 든 한글 PDF도 읽어요 · 표 칸은 나뉘어요','어제부터 구토 3회' in raw and 'BUN\t45.2\tmg/dL\t9~29' in raw,raw)
        await whole('PDF')
        check('날짜와 종류로 나눠요',all([(await V(k)).find(x)>=0 for k,x in(('cc','[2025-03-02]\n- 어제부터 구토 3회, 식욕 없음'),('lab','- BUN  45.2  mg/dL  9~29\n- 크레아티닌  2.1  mg/dL  0.5~1.8'),('dx','진단: 췌장염 의심'),('rx','Maropitant 1mg/kg SC SID 3일'),('vac','[2024-11-10]\n- DHPPL 추가접종'),('warn','페니실린 알러지'),('img','복부 초음파'),('sx','중성화 수술'),('etc','메모 가나다라'))]),[await V(k) for k in('cc','lab','dx','rx','vac','warn','img','sx','etc')])
        allT=await pg.evaluate("jwOut()");check('보호자 이름·전화는 복사 글에서 빠지고 화면에 뺐다고 보여요','홍길순' not in allT and '1234-5678' not in allT and '보호자님 통화함' in allT and '홍길순' in await pg.evaluate("document.querySelector('#jwO').textContent"),allT)
        check('생년월일로 진료일을 나누지 않아요','2018-04-05]' not in allT and '생년월일: 2018-04-05' in allT,allT)
        check('사진 쪽은 화면과 복사 글 양쪽에 적어요','파일 1 3쪽(사진' in t and '옮기지 못한 쪽' in allT and '파일 1 3쪽' in allT,t[:500])
        check('보낸 병원과 이름을 알아봐요',await pg.input_value('#jwHos')=='행복한미래동물병원' and '카드와 맞아요' in t,await pg.input_value('#jwHos'))
        if OUT: await pg.screenshot(path=OUT+'/ref_pc.png')
        await pg.uncheck('[data-jwc=etc]');await pg.fill('#jwT_dx','[2025-03-02]\n- 진단: 고친 진단');await pg.click('[data-act=jwcopy]');await pg.wait_for_timeout(300);cb=await pg.evaluate("navigator.clipboard.readText()")
        check('고친 글이 복사되고 체크를 끈 것은 빠져요',cb.startswith('[IntoVet 전원 기록 - 초코 (00700)]') and '고친 진단' in cb and '메모 가나다라' not in cb and '■ 검사 수치' in cb,cb)
        # 파일 더 넣기: 고친 글을 지킬지 물어봐요
        pg.yes=False;await pick(XL);check('고친 글이 있으면 물어보고, 아니라고 하면 그대로 둬요','고친 글' in pg.dlg[-1] and '고친 진단' in await V('dx'),pg.dlg);pg.yes=True;await run();lab=await V('lab')
        check('엑셀도 읽고 날짜 번호도 알아봐요','[2023-03-15]\n- ALT  88  U/L  10-100' in lab and '[2024-05-06]\n- Albumin  2.9' in lab,lab)
        await pg.select_option('#jwFrom','2025-03-02');lab=await V('lab');check('고른 날부터만','BUN' in lab and 'ALT' not in lab,lab);await pg.evaluate("jwFrom('')")
        await pick(SCAN,ENC,BADF);t=await txt();check('스캔·비밀번호·사진은 까닭을 알려 줘요','파일 3 1쪽(사진' in t and '비밀번호' in t and '사진이라 아직' in t,t[:700])
        await pg.evaluate("jwClose()");check('복사 뒤 다시 바뀌면 닫을 때 물어봐요','사라져요' in pg.dlg[-1],pg.dlg[-1]);check('닫으면 기억에서 지워요',await pg.evaluate("!JW.raw&&!JW.R&&!JW.files.length"))
        await pg.evaluate("jwOpen('p1')");await pick(XO);a=await pg.evaluate('JW.raw');check('엑셀의 고객명·전화·주소 칸은 통째로 빼고 알려 줘요','남궁' not in a and '어느집' not in a and '[2024-07-08]\n- 초코  기침 심함' in await V('cc') and '고객명 · 휴대폰번호 · 주소' in await txt(),a);check('표 제목을 이름으로 잘못 읽지 않아요','카드와 맞아요' in await txt(),await txt());await pg.evaluate('JW.done=true;jwClose()')
        async def one(*f):
            await pg.evaluate("jwWipe();jwOpen('p1')");await pick(*f);return await pg.evaluate("jwOut()")
        a=await one(REP);await whole('되풀이');check('쪽마다 되풀이돼도 알러지·처방은 안 빼고, 병원 머리말만 한 번 남겨요',a.count('페니실린 알러지')==3 and a.count('Famotidine')==3 and a.count('행복한미래동물병원 진료기록부')==1 and 'Famotidine' in await V('rx'),a)
        a=await one(CUM);v=await V('lab');check('누적 검사표(PDF): 제목과 값을 함께, 빈칸은 알려 줘요','[여러 날]\n- 항목 | 2024-01-02 | 2024-05-06 | 2024-09-10\n- BUN | 20 | 30 | 40\n- CREA | 1.1 | 1.9 (빈칸 있음' in v,v)
        a=await one(CX);v=await V('lab');check('누적 검사표(엑셀): 날짜 번호와 빈칸','항목 | 2023-03-15 | 2023-06-23 | 2023-10-01\n- BUN | 20 | - | 40' in v,v)
        a=await one(ROT);check('돌려 둔 PDF도 줄이 안 섞여요','[2025-05-05]\n- BUN  45.2  mg/dL' in await V('lab'),await pg.evaluate('JW.raw'))
        a=await one(LINE);check('글자 없이 그림·선만 있는 쪽과 큰 사진 쪽을 모두 알려요','1쪽(글자가 거의 없음)' in a and '2쪽(사진이 같이 있음)' in a,a)
        a=await one(KP,VX);check('두 번째 파일이 다른 아이면 파일을 짚어 경고해요','파일 2 차트의 이름은 "나비"' in await pg.inner_text('#jwDf'),await txt());v=await V('vac');check('접종일 번호는 날짜로, 생일은 날짜로 안 써요','[2023-03-15]' in v and '생년월일 2017-09-22' in v and '[2017-09-22]' not in v,v)
        a=await one(CSV);check('CSV의 쉼표 든 숫자','PLT  1,250' in a,a)
        a=await one(KP,XL);await pg.evaluate("jwFrom('2025-03-02')");check('기간을 골라도 알러지는 남아요','알러지' in await V('warn') and not await V('vac'))
        await pg.evaluate("jwWipe();jwOpen('p1')");await pg.fill('#jwRaw','2025-01-02 구토\n13.1-20.5\n설사 함\n12.0-18.0\n기침 함\n=== 파일 9 ===\n가려움 심함');await run();v=await V('cc');check('참고 범위는 날짜가 아니에요 · 파일이 바뀌면 날짜를 안 이어요','2013' not in v and v.startswith('[2025-01-02]\n- 구토\n') and '- 기침 함' in v and '[날짜 모름]\n- 가려움' in v,v);await pg.evaluate('JW.done=true;jwClose()')
        # 붙여넣기
        await pg.evaluate("jwOpen('p1')");await pg.fill('#jwRaw',PASTE);await run();await whole('붙여넣기');t=await txt();a=await pg.evaluate("jwOut()")
        check('다른 아이면 경고','나비' in await pg.inner_text('#jwDf'))
        check('보호자가 한 말과 주증상은 안 빼요 · 이름과 집 주소만 빼요','보호자: 어제부터 구토함' in a and '구토함 지속' in a and '주소: 기침 3일째' in a and '김가짜' not in a and '가짜로 12' not in a,a)
        check('여러 날 값이 든 표는 원문 그대로','BUN  20  30  40' in await V('lab'),await V('lab'))
        v=await V('vac');check('접종 날짜는 그 줄에만 · 다음 예정일로 안 나눠요','[2023-02-04]\n- 켄넬코프 2차' in v and '[2025-01-05]' in await V('cc') and '- 활력 좋음' in (await V('cc')).split('[2025-01-05]')[1] and '[2025-02-01]' not in a,a)
        check('글 속 태그가 실행되지 않아요',not await pg.evaluate("window.HACK") and '<img' in a)
        pg.yes=False;await pg.evaluate("navigator.clipboard.writeText('전')");await pg.click('[data-act=jwcopy]');await pg.wait_for_timeout(200);check('다른 아이 경고에서 취소하면 복사 안 해요',await pg.evaluate("navigator.clipboard.readText()")=='전' and '다른 아이' in pg.dlg[-1]);pg.yes=True
        leak=[x for x in NET[n0:] if '구토' in x[2] or '홍길순' in x[2] or 'BUN' in x[2]];st=await pg.evaluate("JSON.stringify(localStorage)+JSON.stringify(sessionStorage)");check('인터넷·이 기기 저장소 어디에도 안 남겨요',not leak and '구토' not in st and '홍길순' not in st and '구토' not in json.dumps(DB,ensure_ascii=False),leak)
        # 크롬이 만든 진짜 PDF(글꼴 든 것)
        q=await b.new_page();await q.set_content('<meta charset=utf-8><body style="font:14px sans-serif"><p>2025-06-07</p><table><tr><td width=150>WBC<td width=100>9.9<td width=100>10^3/uL</table><p>설사 이틀째</p>');CP=os.path.join(TMP,'c.pdf');open(CP,'wb').write(await q.pdf());await q.close()
        await pg.evaluate("jwWipe();jwOpen('p1')");await pick(CP);check('크롬으로 저장한 PDF도 읽어요','설사 이틀째' in await V('cc') and 'WBC  9.9  10^3/uL' in await V('lab') and '[2025-06-07]' in await V('cc'),await pg.evaluate("JW.raw"))
        m=await op(390,844,True);await m.evaluate("jwOpen('p1')");await m.set_input_files('#jwF',KP);await m.wait_for_function("!JW.busy&&JW.R");w=await m.evaluate("[document.querySelector('#jwS').scrollWidth-document.querySelector('#jwS').clientWidth,document.documentElement.scrollWidth-innerWidth]");check('폰에서 옆으로 안 넘쳐요',max(w)<=1,w)
        c=await m.evaluate("[...document.querySelectorAll('#jwS textarea,#jwS a.chip')].map(e=>getComputedStyle(e).color)");check('어두운 화면에서도 글자가 밝아요',all(int(re.findall(r'\d+',x)[0])>150 for x in c),c)
        if OUT: await m.screenshot(path=OUT+'/ref_phone.png')
        await b.close()
    check('화면 오류 없음',not errs,errs);print('errors',errs);print('ALL OK' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
asyncio.run(main())
