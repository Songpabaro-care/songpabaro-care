# 📏 tools/vhs-train 시험: 가짜 척추 사진(밝은 칸 + 어두운 경계)으로 자료 읽기·경계 위치·VHS 계산·기준선이 맞는지, torch가 있으면 학습이 돌아가는지까지.
# 가짜 자료만 써요(환자 자료 없음). python3 tests/vhstrain_t.py
import time, base64, io, json, math, os, sys, tempfile
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'vhs-train'))
from vhs_data import *
bad = []
rng = np.random.RandomState(3)
def make(folder, i, per):
    W, H = 900, 400; y0 = 200
    a = np.full((H, W), 60.0)
    x = 100.0; B = [100.0]
    while x < 800: x += per; B.append(x)
    for xx in range(W):
        ph = ((xx - 100) % per) / per
        a[y0 - 25:y0 + 25, xx] = 170 - (70 if ph < .12 or ph > .88 else 0)
    a += rng.randn(H, W) * 4
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGB')
    buf = io.BytesIO(); im.save(buf, 'PNG')
    t4 = [[100, y0], [100 + per * 4, y0]]; seeds = [[100 + per * k, y0] for k in range(1, 8)]
    L = per * 5.5; S = per * 3.5
    d = dict(id='fake%d' % i, species='dog', image=dict(w=W, h=H), points=dict(t4=t4, path=[], seed=seeds, long=[[100, y0 - 60], [100 + L, y0 - 60]], short=[[100, y0 + 60], [100 + S, y0 + 60]]),
             vhs=round(5.5 + 3.5, 1), ticks=dict(fixed=True, pts=[[100, y0]] + seeds, seeds=7), imageDataUrl='data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode())
    json.dump(d, open(os.path.join(folder, 'fake%d.json' % i), 'w', encoding='utf-8'))
with tempfile.TemporaryDirectory() as td:
    sub = os.path.join(td, '202612'); os.makedirs(sub)
    for i, per in enumerate((36, 42, 48, 40, 45, 38)): make(sub, i, per)
    json.dump(dict(id='x', points=None), open(os.path.join(sub, 'noise.json'), 'w'))
    cs = load_cases(td, verbose=False)
    if len(cs) != 6: bad.append('자료 6건이어야 하는데 %d' % len(cs))
    for c in cs:
        f, pos = strip(c); f2 = highpass(f); T = truth_s(c, pos)
        if len(T) != 8: bad.append('사람 경계 8개(0 포함)여야 함 %s' % T)
        v = vhs_from_boundaries(c, T)
        if abs(v - c['vhs']) > .15: bad.append('사람 경계로 VHS %.2f ≠ %.1f' % (v, c['vhs']))
        B = baseline_boundaries(f2)
        if not B or abs(vhs_from_boundaries(c, B) - c['vhs']) > 1.2: bad.append('기준선 오차가 너무 큼 %s' % (B and vhs_from_boundaries(c, B)))
    print('자료 읽기·기준선 확인 끝 (%d건)' % len(cs))
    try:
        import torch
    except Exception:
        print('torch 없음 → 학습 시험은 건너뜀')
    else:
        import train
        P = [train.prep(c) for c in cs]
        for kind in ('1d', 'band'):
            net = train.fit(P, kind, 'cpu', 6, 0, pretrained=False)
            p, st, pl = train.predict(net, P[0], kind, 'cpu')
            B = train.peak_fill(p, st, 256 * math.exp(pl) if pl is not None else P[0]['pref_app'], thr=0.01)
            print(kind, '학습 6걸음, 격자 경계 수', None if not B else len(B))
            if not B or len(B) < 3: bad.append('%s: 격자를 못 만듦' % kind)
        if abs(train.head_grid(math.log(40 / 256))[1] - 40) > 1e-6: bad.append('head_grid 간격이 안 맞음')
        # 측정 창이 앞에 있을 때만 느려지고(양보), 그 밖에는 최대 속도인지 (가짜 '맨 앞 창 제목'으로)
        ttl = ['다른 창']; y = train.Yielder(True, hold=0.5, duty=0.25, fg=lambda: ttl[0]); y.last_check = -9
        def spin(n=6):
            t0 = time.time()
            for _ in range(n): time.sleep(0.02); y.tick('cpu')
            return time.time() - t0
        fast = spin(); ttl[0] = '송파바로 VHS·VLAS 측정'; y.last_check = -9; y.tick('cpu'); slow = spin()
        ttl[0] = '다른 창'; time.sleep(0.6); y.last_check = -9; y.tick('cpu'); back = spin()
        print('양보 시험: 평소 %.2f · 측정 중 %.2f · 끝난 뒤 %.2f' % (fast, slow, back))
        if slow < fast * 2.5: bad.append('측정 창이 앞에 있어도 느려지지 않음')
        if back > slow * 0.6 or y.yielding: bad.append('측정이 끝났는데 최대 속도로 안 돌아옴')
print('bad', bad)
sys.exit(1 if bad else 0)
