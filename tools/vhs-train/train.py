# 📏 척추 경계 학습 (GPU 있으면 GPU, 없으면 CPU로 돌아가요).
#   python train.py <자료 폴더>              → 교차 검증으로 "지금 앱 방식 vs 학습 방식" 점수표만 보여줘요 (모델 저장 안 함)
#   python train.py <자료 폴더> --save       → 점수표 뒤에 모든 자료로 한 번 더 학습해서 out/ 에 모델 저장
# 방식: 척추 중심선을 따라 뽑은 밝기 줄(1차원)에서 "경계가 있을 위치"를 작은 신경망이 찾도록 학습해요.
import argparse, json, os, random, sys, time
import numpy as np
import torch, torch.nn as nn, torch.nn.functional as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vhs_data import *
from vhs_data import _box

SIG = 1.5          # 정답 위치 주변 번짐(칸)
WIN = 384          # 학습할 때 뽑는 토막 길이
MINGAP = 20        # 경계끼리 최소 간격(칸) — 이보다 가까운 건 하나만 남겨요


def prep(c):
    """한 건을 학습용 배열로. 반환: 입력(2,N), 정답 위치(칸), 칸당 px 비율 k"""
    f, pos = strip(c)
    f2 = highpass(f)
    L4 = length_px(c['t4']); k = NORM / L4
    n = int(len(f) * k)
    xs = np.linspace(0, len(f) - 1, n)
    a = np.interp(xs, np.arange(len(f)), f2)
    b = np.interp(xs, np.arange(len(f)), (f - _box(f, 60)).astype(np.float32))
    sd = a.std() + 1e-6
    x = np.stack([a / sd, b / (b.std() + 1e-6)]).astype(np.float32)
    T = [t * k for t in truth_s(c, pos) if t > 0]
    return x, T, k, f2


class Net(nn.Module):
    def __init__(s, ch=32):
        super().__init__()
        s.inp = nn.Conv1d(2, ch, 5, padding=2)
        s.blocks = nn.ModuleList([nn.Conv1d(ch, ch, 5, padding=2 * d, dilation=d) for d in (1, 2, 4, 8, 16, 1)])
        s.norms = nn.ModuleList([nn.GroupNorm(4, ch) for _ in s.blocks])
        s.out = nn.Conv1d(ch, 1, 1)
    def forward(s, x):
        h = F.gelu(s.inp(x))
        for cv, nm in zip(s.blocks, s.norms):
            h = h + F.gelu(nm(cv(h)))
        return s.out(h)[:, 0]


def heat(T, n):
    g = np.arange(n, dtype=np.float32); y = np.zeros(n, np.float32)
    for t in T: y = np.maximum(y, np.exp(-0.5 * ((g - t) / SIG) ** 2))
    return y


def batch(P, bs, rng):
    X, Y = [], []
    for _ in range(bs):
        x, T, k, _ = P[rng.randrange(len(P))]
        sc = rng.uniform(0.85, 1.2)                      # 크기 흔들기
        n = x.shape[1]; m = int(n * sc)
        xi = np.stack([np.interp(np.linspace(0, n - 1, m), np.arange(n), r) for r in x])
        Ti = [t * sc for t in T]; y = heat(Ti, m)
        if m > WIN:
            s0 = rng.randrange(0, m - WIN + 1); xi = xi[:, s0:s0 + WIN]; y = y[s0:s0 + WIN]
        else:
            pad = WIN - m; xi = np.pad(xi, ((0, 0), (0, pad))); y = np.pad(y, (0, pad))
        xi = xi * rng.uniform(0.7, 1.4) + np.random.randn(*xi.shape).astype(np.float32) * 0.05
        X.append(xi); Y.append(y)
    return torch.tensor(np.array(X), dtype=torch.float32), torch.tensor(np.array(Y), dtype=torch.float32)


def fit(P, dev, steps, seed=0):
    torch.manual_seed(seed); rng = random.Random(seed); np.random.seed(seed)
    net = Net().to(dev); opt = torch.optim.AdamW(net.parameters(), 2e-3, weight_decay=1e-3)
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, 3e-3, total_steps=steps)
    for i in range(steps):
        X, Y = batch(P, 32, rng); X, Y = X.to(dev), Y.to(dev)
        loss = F.binary_cross_entropy_with_logits(net(X), Y, pos_weight=torch.tensor(12., device=dev))
        opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    return net


def predict_B(net, x, k, dev, thr=0.3):
    """학습한 신경망으로 경계 위치(px)를 찾아요."""
    net.eval()
    with torch.no_grad():
        p = torch.sigmoid(net(torch.tensor(x[None]).to(dev)))[0].cpu().numpy()
    idx = [i for i in range(1, len(p) - 1) if p[i] >= thr and p[i] >= p[i - 1] and p[i] >= p[i + 1]]
    keep = []
    for i in sorted(idx, key=lambda i: -p[i]):
        if all(abs(i - j) >= MINGAP for j in keep): keep.append(i)
    return [0.0] + [i / k for i in sorted(keep)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('folder'); ap.add_argument('--steps', type=int, default=700)
    ap.add_argument('--folds', type=int, default=0, help='0=자료가 12건 이하면 한 건씩 빼기, 아니면 5등분')
    ap.add_argument('--save', action='store_true'); ap.add_argument('--out', default='out')
    a = ap.parse_args()
    dev = 'cuda' if torch.cuda.is_available() else 'cpu'
    print('계산 장치:', dev, torch.cuda.get_device_name(0) if dev == 'cuda' else '(GPU 없음 → CPU로 느리게 돌아가요)')
    cases = load_cases(a.folder)
    if len(cases) < 5:
        print('자료가 너무 적어요(5건 미만). 점수는 참고만 하세요.' if cases else '쓸 수 있는 자료가 없어요.')
        if not cases: return
    P = [prep(c) for c in cases]
    n = len(cases); K = a.folds or (n if n <= 12 else 5)
    idx = list(range(n)); random.Random(1).shuffle(idx)
    fold = [idx[i::K] for i in range(K)]
    rows = []; t0 = time.time()
    for fi, te in enumerate(fold):
        tr = [P[i] for i in idx if i not in te]
        net = fit(tr, dev, a.steps, seed=fi)
        for i in te:
            c = cases[i]; x, T, k, f2 = P[i]
            Bm = predict_B(net, x, k, dev); Bb = baseline_boundaries(f2)
            vm = vhs_from_boundaries(c, Bm) if len(Bm) > 1 else None
            vb = vhs_from_boundaries(c, Bb) if Bb else None
            rows.append((c['species'], c['id'][-8:], c['vhs'], vb, vm))
        print('  묶음 %d/%d 끝 (%.0f초)' % (fi + 1, K, time.time() - t0), flush=True)
    print('\n종 | 번호 | 사람 VHS | 현재 앱 방식 오차 | 학습 방식 오차')
    E = {'b': [], 'm': []}
    for sp, i, h, vb, vm in rows:
        eb = None if vb is None else vb - h; em = None if vm is None else vm - h
        print('%s | %s | %.1f | %s | %s' % (sp, i, h, '없음' if eb is None else '%+.1f' % eb, '없음' if em is None else '%+.1f' % em))
        if eb is not None: E['b'].append(eb)
        if em is not None: E['m'].append(em)
    f = lambda e: '평균|오차| %.2f v · 최대 %.2f v · 치우침 %+.2f v (%d건)' % (np.mean(np.abs(e)), np.max(np.abs(e)), np.mean(e), len(e)) if e else '없음'
    print('\n현재 앱 방식:', f(E['b'])); print('학습 방식   :', f(E['m']))
    print('→ 학습 방식 평균 오차가 현재보다 확실히 작을 때만 앱에 넣을 가치가 있어요 (자료가 적으면 못 이겨요).')
    if a.save:
        net = fit(P, dev, a.steps, seed=99); os.makedirs(a.out, exist_ok=True)
        path = os.path.join(a.out, 'vhs_boundary_%s.pt' % time.strftime('%Y%m%d')); torch.save(net.state_dict(), path)
        json.dump(dict(norm=NORM, n_cases=n, steps=a.steps, win=WIN, mingap=MINGAP), open(path + '.json', 'w'))
        print('모델 저장:', path, '(환자 사진으로 학습한 파일이니 저장소에 올리지 마세요)')


if __name__ == '__main__':
    main()
