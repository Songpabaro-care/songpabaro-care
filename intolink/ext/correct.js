// 🔄 인투링크로 맞추기: 케어 노트에서 누가 버튼을 누를 때만(15분에 한 번까지) 진료대기 페이지를 '한 번' 받아
// 케어 노트 카드를 인투링크 명단 기준으로 정리. 자동으로 반복해서 읽지 않음. 인투링크에는 아무것도 쓰지 않음.
const IL = { busy: false, devAt: 0, devOk: false };
function ilArm() { chrome.alarms.get('ilpoll').then(x => { if (!x) chrome.alarms.create('ilpoll', { periodInMinutes: 0.5 }); }); }
ilArm(); chrome.runtime.onStartup.addListener(ilArm); chrome.runtime.onInstalled.addListener(ilArm);
chrome.alarms.onAlarm.addListener(a => { if (a.name === 'ilpoll') ilPoll(); });
async function ilPoll() {
  if (IL.busy) return; IL.busy = true;
  try {
    if (!IL.devOk || Date.now() - IL.devAt > 10 * 60000) { const dv = await rsDevice(); IL.devOk = dv.ok; IL.devAt = Date.now(); if (!dv.ok) return; }
    const req = await fb('GET', P('ilreq'));   // 케어 노트의 요청 (읽기만 · 다른 기기로 퍼지지 않음)
    if (!req || !req.id || !req.t) return;
    if (req.id === ((await rsGet('ilDone')) || '')) return;
    await rsSet('ilDone', req.id);
    if (Date.now() - req.t > 10 * 60000) return;              // 오래된 요청은 무시
    if (!(await ilClaim(req.id))) return;                       // 확장이 여러 PC에 있어도 한 대만
    await ilRun(req);
  } catch (e) { try { await rsLog('⚠ 맞추기: ' + e.message); } catch (x) {} }
  finally { IL.busy = false; }
}
async function ilClaim(id) {
  const u = `${RS.DB}/${P('ilclaim')}.json?auth=${await rsTok()}`;
  const g = await fetch(u, { headers: { 'X-Firebase-ETag': 'true' }, cache: 'no-store' }); const et = g.headers.get('ETag');
  let v = null; try { v = await g.json(); } catch (e) {}
  if (v && v.id === id) return false;
  const h = { 'Content-Type': 'application/json' }; if (et) h['if-match'] = et;
  const w = await fetch(u, { method: 'PUT', headers: h, body: JSON.stringify({ id, t: Date.now() }) });
  return w.ok;
}
async function ilRun(req) {
  const now = Date.now(), td = today();
  const res = { t: now, id: req.id, v: 514 /* 앱이 보는 확장 버전: 이보다 옛것은 카드를 빼는 반영을 앱이 막음 */, by: req.by || '', apply: false, lines: [], unknown: [], err: '', n: {} };
  const put = async () => { res.lines = res.lines.slice(0, 120); res.unknown = res.unknown.slice(0, 60); await fb('PUT', P('ilres'), res); await rsLog(`🔄 맞추기 (${res.by}) · ${res.err || (res.apply ? '반영 ' : '미리보기 ') + res.lines.length + '건'}`); };
  const GAP = 15 * 60000, last = (await rsGet('ilLast')) || 0, snap = await rsGet('ilSnap');
  // 미리보기 뒤 10분 안에 '이대로 반영'을 누르면 진료대기를 다시 받지 않고 그 미리보기 결과로 반영 (인투링크 요청 추가 없음)
  const reuse = req.apply && req.from && snap && snap.id === req.from && now - snap.t < 10 * 60000;
  if (!reuse && now - last < GAP) { res.err = `인투링크 맞추기는 15분에 한 번까지예요 · ${Math.ceil((GAP - (now - last)) / 60000)}분 뒤에 다시 눌러 주세요`; res.nextAt = last + GAP; return put(); }
  if (!reuse) await rsSet('ilLast', now);
  res.nextAt = (reuse ? last : now) + GAP;
  const cfg = (await fb('GET', P('config/sync'))) || {};
  res.apply = !!(req.apply || cfg.ilApply);
  const care = (await fb('GET', P('care_patients'))) || {}, dis = (await fb('GET', P('discharged_patients'))) || {};
  const digits = sbNo;   // 번호는 앞의 0을 빼고 견줌 (0100 = 100)
  const cards = Object.values(care).filter(c => c && c.id), cBy = {}, dBy = {};
  cards.forEach(c => { const k = digits(c.chartNo); if (k) cBy[k] = c; });
  Object.values(dis).forEach(c => { if (!c || !c.id) return; const k = digits(c.chartNo); if (k && (!dBy[k] || (c.dischargedTs || 0) > (dBy[k].dischargedTs || 0))) dBy[k] = c; });
  const pets = [...Object.keys(cBy).map(k => ({ psno: k, pet: cBy[k].name })), ...Object.keys(dBy).filter(k => !cBy[k]).map(k => ({ psno: k, pet: dBy[k].name }))];
  let d;
  if (reuse) { d = snap.d; res.reused = true; }
  else {
    await bgRule(true); await ensureOff();
    d = await chrome.runtime.sendMessage({ t: 'collectWait', to: 'off', q: { pets, learn: (await rsGet('ilLearn2')) || {} } });
    if (!d || (d.err && d.err.length)) { res.err = ((d && d.err) || ['응답 없음']).join(' / ');
      if (d && d.down) { res.down = true; if (d.deny) res.deny = true; }   // 안 열려도 15분에 한 번은 그대로: 막혔거나 바쁜 서버를 자꾸 두드리지 않음
      return put(); }
    // 번호를 못 찾은 줄: 인투링크 환축 목록에서 고객명+동물명으로 다시 찾기 (미리보기 화면과 같은 방식)
    // 입원·호텔이 있으면 입원일까지 거슬러, 외래만이면 오늘 내원 페이지만 읽음
    if ((d.unknown || []).length) {
      try {
        const needDeep = d.unknown.some(u => u.kind !== '외래');
        const deep = await chrome.runtime.sendMessage({ t: 'collect', to: 'off', opt: { deep: needDeep, diag: false } });
        const di = (deep && deep.items || []).filter(x => x.psno);
        const nk = sbNm;
        const keep = [];
        for (const u of d.unknown) {
          const c = di.filter(x => x.kind === u.kind && nk(u.pet) && nk(x.pet) === nk(u.pet));
          const ps = [...new Set(c.map(x => sbNo(x.psno)))];
          if (ps.length === 1) d.items.push({ ...u, psno: ps[0], how: '환축 목록' }); else keep.push(u);
        }
        d.unknown = keep;
      } catch (e) { /* 못 읽으면 그 줄은 그대로 둠 (지우지 않음) */ }
    }
    await rsSet('ilLearn2', d.learn || {});
    await rsSet('ilSnap', { id: req.id, t: now, d: { items: d.items, unknown: d.unknown, oldInp: d.oldInp || [], oldOpd: d.oldOpd || [], nOpd: d.nOpd, nInp: d.nInp } });
  }
  res.n = { opd: d.nOpd, inp: d.nInp, unknown: d.unknown.length };
  res.unknown = d.unknown.map(u => `${u.kind} · ${u.pet || '(이름 없음)'}`);
  if (!d.items.length && !d.unknown.length && cards.length >= 3) { res.err = '인투링크 진료대기가 비어 보여요 · 로그인이 풀렸을 수 있어요(접수실 크롬에서 인투링크에 다시 로그인) · 아무것도 바꾸지 않았어요'; return put(); }
  const ords = (await fb('GET', P('orders'))) || {};
  const hasOrd = c => Object.values(ords).some(o => o && (o.pid === c.id || (digits(o.chart) && digits(o.chart) === digits(c.chartNo))));
  // 최근 2일 안에 검사기 결과가 온 번호: 앱 기록이 없어도 진료를 본 아이라 휴지통 대신 퇴원 목록(48시간)으로 · 못 읽으면 안전하게 전부 퇴원 목록으로
  let labv = null, labErr = false; try { labv = (await fb('GET', P('labv'))) || {}; } catch (e) { labErr = true; }
  const labNos = new Set(Object.entries(labv || {}).filter(([, o]) => o && typeof o === 'object' && Object.entries(o).some(([k, x]) => k[0] !== '_' && x && x.items && x.t > now - 2 * 86400000)).map(([no]) => digits(no).replace(/^0+/, '')));
  const hasLab = c => labErr || labNos.has(digits(c.chartNo).replace(/^0+/, ''));
  const A = [];   // 할 일 [설명, 실행]
  const nm = c => `${c.name || ''} #${digits(c.chartNo)}`;
  const toDis = (c, why) => async () => { const x = { ...c, dischargedAt: nowDT(), dischargedTs: Date.now(), autoOut: why, syncOut: 'ilfix' }; await fb('PUT', P(`discharged_patients/${c.id}`), x); await fb('DELETE', P(`care_patients/${c.id}`)); };
  // 휴지통: 방에는 요약(slim)만, 전체는 trq 로 올려 서버 PC가 가져가게 함 (서버 PC에 못 올리면 전체를 그대로 둠)
  const trashDel = (c, why) => async () => { const base = { t: Date.now(), by: '인투링크 맞추기', kind: 'patient', label: `${c.name || '#' + digits(c.chartNo)} (${why})`.slice(0, 120) }, data = { room: 'care', p: c }; let key = null, ok = false; try { const r = await fb('POST', P('trash'), { ...base, slim: 1 }); key = r && r.name; if (key) { await fb('PUT', P(`trq/${key}`), { t: base.t, kind: 'patient', data }); ok = true; } } catch (e) { /* 아래에서 전체를 그대로 보관 */ } if (!ok) { if (key) await fb('PATCH', P(`trash/${key}`), { data, slim: null }); else await fb('POST', P('trash'), { ...base, data }); } await fb('DELETE', P(`care_patients/${c.id}`)); };
  const back = (x, cat) => async () => { const c = { ...x, category: cat, catBy: 'intolink', catAt: Date.now() }; ['dischargedAt', 'dischargedTs', 'autoOut', 'syncOut'].forEach(k => delete c[k]); await fb('PUT', P(`care_patients/${c.id}`), c); await fb('DELETE', P(`discharged_patients/${x.id}`)); };
  // 그 사이 지워진 카드에 쓰면 이름 없는 카드가 생기므로, 있을 때만 고침
  const patch = (c, v) => async () => { if (!(await fb('GET', P(`care_patients/${c.id}`)))) throw new Error('그 사이 카드가 없어졌어요'); await fb('PATCH', P(`care_patients/${c.id}`), v); };
  const inpNos = new Set(d.items.filter(x => x.kind !== '외래').map(x => x.psno)), inpNms = new Set([...d.items, ...(d.unknown || []), ...(d.oldInp || [])].filter(x => x.kind !== '외래').map(x => sbNm(x.pet)).filter(Boolean));
  const add = (it, cat) => async () => { const now2 = (await fb('GET', P('care_patients'))) || {}; if (Object.values(now2).some(c => c && digits(c.chartNo) === it.psno)) throw new Error('그 사이 같은 번호 카드가 생겨서 만들지 않았어요'); const id = 'p-care-' + Date.now() + '-' + it.psno; await fb('PUT', P(`care_patients/${id}`), { id, name: it.pet || '#' + it.psno, room: cat === '외래' ? '' : it.room || '', chartNo: it.psno, species: /Feline/i.test(it.sp) ? 'cat' : 'dog', spUnk: !it.sp, breed: '', owner: '', dx: '', category: cat, adm: td, auto: 'ilfix' }); };
  // 5.1: 번호가 맞는 카드는 '상태(외래·입원·호텔)'만 바꾸고, 케어 노트에 없는 번호는 새로 등록. 명단에 없다고 지우거나 퇴원시키지는 않음
  // (진료대기 뒤쪽 페이지·예전 입원 환축은 번호를 못 찾을 수 있어서 '없음'을 믿지 않음)
  res.mode = 'status';
  let notIn = 0, newN = 0; const madeK = new Set();
  for (const it of d.items) {
    const k = it.psno, c = cBy[k], x = dBy[k];
    if (!k) continue;
    if (it.kind === '외래' && inpNos.has(k)) continue;   // 입원·호텔 중인 아이의 외래 줄(수납대기 등)은 보지 않음
    if (c && sbRoomLike(c.name) && it.pet && !sbRoomLike(it.pet) && /^(칸 속 번호|환축 목록)$/.test(it.how || '')) A.push([`✏ 이름 고침 · ${nm(c)} → ${it.pet}`, patch(c, { name: it.pet })]);
    if (!c) {
      // 인투링크에 있고 케어 노트에 같은 번호 카드가 없으면 등록 (같은 번호가 있으면 중복이라 안 만듦)
      if (madeK.has(k)) continue; madeK.add(k);
      if (it.kind === '외래' && it.hold) continue;
      if (!it.pet) { res.lines.push(`⚠ 이름을 못 읽어 등록하지 않음 · ${it.kind} · #${k}`); continue; }
      const recentByHand = x && x.syncOut !== 'ilfix' && x.syncOut !== 'intolink' && (x.dischargedTs || 0) > now - 12 * 3600000;
      if (recentByHand) { res.lines.push(`✋ 그대로 둠 · ${it.pet} #${k} · 오늘 직접 퇴원시킨 카드`); continue; }
      if (x) A.push([`↩ 퇴원 목록에서 되돌림 · ${it.kind} · ${nm(x)}`, back(x, it.kind)]);
      else A.push([`✅ 새로 등록 · ${it.kind} · ${it.pet} #${k}`, add(it, it.kind)]);
      newN++; continue; }
    if (it.kind === '외래') { if (it.hold && (c.category || '외래') === '외래' && c.auto && !inpNms.has(sbNm(c.name))) A.push([`⏸ 보류(${it.hold}) → 퇴원 목록 · ${nm(c)}`, toDis(c, `보류(${it.hold})`)]); continue; }
    if ((c.category || '외래') !== it.kind) {
      if (c.catBy === 'manual') res.lines.push(`✋ 그대로 둠 · ${nm(c)} · 직접 '${c.category || '외래'}'로 바꾼 카드 (인투링크는 ${it.kind})`);
      else A.push([`🏥 ${nm(c)} · ${c.category || '외래'} → ${it.kind}`, patch(c, { category: it.kind, catBy: 'intolink', catAt: Date.now() })]);
    }
  }
  // 날수가 안 맞지만 30일 안에 들어온 입원·호텔 줄: 저절로 바꾸지 않고 앱에서 아이마다 고르게 함 (res.ask)
  res.ask = []; const askK = new Set(), oldNos = new Set();
  for (const u of (d.oldInp || []).filter(u => u.rec)) {
    const nk = sbRoomLike(u.pet) ? '' : sbNm(u.pet), k = sbNo(u.psno); if (k) oldNos.add(k); if (!nk) continue;
    const by = k && cBy[k] && sbNm(cBy[k].name) === nk ? [cBy[k]] : cards.filter(c => sbNm(c.name) === nk);
    if (by.length > 1) { res.lines.push(`⚠ 확인 · ${u.kind} · ${u.pet} · 이름이 같은 카드가 ${by.length}개라 직접 봐 주세요`); continue; }
    const c = by[0];
    if (!c) { res.lines.push(`ℹ 인투링크 ${u.kind}에 있지만 카드가 없어요 · ${u.pet} (${u.dt}부터 · 날수가 안 맞음) · 병원에 있으면 인투벳에서 차트를 한 번 열어 주세요`); continue; }
    if (askK.has(c.id) || (c.category || '외래') !== '외래' || c.catBy === 'manual') continue;
    askK.add(c.id); res.ask.push({ id: c.id, nm: nm(c), kind: u.kind, dt: u.dt });
  }
  // 번호는 못 찾았지만 이름이 같은 외래 카드가 딱 하나면 → 같은 카드(기록 유지)를 호텔·입원으로 옮기자고 제안 (미리보기에서 확인 후 반영)
  const nmK = x => sbRoomLike(x) ? '' : sbNm(x);
  const moved = new Set();
  for (const u of (d.unknown || []).filter(u => u.kind !== '외래')) {
    const key = nmK(u.pet); if (!key) continue;
    const same = cards.filter(c => nmK(c.name) === key);
    if (same.length !== 1) continue;
    const c = same[0]; if (moved.has(c.id) || (c.category || '외래') !== '외래' || c.catBy === 'manual') continue;
    moved.add(c.id);
    A.push([`🏥 ${nm(c)} · 외래 → ${u.kind} (이름이 같아 같은 카드로 봄 · 번호는 못 찾음 · 확인해 주세요)`, patch(c, { category: u.kind, room: u.room || c.room || '', catBy: 'intolink', catAt: Date.now() })]);
  }
  // 인투링크 목록 = 현황. 단, 그 구역(외래 / 입원·호텔)의 인투링크 줄을 '전부' 번호로 찾았을 때만 목록에 없는 카드를 정리
  // (한 줄이라도 번호를 못 찾으면 그게 그 카드일 수 있어서 그 구역은 아무것도 빼지 않음)
  const seenK = new Set(d.items.map(it => it.psno));
  const unkOpd = (d.unknown || []).filter(u => u.kind === '외래').length, unkInp = (d.unknown || []).length - unkOpd;
  const inpCards = cards.filter(c => (c.category || '외래') !== '외래').length, cardNm = new Set(cards.map(c => nmK(c.name)).filter(Boolean));
  const unkInpNoName = (d.unknown || []).filter(u => u.kind !== '외래' && !cardNm.has(nmK(u.pet))).length;   // 이름이 없거나, 그 이름의 카드가 없는 줄(다르게 적힌 같은 아이일 수 있음)이 있으면 아무것도 빼지 않음 · 같은 이름 카드가 있으면 그 카드만 지키고 나머지는 정리
  const inpOK = !unkInpNoName && !(!d.nInp && !(d.oldInp || []).length && inpCards), opdOK = !unkOpd && !unkInpNoName;   // 입원·호텔 줄 번호를 못 찾았으면 '외래에서 막 옮겨간 아이'일 수 있어 외래 정리도 미룸
  const hideNm = new Set([...(d.unknown || []), ...(d.oldInp || [])].filter(u => u.kind !== '외래').map(u => nmK(u.pet)).filter(Boolean));
  const oldO = d.oldOpd || [], oldONo = new Set(oldO.map(o => o.psno).filter(Boolean)), oldONm = new Set(oldO.map(o => nmK(o.pet)).filter(Boolean));
  if (unkInp && inpOK) res.lines.push(`ℹ 인투링크 입원·호텔 중 번호를 못 찾은 줄 ${unkInp}개 · 같은 이름의 카드만 그대로 두고 나머지는 인투링크 기준으로 정리해요`);
  if (!inpOK) res.lines.push(`⚠ 인투링크 입원·호텔을 제대로 읽지 못했거나 누구인지 모르는 줄이 있어서 입원·호텔 카드는 빼지 않았어요`);
  if (!opdOK && !unkOpd) res.lines.push(`⚠ 인투링크 입원·호텔 줄을 다 알아보지 못해서 외래 카드 정리도 미뤘어요`);
  if (unkOpd) res.lines.push(`⚠ 인투링크 외래 중 번호를 못 찾은 줄이 있어서 외래 카드는 빼지 않았어요`);
  for (const c of cards) {
    const k = digits(c.chartNo); if (!k || seenK.has(k)) continue;
    const cat = c.category || '외래';
    if (askK.has(c.id)) continue;   // 앱에서 물어보는 아이
    if (oldNos.has(k)) { res.lines.push(`⏳ 그대로 둠 · ${cat} · ${nm(c)} · 인투링크 입원·호텔에 있는데 날수가 안 맞아요`); continue; }
    if (cat === '외래') {
      if (!opdOK) { notIn++; continue; }
      if (oldONo.has(k) || oldONm.has(nmK(c.name))) { res.lines.push(`⏳ 그대로 둠 · ${nm(c)} · 어제 접수해 아직 대기에 있어요`); continue; }
      if (hideNm.has(nmK(c.name))) { res.lines.push(`⏳ 그대로 둠 · ${nm(c)} · 인투링크 입원·호텔에 같은 이름이 있어요 (번호 확인 전)`); continue; }
      if (!c.auto) { res.lines.push(`✋ 그대로 둠 · 직접 등록한 외래 · ${nm(c)}`); continue; }
      if (!hasRec(c) && !hasOrd(c) && !hasLab(c)) A.push([`🗑 정리 · 외래 · ${nm(c)} (인투링크 대기에 없음 · 기록 없음 · 최근 지운 항목에 보관)`, trashDel(c, '인투링크 대기에 없음')]);
      else A.push([`📤 퇴원 목록으로 · 외래 · ${nm(c)} (인투링크 대기에 없음 · ${hasRec(c) || hasOrd(c) ? '기록 있음' : labErr ? '검사 결과를 확인 못 해 안전하게' : '검사 결과 있음'})`, toDis(c, '인투링크 대기에 없음')]);
    } else {
      if (!inpOK) { notIn++; continue; }
      if (sbRoomLike(c.name)) { res.lines.push(`⚠ 그대로 둠 · ${cat} · ${nm(c)} · 방 이름이 이름으로 들어간 카드예요 · 인투벳에서 이 번호가 누구인지 확인해 주세요`); continue; }
      if (hideNm.has(nmK(c.name))) { res.lines.push(`⏳ 그대로 둠 · ${cat} · ${nm(c)} · 인투링크에 같은 이름 줄이 있는데 번호나 입원일을 확인하지 못했어요`); continue; }
      if (c.catBy === 'manual' || !c.auto) { res.lines.push(`✋ 그대로 둠 · ${cat} · ${nm(c)} · 직접 ${c.catBy === 'manual' ? "'" + cat + "'로 바꾼" : '등록한'} 카드 (인투링크 ${cat} 목록에는 없어요)`); continue; }
      A.push([`📤 퇴원 처리 · ${cat} · ${nm(c)} (인투링크 ${cat} 목록에 없음)`, toDis(c, `인투링크 ${cat} 목록에 없음`)]);
    }
  }
  if (notIn) res.lines.push(`ℹ 번호를 다 못 찾은 구역이라 그대로 둔 카드 ${notIn}개`);
  const noNo = cards.filter(c => !digits(c.chartNo)).length;
  if (noNo) res.lines.push(`ℹ 동물번호가 없는 카드 ${noNo}개는 비교하지 못했어요`);
  if (res.apply) { const done = []; for (const [t, f] of A) { try { await f(); done.push(t); } catch (e) { done.push('⚠ 실패 · ' + t + ' · ' + e.message); } } res.lines = [...done, ...res.lines]; }
  else res.lines.unshift(...A.map(a => a[0]));
  res.nAct = A.length;
  return put();
}
