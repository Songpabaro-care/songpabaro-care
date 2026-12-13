// 🔄 인투링크 맞추기: 직접 입원·호텔로 바꾼/직접 등록한 카드는 목록에 없어도 퇴원 처리하지 않는지 (node tests/ilfix_t.js · 크롬 없이 가짜 DB로)
const fs=require('fs'),vm=require('vm');
const src=fs.readFileSync(__dirname+'/../intolink/ext/correct.js','utf8');
let bad=0;const chk=(l,c)=>{console.log(c?'OK ':'BAD',l);if(!c)bad++};
async function run(cards,items,oldInp,unknown){
  const DB={care_patients:{},discharged_patients:{},orders:{}};cards.forEach(c=>DB.care_patients[c.id]=c);
  const out={};const sandbox={console,Date,Math,JSON,Promise,Object,Array,String,Set,Map,Number,Error,setTimeout,
    chrome:{alarms:{get:async()=>({}),create(){},onAlarm:{addListener(){}}},runtime:{onStartup:{addListener(){}},onInstalled:{addListener(){}},
      sendMessage:async m=>({items,unknown:unknown||[],oldInp:oldInp||[],nOpd:items.filter(i=>i.kind==='외래').length,nInp:items.filter(i=>i.kind!=='외래').length,learn:{}})}},
    digits:s=>String(s||'').replace(/\D/g,''),today:()=>'2026-12-12',nowDT:()=>'2026-12-12 10:00',
    P:p=>p,rsDevice:async()=>({ok:true}),rsGet:async()=>null,rsSet:async()=>{},rsLog:async()=>{},rsTok:async()=>'x',bgRule:async()=>{},ensureOff:async()=>{},
    hasRec:c=>!!(c.logs&&c.logs.length),
    fb:async(m,path,body)=>{
      if(path==='ilres'&&m==='PUT'){out.res=body;return}
      if(m==='GET'){return DB[path]||null}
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
  console.log('bad',bad);process.exit(bad?1:0)})();
