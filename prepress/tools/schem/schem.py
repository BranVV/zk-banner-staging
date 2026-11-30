"""Параметрични схеми „Конструкция и размери“: 3D (наклонена проекция) + изглед отпред с размери.
Всяка част е кутия (x0,y0,z0,x1,y1,z1) в мм; x надясно, y нагоре, z назад (0 = лицето).
Номерата на изводите = номерата в таблицата за разкрой."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OUT, LINE = 45, 3
C_TOP, C_FRONT, C_SIDE = 222, 205, 128
K, ANG = 0.5, math.radians(30)


class Part:
    def __init__(self, n, box, tone='light'):
        self.n, self.b, self.tone = n, tuple(float(v) for v in box), tone


def proj(x, y, z, s, ox, oy):
    return (ox + s * (x + K * z * math.cos(ANG)), oy - s * (y + K * z * math.sin(ANG)))


def order(parts):
    """Ред за рисуване: първо задните/левите/долните (топологично по разделяща ос)."""
    def before(a, b):
        A, B = a.b, b.b
        e = 1e-6
        if A[3] <= B[0] + e: return True
        if A[4] <= B[1] + e: return True
        if A[2] >= B[5] - e: return True
        return False
    rest, out = list(parts), []
    while rest:
        for p in rest:
            if not any(before(q, p) and not before(p, q) for q in rest if q is not p):
                out.append(p); rest.remove(p); break
        else:
            out.append(rest.pop(0))
    return out


def faces(p, s, ox, oy):
    x0, y0, z0, x1, y1, z1 = p.b
    P = lambda x, y, z: proj(x, y, z, s, ox, oy)
    dark = p.tone == 'dark'
    cf = {'dark': C_SIDE, 'mid': 170, 'back': 200}.get(p.tone, C_FRONT)
    front = ([P(x0, y0, z0), P(x1, y0, z0), P(x1, y1, z0), P(x0, y1, z0)], cf)
    top = ([P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)], C_TOP)
    side = ([P(x1, y0, z0), P(x1, y0, z1), P(x1, y1, z1), P(x1, y1, z0)], C_SIDE if dark or p.tone == 'mid' else 160)
    return [side, top, front]


def fit(parts, area):
    ax0, ay0, ax1, ay1 = area
    X0 = min(p.b[0] for p in parts); X1 = max(p.b[3] for p in parts)
    Y0 = min(p.b[1] for p in parts); Y1 = max(p.b[4] for p in parts)
    Z0 = min(p.b[2] for p in parts); Z1 = max(p.b[5] for p in parts)
    c, sn = K * math.cos(ANG), K * math.sin(ANG)
    xs = [X0 + c * Z0, X1 + c * Z1]; ys = [Y0 + sn * Z0, Y1 + sn * Z1]
    w, h = xs[1] - xs[0], ys[1] - ys[0]
    s = min((ax1 - ax0) / w, (ay1 - ay0) / h)
    ox = ax0 + ((ax1 - ax0) - s * w) / 2 - s * xs[0]
    oy = ay1 - ((ay1 - ay0) - s * h) / 2 + s * ys[0]
    return s, ox, oy


def draw3d(im, parts, area):
    """Рисува и връща (s, ox, oy, idbuf) - idbuf пази индекса на видимата част за всеки пиксел."""
    s, ox, oy = fit(parts, area)
    d = ImageDraw.Draw(im)
    idb = Image.new('I', im.size, 0); di = ImageDraw.Draw(idb)
    for p in order(parts):
        k = parts.index(p) + 1
        for poly, c in faces(p, s, ox, oy):
            d.polygon(poly, fill=c)
            di.polygon(poly, fill=k)
            d.line(poly + [poly[0]], fill=OUT, width=LINE, joint='curve')
    return s, ox, oy, np.array(idb)


def place_callouts(im, parts, idb, area, nums=None, prefer=None):
    """Автоматично: за всеки номер - най-вътрешната видима точка на частта, балонче наоколо без застъпване."""
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FB, 20)
    sil = idb > 0
    ax0, ay0, ax1, ay1 = area
    nums = nums or sorted({p.n for p in parts})
    prefer = prefer or {}
    targets, missing = {}, []
    for n in nums:
        idx = [prefer[n] + 1] if n in prefer else [i + 1 for i, p in enumerate(parts) if p.n == n]
        best = None
        for k in idx:
            m = idb == k
            if m.sum() < 30: continue
            lab, nl = ndimage.label(m)
            sizes = ndimage.sum(m, lab, range(1, nl + 1))
            mm = lab == (int(np.argmax(sizes)) + 1)
            dt = ndimage.distance_transform_edt(mm)
            sc = dt.max() * 3 + mm.sum() ** 0.5
            if best is None or sc > best[0]:
                yy, xx = np.where(dt >= dt.max() * 0.8)
                my, mx = np.where(mm); cy_, cx_ = my.mean(), mx.mean()
                j = int(np.argmin((yy - cy_) ** 2 + (xx - cx_) ** 2))
                best = (sc, (int(xx[j]), int(yy[j])))
        if best: targets[n] = best[1]
        else: missing.append(n)
    ys, xs = np.where(sil)
    cx, cy = xs.mean(), ys.mean()
    placed = []
    def seg_d(px, py, ax, ay, bx, by):
        vx, vy = bx - ax, by - ay; L = vx * vx + vy * vy or 1
        t = max(0, min(1, ((px - ax) * vx + (py - ay) * vy) / L))
        return math.hypot(px - (ax + t * vx), py - (ay + t * vy))
    for n, (tx, ty) in targets.items():
        cand = []
        for r in (60, 80, 100, 125, 150, 180):
            for a in range(0, 360, 10):
                bx = tx + r * math.cos(math.radians(a)); by = ty - r * math.sin(math.radians(a))
                if not (ax0 - 60 < bx < ax1 + 30 and ay0 - 35 < by < ay1 + 15): continue
                if bx > 815: continue
                if any(math.hypot(bx - px, by - py) < 62 for px, py, *_ in placed): continue
                if any(math.hypot(bx - ox_, by - oy_) < 30 for m_, (ox_, oy_) in targets.items() if m_ != n): continue
                # линията да не минава през чуждо балонче, нито до чужда цел
                if any(seg_d(px, py, tx, ty, bx, by) < 24 for px, py, *_ in placed): continue
                if any(seg_d(ox_, oy_, tx, ty, bx, by) < 12 for m_, (ox_, oy_) in targets.items() if m_ != n): continue
                # пресичане с други линии
                cross = 0
                for px, py, qx, qy in placed:
                    def ccw(A, B, C): return (C[1] - A[1]) * (B[0] - A[0]) > (B[1] - A[1]) * (C[0] - A[0])
                    A, B, C, D = (tx, ty), (bx, by), (px, py), (qx, qy)
                    if ccw(A, C, D) != ccw(B, C, D) and ccw(A, B, C) != ccw(A, B, D): cross += 1
                x0, x1 = int(max(0, bx - 18)), int(min(sil.shape[1], bx + 18))
                y0, y1 = int(max(0, by - 18)), int(min(sil.shape[0], by + 18))
                cover = sil[y0:y1, x0:x1].mean() if x1 > x0 and y1 > y0 else 1
                out = ((bx - cx) * (tx - cx) + (by - cy) * (ty - cy)) / (math.hypot(bx - cx, by - cy) * math.hypot(tx - cx, ty - cy) + 1e-6)
                score = r * 0.5 + cover * 220 + cross * 400 - out * 25
                cand.append((score, bx, by))
        if not cand:
            missing.append(n); continue
        cand.sort()
        _, bx, by = cand[0]
        placed.append((bx, by, tx, ty))
    for (bx, by, tx, ty) in placed:
        d.line([(tx, ty), (bx, by)], fill=OUT, width=3)
        d.ellipse([tx - 4, ty - 4, tx + 4, ty + 4], fill=OUT)
    for n, (bx, by, tx, ty) in zip([n for n in targets if True], placed):
        pass
    i = 0
    for n in targets:
        if n in missing: continue
        bx, by, tx, ty = placed[i]; i += 1
        d.ellipse([bx - 17, by - 17, bx + 17, by + 17], fill=55)
        d.text((bx, by + 1), str(n), font=f, fill=255, anchor='mm')
    return missing


def front_view(im, parts, area, W, H, mm='mm'):
    d = ImageDraw.Draw(im)
    ax0, ay0, ax1, ay1 = area
    s = min((ax1 - ax0) / W, (ay1 - ay0) / H)
    w, h = W * s, H * s
    x0 = ax0 + ((ax1 - ax0) - w) / 2; y0 = ay0 + ((ay1 - ay0) - h) / 2
    R = lambda a, b, c, e: [x0 + a * s, y0 + (H - e) * s, x0 + c * s, y0 + (H - b) * s]
    for p in sorted(parts, key=lambda p: -(p.b[2] + p.b[5])):
        bx0, by0, bz0, bx1, by1, bz1 = p.b
        c = {'dark': 128, 'light': 215, 'back': 236, 'mid': 170}.get(p.tone, 215)
        d.rectangle(R(bx0, by0, bx1, by1), fill=c, outline=70, width=2)
    f = ImageFont.truetype(FB, 21)
    gy = y0 + h + 30
    d.line([x0, gy, x0 + w, gy], fill=120, width=2)
    for xx in (x0, x0 + w): d.line([xx, gy - 7, xx, gy + 7], fill=120, width=2)
    d.text((x0 + w / 2, gy - 6), f'{W} {mm}', font=f, fill=120, anchor='mb')
    gx = x0 + w + 30
    d.line([gx, y0, gx, y0 + h], fill=120, width=2)
    for yy in (y0, y0 + h): d.line([gx - 8, yy, gx + 8, yy], fill=120, width=2)
    d.text((gx + 4, y0 + h / 2), f'{H} {mm}', font=f, fill=120, anchor='lm')
