# 📏 VHS 측정 자료(json + 사진)를 읽어 학습용 숫자로 바꾸고, "지금 앱의 자동 눈금"(밝기 규칙)과 같은 방식을 파이썬으로 다시 돌려 비교 기준(기준선)으로 써요.
# numpy·Pillow만 써요(GPU 필요 없음). 환자 사진이 든 자료는 저장소에 올리지 않고 이 PC 안에서만 읽어요.
import base64, glob, io, json, math, os
import numpy as np
from PIL import Image

NORM = 256         # T4 길이(px)를 이 숫자 칸으로 맞춰서 학습해요 (크기가 다른 사진도 같은 눈금으로 보려고)
BAND = 5           # 척추 중심선 양옆 몇 px을 평균 낼지 (앱의 autoBoundaries와 같아요)
ACAL = 0.94        # 앱의 자동 눈금 보정값(vhs.html의 ACAL)


def _img(d, jpath):
    du = d.get('imageDataUrl')
    if du:
        return Image.open(io.BytesIO(base64.b64decode(du.split(',', 1)[1]))).convert('RGB')
    j = os.path.splitext(jpath)[0] + '.jpg'
    if os.path.exists(j):
        return Image.open(j).convert('RGB')
    return None


def load_cases(folder, verbose=True):
    """폴더 안(하위 폴더 포함)의 *.json을 읽어요. 사람이 눈금을 확정한 자료만 써요(ticks.fixed, 경계 점 2개 이상, T4·긴 축·짧은 축·VHS 있음)."""
    cases, skip = [], {}
    def no(why):
        skip[why] = skip.get(why, 0) + 1
    for f in sorted(glob.glob(os.path.join(folder, '**', '*.json'), recursive=True)):
        try:
            d = json.load(open(f, encoding='utf-8'))
        except Exception:
            no('json 못 읽음'); continue
        P = d.get('points') if isinstance(d, dict) else None
        if not P:
            no('측정 자료 아님'); continue
        if len(P.get('t4', [])) != 2 or len(P.get('long', [])) != 2 or len(P.get('short', [])) != 2 or d.get('vhs') is None:
            no('T4·긴 축·짧은 축·VHS 중 빠진 것'); continue
        tk = d.get('ticks') or {}
        if not tk.get('fixed'):
            no('눈금을 사람이 확정하지 않음(자동값 그대로)'); continue
        if len(tk.get('pts', [])) < 4:
            no('확정된 경계 점이 3개 미만'); continue
        im = _img(d, f)
        if im is None:
            no('사진 없음'); continue
        # 서버 PC 사진이 줄여 저장돼 있으면 점도 같은 비율로 맞춰요
        iw, ih = (d.get('image') or {}).get('w'), (d.get('image') or {}).get('h')
        sx = im.size[0] / iw if iw else 1.0
        sy = im.size[1] / ih if ih else 1.0
        sc = lambda pts: [[p[0] * sx, p[1] * sy] for p in pts]
        a = np.asarray(im).astype(np.float32)
        g = a[:, :, 0] * .3 + a[:, :, 1] * .59 + a[:, :, 2] * .11
        cases.append(dict(id=d.get('id') or os.path.basename(f), species=d.get('species') or '?', g=g,
                          t4=sc(P['t4']), path=sc(P.get('path') or []), seed=sc(P.get('seed') or []), ticks=sc(tk['pts']),
                          long=sc(P['long']), short=sc(P['short']), vhs=float(d['vhs'])))
    if verbose:
        sp = {}
        for c in cases:
            sp[c['species']] = sp.get(c['species'], 0) + 1
        print('쓸 수 있는 자료 %d건 %s' % (len(cases), sp))
        for k, v in skip.items():
            print('  빼놓음 %d건: %s' % (v, k))
    return cases


def centerline(c):
    """앱의 spPath(빠른 방식)와 같아요: T4 시작점에서 출발해, T4 끝점·중간 점들을 시작점에서 가까운 순서로 이은 선."""
    t0 = np.array(c['t4'][0], float)
    rest = sorted([np.array(c['t4'][1], float)] + [np.array(p, float) for p in c['path']], key=lambda p: np.linalg.norm(p - t0))
    pts = [t0]
    for p in rest:
        if np.linalg.norm(p - pts[-1]) > 0.5: pts.append(p)
    return pts


def _tangents(pts, Ls):
    """앱의 spTv: 꼭짓점마다 이웃 두 구간 방향을 섞어서 부드러운 방향을 구해요."""
    n = len(pts); sd = []
    for i in range(n - 1):
        l = (Ls[i + 1] - Ls[i]) or 1.0; sd.append((pts[i + 1] - pts[i]) / l)
    nm = lambda v: v / (np.hypot(v[0], v[1]) or 1.0)
    tv = []
    for i in range(n):
        if i == 0: tv.append(nm(sd[0] + sd[1]) if len(sd) > 1 else sd[0])
        elif i == n - 1: tv.append(sd[n - 2])
        else: tv.append(nm(sd[i - 1] + sd[i]))
    return tv


def strip(c, nmax=4000):
    """앱의 autoBoundaries와 같은 방식으로 중심선을 따라 1px 간격 밝기 평균(양옆 ±BAND px)을 뽑아요. 반환: (밝기 배열, 중심선 위 점 좌표 배열, 선 위 점마다의 수직 방향 불필요)"""
    g = c['g']; H, W = g.shape
    pts = centerline(c); n = len(pts)
    Ls = [0.0]
    for i in range(1, n): Ls.append(Ls[-1] + float(np.linalg.norm(pts[i] - pts[i - 1])))
    tot = Ls[-1]; tv = _tangents(pts, Ls)
    N = int(min(nmax, math.floor(max(tot, 300))))
    f = []; pos = []
    for sv in range(N):
        i = 0
        while i < n - 2 and sv > Ls[i + 1]: i += 1
        l = Ls[i + 1] - Ls[i]; t = (sv - Ls[i]) / l; tc = min(1.0, max(0.0, t))
        m = tv[i] * (1 - tc) + tv[i + 1] * tc; d = m / (np.hypot(m[0], m[1]) or 1.0); q = np.array([-d[1], d[0]])
        e = pts[i] + (pts[i + 1] - pts[i]) * t
        v = 0.0; cnt = 0
        for j in range(-BAND, BAND + 1):
            x, y = e + q * j; ix, iy = int(math.floor(x + .5)), int(math.floor(y + .5))
            if 0 <= ix < W and 0 <= iy < H: v += g[iy, ix]; cnt += 1
        if not cnt: break
        f.append(v / cnt); pos.append(e)
    return np.array(f, np.float32), np.array(pos, np.float32)


def _box(a, r):
    """앞뒤 r칸 평균(가장자리는 있는 칸만)."""
    M = len(a); cs = np.concatenate([[0], np.cumsum(a, dtype=np.float64)])
    lo = np.clip(np.arange(M) - r, 0, M); hi = np.clip(np.arange(M) + r + 1, 0, M)
    return (cs[hi] - cs[lo]) / (hi - lo)


def highpass(f):
    """앱과 같은 방식: 3칸 평균한 뒤 ±25칸 평균을 빼요."""
    sm = _box(f, 1)
    return (sm - _box(sm, 25)).astype(np.float32)


def truth_s(c, pos):
    """사람이 확정한 경계 점(앱이 채운 것 포함, ticks.pts)을 중심선 위 위치(px)로 바꿔요."""
    out = []
    for q in c['ticks']:
        d = np.linalg.norm(pos - np.array(q, np.float32), axis=1); out.append(float(np.argmin(d)))
    out = sorted(set(round(v) for v in out))
    return [0.0] + [float(v) for v in out if v > 8]


def length_px(a):
    return float(np.linalg.norm(np.array(a[0]) - np.array(a[1])))


def units(L, B):
    for i in range(len(B) - 1):
        if L <= B[i + 1]: return i + (L - B[i]) / (B[i + 1] - B[i])
    l = B[-1] - B[-2]; return len(B) - 1 + (L - B[-1]) / l


def vhs_from_boundaries(c, B):
    """경계 위치(px)로 VHS를 계산해요 (긴 축·짧은 축 길이를 척추 칸 수로 바꿔서 더해요, 앱과 같아요)."""
    B = sorted(B)
    if len(B) < 2: return None
    return round(units(length_px(c['long']), B), 1) + round(units(length_px(c['short']), B), 1)


# ---------- 기준선: 지금 앱의 자동 눈금(자기상관 간격 × ACAL, 일정한 격자) ----------
def autocorr_period(f2):
    M = len(f2); e0 = float((f2 ** 2).sum())
    if not e0 or M < 80: return None
    lmax = min(110, M >> 1); R = {}; best = -1; bl = 0
    for l in range(10, lmax + 1):
        r = float((f2[:M - l] * f2[l:]).sum()) / e0 * M / (M - l); R[l] = r
        if r > best: best, bl = r, l
    ap = bl
    for l in range(10, bl):
        if R[l] >= .55 * best and R[l] > R[l - 1] and R[l] >= R[l + 1] and (2 * l > lmax or R[2 * l] >= .6 * R[l]):
            ap = l; break
    return ap


def baseline_boundaries(f2):
    ap = autocorr_period(f2)
    if not ap: return None
    g = ap * ACAL; M = len(f2); B = []
    k = 0
    while k * g + g * .25 < M:
        B.append(round(k * g)); k += 1
    return B


# ---------- 2차원: 척추 중심선을 따라 곧게 편 "띠 사진" ----------
BH = 128   # 띠 높이(칸). T4 길이 1 = NORM칸이라 위아래로 ±64칸(T4 길이의 ±1/4)을 봐요
BLEN = 2.6  # 띠 길이 = T4 길이의 몇 배


def band_image(c):
    """척추 중심선을 따라 곧게 편 띠 사진을 만들어요(T4 길이를 NORM칸으로 맞춤, 1칸 = 사진 1칸 가로·세로 똑같은 크기).
    반환: (띠 (BH, n) float32, 칸당 px 비율 k = NORM/T4길이). 사진 밖은 사진 평균으로 채워요."""
    g = c['g']; H, W = g.shape
    pts = centerline(c); n_pt = len(pts)
    Ls = [0.0]
    for i in range(1, n_pt): Ls.append(Ls[-1] + float(np.linalg.norm(pts[i] - pts[i - 1])))
    tv = _tangents(pts, Ls)
    L4 = length_px(c['t4']); k = NORM / L4
    n = int(NORM * BLEN)
    sv = np.arange(n) / k                                   # 각 칸의 중심선 위 위치(px)
    seg = np.minimum(np.searchsorted(Ls, sv, side='left') - 1, n_pt - 2).clip(0)
    Lsa = np.array(Ls); pa = np.array(pts); tva = np.array(tv)
    l = (Lsa[seg + 1] - Lsa[seg]); t = (sv - Lsa[seg]) / l; tc = t.clip(0, 1)[:, None]
    m = tva[seg] * (1 - tc) + tva[seg + 1] * tc; m /= (np.hypot(m[:, 0], m[:, 1])[:, None] + 1e-9)
    e = pa[seg] + (pa[seg + 1] - pa[seg]) * t[:, None]
    q = np.stack([-m[:, 1], m[:, 0]], 1)
    off = (np.arange(BH) - (BH - 1) / 2) / k                # 위아래 위치(px)
    X = e[None, :, 0] + q[None, :, 0] * off[:, None]; Y = e[None, :, 1] + q[None, :, 1] * off[:, None]
    fill = float(g.mean())
    x0 = np.floor(X).astype(int); y0 = np.floor(Y).astype(int); fx = X - x0; fy = Y - y0
    def at(yy, xx):
        ok = (xx >= 0) & (xx < W) & (yy >= 0) & (yy < H)
        return np.where(ok, g[yy.clip(0, H - 1), xx.clip(0, W - 1)], fill)
    img = (at(y0, x0) * (1 - fx) * (1 - fy) + at(y0, x0 + 1) * fx * (1 - fy) + at(y0 + 1, x0) * (1 - fx) * fy + at(y0 + 1, x0 + 1) * fx * fy)
    return img.astype(np.float32), k


def truth_period_cols(Tcols):
    """정답 경계(칸 단위, 0 제외)에서 한 칸 간격 평균(칸)."""
    b = np.array([0.0] + list(Tcols)); return float(np.mean(np.diff(b)))
