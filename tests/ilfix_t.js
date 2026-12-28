// 🔄 인투링크 맞추기: 직접 입원·호텔로 바꾼/직접 등록한 카드는 목록에 없어도 퇴원 처리하지 않는지 (node tests/ilfix_t.js · 크롬 없이 가짜 DB로)
const fs=require('fs'),vm=require('vm');
const src=fs.readFileSync(__dirname+'/../intolink/ext/match.js','utf8')+';'+fs.readFileSync(__dirname+'/../intolink/ext/correct.js','utf8');
let bad=0;const chk=(l,c)=>{console.log(c?'OK ':'BAD',l);if(!c)bad++};
async function run(cards,items,oldInp,unknown,labv,oldOpd,fail){
  const DB={care_patients:{},discharged_patients:{},orders:{}};if(labv&&labv!=='err')DB.labv=labv;cards.forEach(c=>DB.care_patients[c.id]=c);
  const out={};const sandbox={console,Date,Math,JSON,Promise,Object,Array,String,Set,Map,Number,Error,setTimeout,
    chrome:{alarms:{get:async()=>({}),create(){},onAlarm:{addListener(){}}},runtime:{onStartup:{addListener(){}},onInstalled:{addListener(){}},
      sendMessage:async m=>fail||({items,unknown:unknown||[],oldInp:oldInp||[],oldOpd:oldOpd||[],nOpd:items.filter(i=>i.kind==='외래').length,nInp:items.filter(i=>i.kind!=='외래').length,learn:{}})}},
    digits:s=>String(s||'').replace(/\D/g,''),today:()=>'2026-12-12',nowDT:()=>'2026-12-12 10:00',
    P:p=>p,rsDevice:async()=>({ok:true}),rsGet:async()=>null,rsSet:async()=>{},rsLog:async()=>{},rsTok:async()=>'x',bgRule:async()=>{},ensureOff:async()=>{},
    hasRec:c=>!!(c.logs&&c.logs.length),
    fb:async(m,path,body)=>{
      if(path==='ilres'&&m==='PUT'){out.res=body;return}
      if(path==='labv'&&labv==='err')throw new Error('403');
      if(m==='POST'){(DB[path]=DB[path]||{}).k1=body;return {name:'k1'}}
      if(m==='GET'){const[k,id]=path.split('/');return (id?(DB[k]||{})[id]:DB[k])||null}
      if(m==='PATCH'){const[k,id]=path.split('/');DB[k]=DB[k]||{};DB[k][id]={...(DB[k][id]||{}),...body};return}
      if(m==='DELETE'){const[k,id]=path.split('/');if(DB[k])delete DB[k][id];return}
      if(m==='PUT'){const[k,id]=path.split('/');if(id){DB[k]=DB[k]||{};DB[k][id]=body}return}
      return null}};
  vm.createContext(sandbox);vm.runInContext(src+';this.ilRun=ilRun',sandbox);
  await sandbox.ilRun({id:'r1',t:Date.now(),by:'t',apply:true});
  out.DB=DB;return out}
const mk=(id,no,cat,extra)=>({id,name:'환축'+no,chartNo:no,category:cat,...extra});
(async()=>{
  const base=[{kind:'입원',psno:'100',pet:'가나'},{kind:'외래',psno:'101',pet:'다라'},{kind:'호텔',psno:'102',pet:'마바'}];
  const cards=[mk('a','100','입원',{auto:'intolink'}),mk('b','101','외래',{auto:'intolink'}),mk('c','102','호텔',{auto:'intolink'}),
    mk('m','200','입원',{catBy:'manual',auto:'intolink'}),mk('h','201','호텔'),mk('x','202','입원',{auto:'intolink',catBy:'intolink'})];
  const o=await run(cards,base);
  const dis=o.DB.discharged_patients||{},care=o.DB.care_patients;
  chk('인투링크에 있는 카드는 그대로',care.a&&care.b&&care.c);
  chk('직접 입원으로 바꾼 카드(목록에 없음)는 퇴원 처리 안 함',care.m&&!dis.m);
  chk('직접 등록한 호텔 카드(목록에 없음)는 퇴원 처리 안 함',care.h&&!dis.h);
  chk('자동 등록돼 입원인 카드(목록에 없음)는 예전처럼 퇴원 처리',dis.x&&!care.x);
  chk('직접 바꾼 카드는 ✋ 그대로 둠으로 알림',(o.res.lines||[]).some(l=>l.includes('✋')&&l.includes('#200'))&&(o.res.lines||[]).some(l=>l.includes('✋')&&l.includes('#201')));
  const o2=await run([mk('s','300','호텔',{auto:'intolink'}),mk('t','301','외래',{auto:'intolink',name:'보리'})],base,[{kind:'호텔',pet:'환축300'}]);
  chk('입원일이 안 맞아 못 읽은 호텔 줄과 이름이 같은 카드는 퇴원 처리 안 함',o2.DB.care_patients.s&&!(o2.DB.discharged_patients||{}).s);
chk('그 줄과 상관없는 외래 카드는 예전처럼 정리 대상',(o2.res.lines||[]).some(l=>l.includes('정리')&&l.includes('#301')));
  const o4=await run([mk('u','400','호텔',{auto:'intolink'}),mk('v','401','호텔',{auto:'intolink',name:'보리'})],base,[],[{kind:'호텔',pet:'환축400'},{kind:'호텔',pet:'환축'+'400'}]);
  chk('번호 못 찾은 호텔 줄이 있어도 이름이 다른 카드는 인투링크 기준으로 정리',!o4.DB.care_patients.v&&(o4.DB.discharged_patients||{}).v);
  chk('번호 못 찾은 줄과 이름이 같은 카드는 그대로',o4.DB.care_patients.u&&!(o4.DB.discharged_patients||{}).u);
  chk('안내 줄(ℹ)이 나옴',(o4.res.lines||[]).some(l=>l.startsWith('ℹ 인투링크 입원·호텔 중 번호를 못 찾은 줄')));
  // 검사 결과가 온 외래 카드 (앱 기록 없음)
  const it={ALB:'2.7'},n=Date.now(),L={'500':{NX700:{t:n-3600000,items:it}},'501':{NX700:{t:n-3*86400000,items:it},_keep:{t:n}}};
  const lc=()=>[mk('p','0500','외래',{auto:'intovet'}),mk('q','501','외래',{auto:'intovet'}),mk('r','502','외래',{auto:'intovet'})];
  const o5=await run(lc(),base,[],[],L),d5=o5.DB.discharged_patients||{};
  chk('최근 검사 결과가 있는 외래 카드는 휴지통 대신 퇴원 목록으로',d5.p&&!o5.DB.care_patients.p&&(o5.res.lines||[]).some(l=>l.includes('📤')&&l.includes('검사 결과 있음')));
  chk('결과가 2일 지났거나 없는 카드는 예전처럼 휴지통으로',!d5.q&&!d5.r&&!o5.DB.care_patients.q&&!o5.DB.care_patients.r&&(o5.res.lines||[]).filter(l=>l.includes('🗑')).length===2);
  const o6=await run(lc(),base,[],[],'err');
  chk('검사 결과를 못 읽으면 안전하게 모두 퇴원 목록으로',['p','q','r'].every(k=>(o6.DB.discharged_patients||{})[k])&&!o6.DB.trash);
  // 12/28: 호텔 중인 아이가 빠지던 문제 (방 이름 '호텔(일반)5'를 동물 이름으로 읽음 등)
  const A={auto:'intovet',logs:[1]},z={kind:'입원',psno:'100',pet:'가나'},Z=()=>mk('a','100','입원',{...A,name:'가나'}),D=(cat,no)=>mk('d',no||'800',cat,{...A,name:'초코'}),H={kind:'호텔',psno:'800',pet:'초코'};
  const stay=(o,cat)=>{const c=o.DB.care_patients.d;return !!c&&c.name==='초코'&&c.category===cat&&!o.DB.discharged_patients.d};
  for(const [t,u] of [['방 이름만 읽힘','호텔'],['이름을 못 읽음',''],['카드와 다른 이름','까미']]){const o=await run([Z(),D('호텔')],[z],[],[{kind:'호텔',pet:u}]);chk(`번호 못 찾은 호텔 줄(${t})이 있으면 호텔 카드를 빼지 않음`,stay(o,'호텔')&&o.res.lines.some(l=>l.includes('빼지 않았어요')))}
  let o7=await run([Z(),D('외래')],[{kind:'외래',psno:'800',pet:'초코',hold:'수납대기'},z,H]);chk('호텔 중인 아이의 외래 줄이 수납대기여도 카드가 남고 호텔로 바뀜 · 이름 없는 카드 안 생김',stay(o7,'호텔')&&Object.values(o7.DB.care_patients).every(c=>c.name));
  o7=await run([Z(),D('호텔','0800')],[z,H]);chk('번호 앞의 0이 달라도 같은 카드로 봄',stay(o7,'호텔')&&Object.keys(o7.DB.care_patients).length===2);
  o7=await run([D('호텔')],[{kind:'외래',psno:'101',pet:'다라'}]);chk('입원·호텔 칸이 비어 읽히면 한 마리뿐이어도 빼지 않음',stay(o7,'호텔'));
  for(const q of [{pet:'초코',psno:''},{pet:'',psno:'800'}]){o7=await run([Z(),D('외래')],[z],[],[],null,[q]);chk('어제 접수해 자정을 넘긴 외래는 빼지 않음('+(q.psno?'번호':'이름')+')',stay(o7,'외래'))}
  o7=await run([Z(),mk('g','10','호텔',{auto:'ilfix',name:'호텔'})],[z,{kind:'호텔',psno:'10',pet:'구름',how:'칸 속 번호'}]);chk("이름이 '호텔'로 들어간 옛 카드는 번호가 확실할 때 진짜 이름으로 고침",o7.DB.care_patients.g.name==='구름');
  o7=await run([Z(),mk('g','10','호텔',{auto:'ilfix',name:'호텔'})],[z,{kind:'호텔',psno:'10',pet:'구름',how:'차트 여는 코드'}]);chk('번호가 확실하지 않으면 이름을 고치지 않음',o7.DB.care_patients.g.name==='호텔');
  o7=await run([Z(),mk('g','10','호텔',{auto:'ilfix',name:'호텔'})],[z]);chk('방 이름 카드는 저절로 빼지 않고 확인하라고 알림',o7.DB.care_patients.g&&o7.res.lines.some(l=>l.includes('누구인지 확인')));
  o7=await run([Z(),D('호텔')],[z]);chk('명단을 다 읽었는데 정말 없으면 예전처럼 퇴원 처리',!o7.DB.care_patients.d&&o7.DB.discharged_patients.d);
  o7=await run([Z(),D('호텔')],[],[],[],null,[],{err:['인투링크가 안 열려요 (연결 안 됨)'],down:true,items:[],unknown:[]});chk('인투링크가 안 열리면 카드는 그대로 두고 안 열린다고 알림 · 15분 간격은 그대로',stay(o7,'호텔')&&o7.res.down&&!o7.res.deny&&/안 열려요/.test(o7.res.err)&&!o7.res.lines.length&&o7.res.nextAt-o7.res.t===15*60000);
  const Q={kind:'호텔',pet:'초코',psno:'',rec:true,dt:'12-24'};
  o7=await run([Z(),D('외래')],[z],[Q]);chk('날수가 안 맞는 최근 호텔 줄: 저절로 안 바꾸고 물어봄',stay(o7,'외래')&&o7.res.ask.length===1&&o7.res.ask[0].id==='d'&&o7.res.ask[0].kind==='호텔');
  o7=await run([Z(),{...D('외래'),name:'다른이름'}],[z],[{...Q,psno:'800'}]);chk('번호만 맞고 이름이 다르면 묻지 않고 카드도 안 뺌',!o7.res.ask.length&&!!o7.DB.care_patients.d);
  o7=await run([Z(),{...D('외래'),catBy:'manual'}],[z],[Q]);chk('직접 외래로 둔 카드는 안 물음',!o7.res.ask.length&&stay(o7,'외래'));
  o7=await run([Z(),D('호텔')],[z],[Q]);chk('이미 호텔이면 안 묻고 그대로',!o7.res.ask.length&&stay(o7,'호텔'));
  o7=await run([Z(),D('외래'),{...D('외래','801'),id:'e'}],[z],[Q]);chk('같은 이름 카드가 둘이면 고르지 않고 알림',!o7.res.ask.length&&o7.res.lines.some(l=>l.includes('이름이 같은 카드가 2개')));
  o7=await run([Z(),D('외래')],[z],[{kind:'호텔',pet:'초코'}]);chk('30일 넘은 옛 줄은 묻지 않음',!o7.res.ask.length&&stay(o7,'외래'));
  o7=await run([Z()],[z],[Q]);chk('카드가 없으면 차트를 열라고 알림',o7.res.lines.some(l=>l.includes('카드가 없어요')&&l.includes('초코')));
  chk('결과에 확장 버전이 들어감',o7.res.v>=512);
  console.log('bad',bad);process.exit(bad?1:0)})();
