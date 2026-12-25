# 인수인계: 🩺 바이탈 시트 (현황판 즉석 측정 + 정기 계획) — 다른 계정에서 이어서 하기

> **끝난 일의 옛 기록이에요(PR 131 머지됨).** 지금 상태는 `docs/handoff.md`를 봐요. 아래는 왜 이렇게 만들었는지 찾을 때만 읽어요.

먼저 `CLAUDE.md`를 읽으세요(일하는 방식·머지 규칙). 이 문서는 **당시 하던 일**만 적었어요.
**현재 상태: 구현·테스트 완료, PR #131로 올림(머지는 코드맨이 "머지"라고 할 때만).** 아래 §3·§9는 만든 설계 기록이에요. 남은 일은 PR 본문의 "확인 못 한 것"(폰 폭·공용 기기·방 크기 실측)을 코드맨 확인으로 마무리하는 것이에요. 구현은 `index.html`의 `vsHtml/vsSave/vsUndo` 등(검색: `세로 바이탈 시트`), 테스트는 `tests/vsheet_t.py`. (환자 정보·키·캡처는 이 문서에도 없어요.)

## 1. 왜 하나 (코드맨 요청)
- 현황판 처치표의 🩺 측정은 "정기 처치(간격을 정해 둔 것)"에만 값을 적을 수 있어요. **그때그때 즉석으로** 심박·호흡·체온·혈압을 (지금이든 지난 시각이든) 적을 곳이 없어서 간호사들이 처치표를 잘 안 써요.
- 직원들은 종이/현황 모양(**항목은 위, 시간은 왼쪽 세로**)으로 바이탈을 적어 왔어요. 처치표도 그 모양과 같이 보이게 하고 싶어요.
- **약물(💊) 쪽은 건드리지 않아요** (수의사들이 만족).

## 2. 이미 있는 것 (새로 만들지 말 것)
- 그래프·표를 그림으로 복사·저장: 차트 복사 보드의 `📊 바이탈` 카드 `vitImgCard` → `표 그림 / 그래프 그림 / ⬇ 사진 파일` (`vitImgCopy`, `vitImgSave`, `vitRows`). 케어 카드의 `📈 바이탈`(`vgBtn`→`vgOpen`, `vgCopy`, `vgSave`).
- 경보 `vaList`(⚠), 목표 범위 `p.vr`, 값 입력 팝업(심박/호흡 탭 세기, 체온 ±/슬라이더).
- 이 기능들은 모두 `p.tasks[].h[]`(처치 이력)의 `v`(`{hr,rr,t,bp,bg}`)를 읽어요. **즉석 값도 같은 곳에 저장하면 코드 변경 없이 그래프·차트복사·경보에 들어가요.**

## 3. 합의한 설계 (코드맨과 그림 시안으로 확인함)
1. **현황판 🩺 칸을 누르면** 그 환자의 **세로 바이탈 시트**가 펴져요(기존 `.txgp` 패널 자리, `txGrid` 안 `pane`).
   - 열 = 심박·호흡·체온·혈압(혈당은 접어서), 줄 = 한 번 잰 시각(분 단위).
   - 누른 시각의 입력 줄이 미리 있어요. 현재 시간대면 "지금", 지난 칸이면 그 시각 + **🕒 늦게 적음** 표시, 시각 수정 가능.
   - 4개를 한 번에 입력(안 잰 칸은 비움). 터치 최소화.
2. **항목(열)마다 정기 계획 표시**: 정기 있음 = 초록 머리 + `⏰ N시간마다`(색만 쓰지 말고 글자도), 없음 = 회색 머리 + `＋ 정기 추가`. 정기 시각 칸은 연한 초록, 예정 칸은 주황. 초록 머리를 누르면 간격 변경/끄기.
3. **＋ 정기 추가**: (a) 이미 있는 정기와 **시각 맞추기**(같은 간격·다음 시각) 또는 (b) **별도**(간격 1h·2h·4h·6h·8h·BID + 첫 시각). 정기가 없으면 맞추기는 숨김. `tAddOne`(+`VSPLIT`, `bidSnap`), `txgev` 재사용.
4. **정기와 겹칠 때**: 정기 예정 앞 3시간 안(기존 `tooEarly` 규칙)에 그 항목을 적으면 그 정기 처치를 `tDone`로 완료 처리(중복 방지). 정기와 무관하면 **즉석 기록**. 선택 체크박스 "다음 정기 시각도 지금부터 다시 세기"(기본 꺼짐).
5. **한 번에 적은 여러 항목은 기록 글 한 줄**로 묶기(예: `✓ 바이탈 HR 128 · RR 34 · T 38.7 · 처치: 이름`) + 같은 `lid` 공유 → `vitRows`가 한 줄로 봄. (확인 필요: 지금 `tDone`을 항목별로 부르면 로그가 항목 수만큼 생겨요. 묶는 헬퍼가 필요할 수 있어요.)
6. **현황판 칸 표시**: 1시간 안 1~2회는 값 그대로, **3회 이상은 `⚡N회 · 마지막 HR128`** 요약, 기준 밖 값이 있으면 빨강. 시트(안쪽)에는 분 단위 전부. 즉 바깥 칸=1시간 요약, 안쪽=세분화.
7. 30분 같은 짧은 간격 정기는 안 만듦(최소 1h). 더 자주 재는 환자는 즉석으로 계속 적게 함. "⚡ 집중 모니터링" 수동 표시는 **자동 요약이 부족할 때만** 나중에.

## 4. 저장 방식 (결정 필요 → Opus 계획서에서 확정할 것)
- 안: 환자별 **숨김 처치 하나**(`off:true`, `every:0`, 이름에 '바이탈', adhoc 표식)의 `h[]`에 즉석 값 저장. `vgSer/vitRows/vaList/현황판 칸(bk)`이 그대로 읽는지 확인해야 해요.
- 주의: 이 숨김 처치가 **처치 관리 목록(`txgMg`), `tasksOf`, 지연 계산(`tStat`), 처치 탭, 알림에 새어 나오면 안 돼요.** 새지 않는 방법을 먼저 grep으로 확인.
- 방 크기: 이력 60개 제한 유지(`tDone`의 `slice(-60)`), 즉석 처치 환자당 1개 → 크지 않음(추정). 만든 뒤 실제 크기를 재서 PR에 적기. 기록 글 줄을 항목 수만큼 만들지 않는 게 방 크기·차트복사 모두에 중요.

## 5. 관련 코드 위치 (`index.html`, 줄 번호는 바뀔 수 있음)
`txGrid` ~2286 · `mCell/bk` ~2310 · `txgMg` ~2335 · `tAddOne/VSPLIT` ~2819 · `tDone` ~2830 · `VKEYS/VK/vKinds` ~3126·3153 · `vgSer` ~2210 · `vitRows/vitImgCard` ~7012·7035 · 액션 테이블 ~7440(`txgsel`, `txgev`, `txged`, `txgdl` …).

## 6. 지켜야 할 규칙 (CLAUDE.md 발췌)
- 변경은 PR로, **머지는 코드맨이 "머지"라고 할 때만**.
- `index.html`을 바꾸면 맨 아래 `<span id="appv">` 버전을 올려요(파란 새 버전 배너).
- `docs/app-features.md` 표, `tests/README.md`도 같은 PR에서 고쳐요. 테스트는 `tests/*_t.py`(가짜 Firebase), 끝에 `errors []`.
- 환자 이름·전화·보호자·키·실제 캡처는 저장소에 넣지 않아요(테스트는 가짜 이름).
- 확인 못 한 것(태블릿 터치, 폰 폭, 서버 PC)은 PR에 솔직히 적어요.

## 7. 다음 할 일 (순서)
1. (Opus 설계 에이전트 계획서가 있으면 아래 §8에 붙임) 없으면 §3·§4대로 직접 코드 확인하며 계획 확정.
2. 숨김 처치가 새어 나가는 곳 확인 → 저장 방식 확정.
3. 시트 + 항목별 정기 머리 + 정기 추가(맞추기/별도) + 한 줄 기록 + 칸 요약(⚡) 구현.
4. 테스트 추가(`tests/vsheet_t.py` 같은 이름), 기존 처치표 테스트(`txgrid` 관련) 기준선 먼저 돌려 보기.
5. `appv` 올리기, docs 표 고치기, PR 올리고 "머지할까요?" 묻기.

## 8. 이어서 할 때 코드맨에게 확인할 것
- 시안 사진은 대화에만 있어요(저장소에 없음). 모양은 §3대로 다시 그려 보여 주고 시작하면 좋아요.
- 폰(좁은 화면)에서 열 4~5개가 답답하지 않은지는 아직 아무도 확인하지 못했어요.

---
## 9. Opus 구현 계획서 (요약 · 이대로 구현하면 돼요)

**저장**: 정기 처치에 해당하는 값은 그 처치 `h[]`에, 아닌 값은 환자별 숨김 처치(`adhoc:true, off:true, every:0, due:0`, 랜덤 id)의 `h[]`에. **한 번에 적은 값 = lid 1개 공유 + 로그 1줄.** 숨김 처치 이름에 `바이탈`을 넣지 말 것(`vSplitOld`가 3개로 쪼개 BP·BG가 사라짐) → `ADH_NM="즉석 측정 · 심박·호흡·체온·혈압·혈당"`. 고정 id 금지(`tkMerge`가 서버 같은 id 있으면 내 것을 버림).

**기존 코드 수정**
| 위치 | 변경 |
|---|---|
| `tDone` | 옵션 `o.lid`(그 lid 사용), `o.nolog`(로그 줄 생략) 추가 |
| `txGrid` 🩺 pane | `k==="m"`이면 `vsHtml(p,i,st)` + "그 밖의 관찰"(vKinds 빈 처치만 `row(p,t)`) + ⚙ 관리. 자동 접기 안 함(`Q.txgAct=null`) |
| `mCell` | 분 단위로 묶어 세기: 1~2회 값 그대로, 3회↑ `⚡N회 · 마지막 HR128`, 기준 밖 있으면 `cls="r"` |
| `vitRows`(~7012) | 같은 lid의 `v`를 합침 |
| `tkChartTxt`(~2780) | `H[lid]`를 배열로 모아 바이탈 묶음이면 v 합침 |
| `vSplitOld`(~2718) | `t.adhoc`면 건너뜀 |
| `tkGrid`(~2739) | `!t.adhoc` 필터 (누수①) |
| `tUndo`(~2753) | adhoc이면 `off=false`/due 복원 안 함, 같은 lid h가 남으면 로그 다시 씀 (누수②) |
| `tkundolog`(~7440) | 같은 lid h 전부 찾아 2개↑면 `vsUndo` (누수③) |
| `qRender`(~3749) | `if(vsTyping()){Q.pend=true;return}` |

**새 함수**: `vsAdh(p,make)`, `vsReg(p,k)`(정기 처치 찾기: `!off&&!adhoc&&every&&!isDrug&&!isFx&&vKinds(t).includes(k)`), `vsRows(p,t0,t1)`(분별 묶음 + 정기 예정), `vsSave(p)`, `vsLogTxt(v,by)`=`✓ 바이탈 HR 128 · RR 34 · T 38.7 · 처치: 이름`, `vsUndo(p,lid)`, `vsTyping()`.

**vsSave 요지**: 시각 파싱(미래 막음) → 값 범위 `VK[k].min/max` 검사(벗어나면 저장 중단, 자동 보정 금지) → 같은 분·같은 키 중복 막음 → 키마다 `vsReg`로 정기 처치 찾아 `t.due<=at+3h`(또는 "다시 세기" 켜짐)이면 그 처치 묶음(`G[t.id]`)에, 아니면 `rest`(즉석) → 처치마다 `tDone(...,{v,at,lid,nolog:1})` **1번만**(같은 처치에 같은 lid 2번이면 `tkMerge`가 하나 버림) → `rest`는 숨김 처치 h에 push(`due:at`) → `p.logs.unshift` 1줄 → 다시 세기면 `t.due=at+every*H`(BID는 `bidAfter(at)`) → `tapLog("바이탈 입력")`, 저장.

**시트 HTML**: `.txgp.vs` > `.vsw`(가로 스크롤) > `table.vst`; 머리 `button.vsh`(`.on`=초록, `<small>⏰ 2시간마다</small>` / `＋ 정기 추가`), 기록 줄(정기값 `td.rg`), 예정 줄 `td.pl`, 입력 줄 `tr.vsin`(`input[type=time].vsti` + `input.vsi[inputmode=decimal][data-k]`), `다음 정기 시각도 지금부터 다시 세기` 체크, `저장`. 색은 초록·회색·주황·빨강 **4가지만**. 혈당(BG) 열은 기록/정기 있을 때나 `＋BG` 누르면만 보임. 모바일은 가로 스크롤 + 시각 열 sticky. 입력 줄 초기 시각: 지금 칸=지금, 과거 칸=그 칸의 정기 예정 시각(없으면 정각)+`늦게 적음`(입력 시각이 지금−15분보다 앞일 때만, "N분 전"은 없음·미래 시각엔 안 붙임), 미래 칸은 저장 때 막음. Enter=저장. draft는 `Q.vs`에 input마다 저장.
CSS(한 줄): `.vsw{overflow-x:auto}.vst{border-collapse:collapse;width:100%;font-size:13px}.vst th,.vst td{padding:3px 4px;text-align:center;border-bottom:1px solid var(--line)}.vsh{width:100%;border:0;border-radius:8px;background:#eef0f3;color:#667;font-weight:700}.vsh.on{background:#d9f2e4;color:#0f6b3f}.vsh small{display:block;font-size:10.5px;font-weight:600}.vst td.rg{background:#eefaf3}.vst td.pl{background:#fff1dc;color:#8a5200}.vst .bad{color:#b42318;font-weight:700}.vsi{width:100%;min-width:44px;height:34px;text-align:center}.vsin{background:var(--soft)}`

**이벤트(액션 테이블 ~7442)**: `vsk`(열 설정 줄 열기/닫기 `Q.vsCfg`), 정기 있음 → 기존 `txgev`(간격) + `vsoff`(끄기+로그), 정기 없음 → "맞추기" 칩(같은 every·due끼리 묶어 `HR에 맞추기 · 2h · 다음 14:00`, 정기 없으면 숨김, `vsadd`) / "별도"(첫 시각 칩 + 간격 버튼 → `tAddOne(p,VSN[k],v,due)`+로그; `VSN={hr:"심박수 측정",rr:"호흡수 측정",t:"체온 측정",bp:"혈압 측정",bg:"혈당 측정"}`), `vsbg`, `vsre`, `vssave`, `vsdel`(줄 ✕=`vsUndo`), input 위임 리스너. `txgsel`에서 `Q.vsCfg=null;Q.vs=null`.

**엣지**: BID는 `t.due`(bidSnap) 기준·다시 세기는 `bidAfter(at)`; 야간 간격은 `every/due`만 바뀌니 다시 그리기만; 호텔도 허용; 60개 제한 `slice(-60)`; 숨김 처치 두 기기 동시 생성돼도 읽는 쪽이 전부 돌아서 OK; 공용 기기 `whoSlotQ`는 정기 처치에만.

**테스트 `tests/vsheet_t.py`** (`txgcell_t.py` 틀 복사): ①🩺 지금 칸 → `.vs`, 입력 시각=지금, HR 머리 `.on`+'2시간마다' ②HR·RR·T 저장 → HR 처치 h+1·due 이동, 숨김 처치 `adhoc/off`에 `v={rr,t}`, 로그 새 줄 **1개**, 두 h lid 같음 ③`vitRows` 1줄·3키, `vgSer` 각 1점, `tkChartTxt`에 `- 바이탈: HR 128 · RR 34 · T 38.7` ④누수: 모니터링표/`tasksOf`/`lateN`/`txgMg`에 '즉석 측정' 없음, `vSplitOld` 뒤에도 그대로 ⑤처치 탭 ✕ → h 둘+로그 지워지고 숨김 `off` 유지 ⑥과거 칸 '늦게 적음'·미래 칸엔 없음 ⑦3회 → `⚡3회`, HR 250 → `.r` ⑧RR 200 저장 막힘·같은 분 중복 막힘 ⑨RR 정기 추가→맞추기(every·due 같음), 정기 없는 환자는 맞추기 안 보임, BID due 09:30/20:30 ⑩초록 머리→끄기 ⑪다시 세기 → due=at+2h ⑫입력 중 `render()`해도 값 유지 ⑬errors [].
**고칠 기존 테스트**: `txgcell_t.py` ~108~114줄(🩺 pane `txdo` 숫자판·"기록하면 접힘" → 시트 저장·안 접힘), `txgmg_t.py` ~93줄~ 확인. 같이 돌릴 것: `vitalert_t, vimg2_t, ivjump_t, who_t, tklive_t`.
**문서**: `tests/README.md` 줄 추가, `docs/app-features.md` 처치 현황판 행에 "🩺 칸 → 세로 바이탈 시트", `#appv` 올리기.

**확인 못 한 것**: `whoSlotApply`(~3485) 로그 끝 ` · 처치: 이름` 치환과 묶음 로그 형식 호환; `tkChartTxt` 정렬(첫 h의 t 사용); 분 단위 묶음은 1분 내 다른 사람 값이 한 줄로 보일 수 있음; `vaTick`/알림 등 `p.tasks`를 off 필터 없이 쓰는 곳은 구현 뒤 `grep -n "\.tasks" index.html`로 재확인; `tSets`·오더 세트·퇴원 요약·`ckHist`에 숨김 처치가 나오는지 테스트 1줄 권장.

## 12/15 오후 손질 (스크롤 튐·가려짐·단어)
- **원인**: `qRender()`가 `#scr` 안을 통째로 다시 그려(30·60초마다·다른 기기 변경 때마다) 스크롤 칸(`.txwrap`·`#txI/#txH`·`.qbody.tabl/.nsb`·`.txgw`)이 새로 만들어져 맨 위로 튀었음 → `qScrSave/qScrBack`으로 같은 화면이면 위치를 저장했다 되돌림(PC·폰·태블릿 모두 재현·해결).
- 창 아래 여백: `.txwrap`/`.txsec`에 `padding-bottom: 32px + safe-area`, `.txgpr{scroll-margin}`. 예정 줄은 가까운 3개만(창이 짧아져 폰에서 저장 버튼이 안 가림).
- 단어: 지난 정기 `지남 N분`, 앞은 `예정`, 지난 시각 입력은 `늦게 적음`만(시간 없이), 미래 시각엔 표시 없음. 간호사 폰·현황판 구역의 "늦음" 숫자는 "지남"으로 통일.
- 못 확인: 실제 폰(iOS 주소창·가상 키보드)은 에뮬레이션만 해 봄.
