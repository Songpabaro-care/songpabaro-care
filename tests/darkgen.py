import re,colorsys,sys
p='/home/claude/songpabaro-care/index.html';s=open(p,encoding='utf-8').read()
M0='/* ==== 야간 모드 자동 보정 (생성됨) ==== */';M1='/* ==== 야간 모드 자동 보정 끝 ==== */'
if M0 in s: s=s[:s.find(M0)]+s[s.find(M1)+len(M1):]
a=s.find('<style');a=s.find('>',a)+1;b=s.find('</style>',a);css=s[a:b]
def hx(h):
    h=h.lstrip('#')
    if len(h)==3:h=''.join(c*2 for c in h)
    return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
def L(c):return colorsys.rgb_to_hls(*c)[1]
def mix(c,d,t):return tuple(c[i]*(1-t)+d[i]*t for i in range(3))
def toh(c):return '#'+''.join('%02x'%round(max(0,min(1,x))*255) for x in c)
CARD=hx('#16211f');WH=(1,1,1);LINE=hx('#26363a')
def conv(prop,val,sel=''):
    m=re.fullmatch(r'\s*(#[0-9a-fA-F]{3}|#[0-9a-fA-F]{6}|white)\s*(!important)?\s*',val)
    if not m:return None
    c=hx('#ffffff' if m.group(1)=='white' else m.group(1));imp=m.group(2) or ''
    l=L(c)
    if prop in('background','background-color'):
        if l>0.80:return (toh(mix(hx('#2fb9b0'),CARD,0.72)) if re.search(r'\.(on|sel|active)\b|:checked|aria-(selected|pressed)',sel) and l>0.97 else toh(mix(c,CARD,0.88)))+imp
    elif prop=='color':
        if l<0.42:return toh(mix(c,WH,0.62))+imp
    elif prop in('border-color','border-top-color','border-bottom-color','border-left-color','border-right-color'):
        if l>0.75:return toh(mix(c,LINE,0.8))+imp
    return None
def bconv(prop,val):  # border shorthand: replace light hex inside
    if not prop.startswith('border') or prop.endswith('radius') or prop.endswith('color'):return None
    hs=re.findall(r'#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b',val)
    if not hs:return None
    out=val;ch=False
    for h in hs:
        c=hx(h)
        if L(c)>0.75:out=out.replace(h,toh(mix(c,LINE,0.8)));ch=True
    return out if ch else None
def pre(sel):
    out=[]
    for x in sel.split(','):
        x=x.strip()
        if not x or 'data-theme' in x or x.startswith('@') or x in('html','from','to') or re.fullmatch(r'\d+%',x):return None
        if x.startswith(':root'):out.append(':root[data-theme=dark]'+x[5:])
        elif x.startswith('html'):out.append('html[data-theme=dark]'+x[4:])
        else:out.append(':root[data-theme=dark] '+x)
    return ','.join(out)
def rules(block):
    res=[];i=0;n=len(block)
    while i<n:
        j=block.find('{',i)
        if j<0:break
        sel=block[i:j].strip();sel=re.sub(r'/\*.*?\*/','',sel,flags=re.S).strip()
        if sel.startswith('@'):
            depth=1;k=j+1
            while depth and k<n:
                if block[k]=='{':depth+=1
                elif block[k]=='}':depth-=1
                k+=1
            if sel.startswith('@media') or sel.startswith('@supports'):
                inner=rules(block[j+1:k-1])
                if inner:res.append(sel+'{'+''.join(inner)+'}')
            i=k;continue
        k=block.find('}',j);body=block[j+1:k];i=k+1
        ps=pre(sel)
        if not ps:continue
        outd=[]
        for d in body.split(';'):
            if ':' not in d:continue
            pr,v=d.split(':',1);pr=pr.strip().lower()
            nv=conv(pr,v,sel) or bconv(pr,v)
            if nv:outd.append(f'{pr}:{nv}')
        if outd:res.append(ps+'{'+';'.join(outd)+'}')
    return res
R=rules(css)
# inline styles written by the app's templates
js=re.findall(r'<script(?![^>]*src)[^>]*>(.*?)</script>',s,re.S)[0]
inl=' '.join(re.findall(r'style="([^"$]*)"',js))
ex=[]
for h in sorted(set(re.findall(r'background:(#[0-9a-fA-F]{6}|#[0-9a-fA-F]{3})\b',inl)),key=len):
    v=conv('background',h)
    if v:ex.append(f':root[data-theme=dark] [style*="background:{h}"]{{background:{v}!important}}')
for h in sorted(set(re.findall(r'(?<![-\w])color:(#[0-9a-fA-F]{6}|#[0-9a-fA-F]{3})\b',inl)),key=len):
    v=conv('color',h)
    if v:ex.append(f':root[data-theme=dark] [style*=";color:{h}"],:root[data-theme=dark] [style*="\\"color:{h}"],:root[data-theme=dark] [style^="color:{h}"]{{color:{v}!important}}')
out='\n'+M0+'\n'+'\n'.join(R+ex)+'\n'+M1+'\n'
s=s[:b]+out+s[b:]
open(p,'w',encoding='utf-8').write(s)
print(len(R),'rules',len(ex),'inline',len(out),'bytes')
