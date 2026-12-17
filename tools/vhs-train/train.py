# 📏 척추 경계 학습 (GPU 있으면 GPU, 없으면 CPU).
#   python train.py <자료 폴더>            → 교차 검증 점수표만 보여줘요(저장 안 함)
#   python train.py <자료 폴더> --save     → 점수표 뒤에 모든 자료로 한 번 더 학습해서 out/ 에 저장(+ONNX)
# 비교하는 방식 (같은 자료·같은 기준):
#   앱    : 지금 앱의 자동 눈금(밝기 규칙)
#   1차원 : 밝기 줄 → 작은 신경망 → 경계 봉우리(간격은 앱의 자기상관 간격)
#   띠    : 척추를 곧게 편 띠 사진 → 미리 학습된 사진 모델(ResNet18) → 경계 봉우리 + 간격 예측
# 결과 만들기: 확실한 봉우리에 경계를 붙이고, 빈 곳은 간격(Pref)으로 똑같이 나눠 채워요(peak_fill).
import argparse, json, math, os, random, sys, time
import numpy as np
import torch, torch.nn as nn, torch.nn.functional as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vhs_data import *
from vhs_data import _box

STRIDE = 4         # 띠 모델의 출력 칸 하나 = 입력 4칸
SIG = 1.3          # 정답 위치 주변 번짐(출력 칸)
WIN = 512          # 학습할 때 뽑는 토막 길이(입력 칸)
PMIN, PMAX = 14.0, 80.0   # 한 칸 간격 탐색 범위(입력 칸, T4 길이=256 기준)


# ---------- 점 찍는 동안만 양보 ----------
class Yielder:
    """📏 측정 창(제목에 'VLAS 측정')이 맨 앞에 있는 동안만 학습을 느리게 해서 컴퓨터가 안 끊기게 하고,
    그 밖에는 최대 속도로 돌려요. (윈도우 전용 · 다른 곳에서는 아무것도 안 해요)
    양보할 때: 프로세스 우선순위를 '보통 이하'로 내리고, 한 단계 끝날 때마다 GPU 일을 끝낸 뒤 쉬어서 화면 그리기에 GPU를 내줘요."""
    def __init__(self, enabled=True, title='VLAS 측정', hold=8.0, duty=0.2, fg=None):
        self.title, self.hold, self.duty = title, hold, max(0.05, min(1.0, duty))
        self.fg = fg or self._win_fg if (enabled and sys.platform == 'win32') or fg else None
        self.last_seen = -1e9; self.last_check = 0.0; self.yielding = False; self.t_step = time.time()
    @staticmethod
    def _win_fg():
        import ctypes
        u = ctypes.windll.user32; h = u.GetForegroundWindow(); n = u.GetWindowTextLengthW(h)
        b = ctypes.create_unicode_buffer(n + 1); u.GetWindowTextW(h, b, n + 1); return b.value
    def _prio(self, low):
        try:
            import ctypes; k = ctypes.windll.kernel32
            k.SetPriorityClass(k.GetCurrentProcess(), 0x4000 if low else 0x20)   # 보통 이하 / 보통
        except Exception: pass
    def tick(self, dev=None):
        """학습 한 단계가 끝날 때마다 불러요."""
        if not self.fg: return
        now = time.time()
        if now - self.last_check > 0.5:
            self.last_check = now
            try:
                if self.title in (self.fg() or ''): self.last_seen = now
            except Exception: pass
            want = now - self.last_seen < self.hold
            if want != self.yielding:
                self.yielding = want; self._prio(want)
                print('  [측정 창이 앞에 있어요 → 학습을 천천히 해서 양보해요]' if want else '  [측정이 끝났어요 → 학습을 최대 속도로 돌려요]', flush=True)
        if self.yielding:
            if dev == 'cuda':
                try: torch.cuda.synchronize()
                except Exception: pass
            busy = time.time() - self.t_step
            time.sleep(min(1.0, busy * (1 / self.duty - 1)))
        self.t_step = time.time()


YIELD = Yielder(False)


# ---------- 자료 준비 ----------
def prep(c):
    f, pos = strip(c)
    L4 = length_px(c['t4']); k = NORM / L4
    T = [t * k for t in truth_s(c, pos) if t > 0]          # 정답 경계(입력 칸 단위, 0=T4 시작은 뺌)
    band, _ = band_image(c)
    f2 = highpass(f)
    n = int(len(f) * k); xs = np.linspace(0, len(f) - 1, n)
    a = np.interp(xs, np.arange(len(f)), f2); a = a / (a.std() + 1e-6)
    b = np.interp(xs, np.arange(len(f)), (f - _box(f, 60)).astype(np.float32)); b = b / (b.std() + 1e-6)
    ap_ = autocorr_period(f2)
    return dict(band=band, x1=np.stack([a, b]).astype(np.float32), T=T, k=k, f2=f2,
                per=truth_period_cols(T), pref_app=(ap_ * ACAL * k) if ap_ else NORM * 0.13)


def heat(T, n, stride=1):
    g = np.arange(n, dtype=np.float32); y = np.zeros(n, np.float32)
    for t in T: y = np.maximum(y, np.exp(-0.5 * ((g - t / stride) / SIG) ** 2))
    return y


# ---------- 모델 ----------
class Net1D(nn.Module):
    def __init__(s, ch=32):
        super().__init__()
        s.inp = nn.Conv1d(2, ch, 5, padding=2)
        s.blocks = nn.ModuleList([nn.Conv1d(ch, ch, 5, padding=2 * d, dilation=d) for d in (1, 2, 4, 8, 16, 1)])
        s.norms = nn.ModuleList([nn.GroupNorm(4, ch) for _ in s.blocks]); s.out = nn.Conv1d(ch, 1, 1)
    def forward(s, x):
        h = F.gelu(s.inp(x))
        for cv, nm in zip(s.blocks, s.norms): h = h + F.gelu(nm(cv(h)))
        return s.out(h)[:, 0], None


class NetBand(nn.Module):
    """미리 학습된 ResNet18의 앞부분(stride 8)으로 띠 사진을 보고, 세로를 눌러 가로 방향(척추 방향) 1차원 신호로 만든 뒤
    경계 위치(히트맵)와 한 칸 간격(T4 길이 대비 로그)을 내요."""
    def __init__(s, pretrained=True):
        super().__init__()
        import torchvision
        w = None
        if pretrained:
            try: w = torchvision.models.ResNet18_Weights.IMAGENET1K_V1
            except Exception: w = None
        try: r = torchvision.models.resnet18(weights=w)
        except Exception as e:
            print('⚠ 미리 학습된 가중치를 못 받았어요(%s) → 처음부터 학습(성능이 낮아져요)' % str(e)[:80]); r = torchvision.models.resnet18(weights=None); w = None
        s.pretrained = w is not None
        s.stem = nn.Sequential(r.conv1, r.bn1, r.relu, r.maxpool); s.l1, s.l2 = r.layer1, r.layer2
        s.up = nn.ConvTranspose1d(256, 96, 4, 2, 1)
        s.h = nn.Sequential(nn.Conv1d(96, 96, 5, padding=2), nn.GroupNorm(8, 96), nn.GELU(), nn.Conv1d(96, 96, 5, padding=4, dilation=2), nn.GroupNorm(8, 96), nn.GELU())
        s.out = nn.Conv1d(96, 1, 1)
        s.per = nn.Sequential(nn.Linear(256, 64), nn.GELU(), nn.Linear(64, 1))
    def forward(s, x):                     # x: (B,1,H,W) 띠 사진(사진마다 평균0·표준편차1로 맞춤)
        f = s.l2(s.l1(s.stem(x.expand(-1, 3, -1, -1))))          # (B,128,H/8,W/8)
        z = torch.cat([f.mean(2), f.amax(2)], 1)                  # (B,256,W/8)
        h = s.h(s.up(z))                                          # (B,96,W/4)
        return s.out(h)[:, 0], s.per(z.mean(2))[:, 0]


# ---------- 학습 ----------
def norm_band(b):
    return ((b - b.mean()) / (b.std() + 1e-6)).astype(np.float32)


def sample(P, bs, rng, kind):
    X, Y, R, M = [], [], [], []
    for _ in range(bs):
        d = P[rng.randrange(len(P))]; sc = rng.uniform(0.85, 1.2)            # 크기 흔들기(가로)
        if kind == 'band':
            im = norm_band(d['band']); h, n = im.shape; m = int(n * sc)
            xs = np.linspace(0, n - 1, m)
            im2 = np.stack([np.interp(xs, np.arange(n), r) for r in im])
            dy = rng.randint(-14, 14)                                         # 중심선이 위아래로 틀어진 경우
            im2 = np.roll(im2, dy, 0)
            T = [t * sc for t in d['T']]; per = d['per'] * sc; st = STRIDE
            x = im2[None]
        else:
            x0 = d['x1']; n = x0.shape[1]; m = int(n * sc); xs = np.linspace(0, n - 1, m)
            x = np.stack([np.interp(xs, np.arange(n), r) for r in x0]); T = [t * sc for t in d['T']]; per = d['per'] * sc; st = 1
        w = x.shape[-1]; y = heat(T, w // st if kind == 'band' else w, st)
        if w > WIN:
            s0 = rng.randrange(0, (w - WIN) // 16 + 1) * 16; x = x[..., s0:s0 + WIN]
            y = y[s0 // st:(s0 + WIN) // st]; mk = np.ones(len(y), np.float32)
        else:
            pad = (-w) % 16 if kind == 'band' else 0; padn = WIN - w
            x = np.pad(x, [(0, 0)] * (x.ndim - 1) + [(0, padn)]); ylen = WIN // st
            mk = np.zeros(ylen, np.float32); mk[:len(y)] = 1; y = np.pad(y, (0, ylen - len(y)))
        x = x * rng.uniform(0.75, 1.3) + rng.uniform(-.2, .2) + np.random.randn(*x.shape).astype(np.float32) * 0.04
        X.append(x); Y.append(y); R.append(math.log(per / NORM)); M.append(mk)
    return [torch.tensor(np.array(v), dtype=torch.float32) for v in (X, Y, R, M)]


def fit(P, kind, dev, steps, seed, pretrained=True):
    torch.manual_seed(seed); rng = random.Random(seed); np.random.seed(seed)
    net = (NetBand(pretrained) if kind == 'band' else Net1D()).to(dev)
    opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-3)
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=steps)
    bs = 8 if kind == 'band' else 32
    for i in range(steps):
        net.train(); X, Y, R, M = [t.to(dev) for t in sample(P, bs, rng, kind)]
        lg, per = net(X)
        loss = (F.binary_cross_entropy_with_logits(lg, Y, pos_weight=torch.tensor(10., device=dev), reduction='none') * M).sum() / M.sum().clamp(min=1)
        if per is not None: loss = loss + 4 * F.smooth_l1_loss(per, R, beta=0.05)
        opt.zero_grad(); loss.backward(); opt.step(); sch.step(); YIELD.tick(dev)
    return net


# ---------- 예측 → 격자 ----------
def predict(net, d, kind, dev):
    net.eval()
    with torch.no_grad():
        if kind == 'band':
            im = norm_band(d['band']); w = im.shape[1]; pad = (-w) % 16
            x = torch.tensor(np.pad(im, ((0, 0), (0, pad)))[None, None]).to(dev); lg, per = net(x)
            p = torch.sigmoid(lg)[0].cpu().numpy()[:(w + STRIDE - 1) // STRIDE]; return p, STRIDE, float(per[0]) if per is not None else None
        x = torch.tensor(d['x1'][None]).to(dev); lg, _ = net(x); return torch.sigmoid(lg)[0].cpu().numpy(), 1, None


def peak_fill(p, stride, Pref, thr=0.5):
    """히트맵의 확실한 봉우리(thr 이상)에 경계를 붙이고, 봉우리 사이 빈 곳은 간격 Pref(입력 칸)로 똑같이 나눠 채워요.
    (정해진 격자(0,P,2P…)는 간격이 점점 커지는 척추에서는 조금씩 어긋나서, 봉우리에 붙이는 쪽이 더 맞아요.)
    반환: 경계 위치(입력 칸) 목록(0 포함)."""
    n = len(p)
    idx = [i for i in range(1, n - 1) if p[i] >= thr and p[i] >= p[i - 1] and p[i] >= p[i + 1]]
    keep = []
    for i in sorted(idx, key=lambda i: -p[i]):
        if all(abs(i - j) * stride >= 0.6 * Pref for j in keep): keep.append(i)
    pos = []
    for i in sorted(keep):
        y0, y1, y2 = p[i - 1], p[i], p[i + 1]; den = y0 - 2 * y1 + y2
        pos.append((i + (0.5 * (y0 - y2) / den if den < 0 else 0.0)) * stride)
    pos = [x for x in pos if x >= 0.5 * Pref]            # T4 시작(0)과 너무 가까운 봉우리는 버려요
    act = np.where(p >= 0.2)[0]; xend = max([(act[-1] + 1) * stride] + pos) if len(act) else (pos[-1] if pos else Pref * 3)
    B = [0.0]
    for x in pos:
        m = max(1, int(round((x - B[-1]) / Pref)))
        a0 = B[-1]; B += [a0 + (x - a0) * j / m for j in range(1, m + 1)]
    while B[-1] + Pref * 0.75 < xend: B.append(B[-1] + Pref)
    return B if len(B) >= 3 else None


def head_grid(per_log, xend=NORM * BLEN):
    P = NORM * math.exp(per_log); return [0.0] + [k * P for k in range(1, int(xend / P) + 1)]


# ---------- 점수 ----------
def score_case(c, d, Bcols):
    """경계(입력 칸 단위) → VHS 오차, 간격 오차(%), 정답 경계 맞춤률(0.3칸 간격 안)."""
    if not Bcols or len(Bcols) < 3: return None
    Bpx = [b / d['k'] for b in Bcols]
    v = vhs_from_boundaries(c, Bpx)
    Tc = [0.0] + d['T']; P = float(np.mean(np.diff(Bcols))); Pt = d['per']
    hit = np.mean([min(abs(t - b) for b in Bcols) <= 0.3 * Pt for t in d['T']])
    return v - c['vhs'], 100 * (P - Pt) / Pt, 100 * hit


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('folder'); ap.add_argument('--steps', type=int, default=800)
    ap.add_argument('--folds', type=int, default=0, help='0=자료 12건 이하면 한 건씩 빼기, 아니면 5등분')
    ap.add_argument('--seeds', type=int, default=3, help='씨앗 수(평균을 내서 우연을 줄여요)')
    ap.add_argument('--models', default='1d,band'); ap.add_argument('--no-pretrained', action='store_true')
    ap.add_argument('--save', action='store_true'); ap.add_argument('--out', default='out')
    ap.add_argument('--no-yield', action='store_true', help='측정 창이 앞에 있어도 양보하지 않고 계속 최대 속도로')
    ap.add_argument('--yield-duty', type=float, default=0.2, help='양보할 때 일하는 비율(0.2 = 20%%만 쓰고 80%%는 쉼)')
    a = ap.parse_args()
    dev = 'cuda' if torch.cuda.is_available() else 'cpu'
    global YIELD; YIELD = Yielder(not a.no_yield, duty=a.yield_duty)
    if YIELD.fg: print('측정 창(제목에 "VLAS 측정")이 맨 앞에 있는 동안만 학습을 천천히 해요. 끄려면 --no-yield')
    print('계산 장치:', dev, torch.cuda.get_device_name(0) if dev == 'cuda' else '(GPU 없음 → CPU로 느리게 돌아가요)')
    cases = load_cases(a.folder)
    if not cases: print('쓸 수 있는 자료가 없어요.'); return
    if len(cases) < 5: print('자료가 5건 미만이에요. 점수는 참고만 하세요.')
    P = [prep(c) for c in cases]; n = len(cases); K = a.folds or (n if n <= 12 else 5)
    idx = list(range(n)); random.Random(1).shuffle(idx); fold = [idx[i::K] for i in range(K)]
    kinds = [m for m in a.models.split(',') if m]
    R = {'app': {}}; [R.setdefault(m, {}) for m in kinds]; R['band+head'] = {} if 'band' in kinds else None
    # 앱 방식
    for i, c in enumerate(cases):
        B = baseline_boundaries(P[i]['f2'])
        R['app'][i] = [score_case(c, P[i], [b * P[i]['k'] for b in B])] if B else [None]
    t0 = time.time()
    for kind in kinds:
        pre = not a.no_pretrained
        for si in range(a.seeds):
            for fi, te in enumerate(fold):
                net = fit([P[i] for i in idx if i not in te], kind, dev, a.steps, seed=si * 100 + fi, pretrained=pre)
                for i in te:
                    p, st, pl = predict(net, P[i], kind, dev)
                    Pref = NORM * math.exp(pl) if pl is not None else P[i]['pref_app']          # 띠: 예측한 간격 · 1차원: 앱의 자기상관 간격
                    R[kind].setdefault(i, []).append(score_case(cases[i], P[i], peak_fill(p, st, Pref)))
                    if kind == 'band' and pl is not None:
                        R['band+head'].setdefault(i, []).append(score_case(cases[i], P[i], head_grid(pl)))
            print('  %s 씨앗 %d/%d 끝 (%.0f초)%s' % (kind, si + 1, a.seeds, time.time() - t0, '' if kind != 'band' else (' · 미리 학습된 모델' if net.pretrained else ' · ⚠ 미리 학습 안 됨')), flush=True)
    names = {'app': '현재 앱 방식', '1d': '1차원(봉우리+앱 간격)', 'band': '띠(봉우리+예측 간격)', 'band+head': '띠: 예측 간격 격자만'}
    print('\n방식 | VHS 평균|오차| | 최대 | 치우침 | 간격 오차 %(평균 절대) | 경계 맞춤률')
    for m in ['app'] + kinds + (['band+head'] if R.get('band+head') else []):
        rows = [r for v in R[m].values() for r in v if r]
        if not rows: print(names[m], '| 결과 없음'); continue
        e = np.array([r[0] for r in rows]); pe = np.array([r[1] for r in rows]); h = np.array([r[2] for r in rows])
        print('%s | %.2f v | %.2f v | %+.2f v | %.1f %% | %.0f %% (%d건×씨앗)' % (names[m], np.abs(e).mean(), np.abs(e).max(), e.mean(), np.abs(pe).mean(), h.mean(), len(set(R[m]))))
    print('\n건별 VHS 오차(씨앗 평균 절대값): ' + ' '.join('%s:%.1f/%s' % (cases[i]['id'][-4:], np.mean([abs(r[0]) for r in R['app'][i] if r] or [np.nan]),
          '/'.join('%.1f' % np.mean([abs(r[0]) for r in R[m].get(i, []) if r] or [np.nan]) for m in kinds)) for i in range(n)))
    print('→ 앱 방식보다 확실히 낮을 때만 앱에 넣을 가치가 있어요. 자료가 적으면 못 이겨요. 점수표에 쓰인 자료로 설정을 계속 고치면 점수가 부풀어요.')
    if a.save and 'band' in kinds:
        net = fit(P, 'band', dev, a.steps, seed=999, pretrained=not a.no_pretrained); os.makedirs(a.out, exist_ok=True)
        path = os.path.join(a.out, 'vhs_band_%s.pt' % time.strftime('%Y%m%d')); torch.save(net.state_dict(), path)
        meta = dict(norm=NORM, band_h=BH, band_len=BLEN, stride=STRIDE, n_cases=n, steps=a.steps, pmin=PMIN, pmax=PMAX)
        json.dump(meta, open(path + '.json', 'w'))
        try:
            net.eval().cpu(); torch.onnx.export(net, torch.zeros(1, 1, BH, int(NORM * BLEN) // 16 * 16), path.replace('.pt', '.onnx'), input_names=['band'],
                                                output_names=['heat', 'period'], dynamic_axes={'band': {3: 'w'}, 'heat': {1: 'w'}}, opset_version=17)
            print('ONNX 저장:', path.replace('.pt', '.onnx'))
        except Exception as e: print('ONNX 저장 실패(나중에 다시 시도해도 돼요):', str(e)[:120])
        print('모델 저장:', path, '(환자 사진으로 학습한 파일이니 저장소에 올리지 마세요)')


if __name__ == '__main__':
    main()
