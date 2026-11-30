"""Модели на проектите по таблиците за разкрой (Мебели V2). Номерата = № в таблицата."""
from schem import Part


def table(W, H, D, tt, leg, ah=75, at=18, shelf=None, n=(1, 2, 3, 4), sh=(5, 6, 7), lower_y=None):
    nt, nl, nlo, nsh = n
    P = [Part(nt, (0, H - tt, 0, W, H, D))]
    yb = H - tt
    for x in (0, W - leg):
        for z in (0, D - leg):
            P.append(Part(nl, (x, 0, z, x + leg, yb, z + leg), 'mid'))
    ins = max(3, (leg - at) / 2)
    P.append(Part(nlo, (leg, yb - ah, ins, W - leg, yb, ins + at), 'mid'))
    P.append(Part(nlo, (leg, yb - ah, D - ins - at, W - leg, yb, D - ins), 'mid'))
    P.append(Part(nsh, (ins, yb - ah, leg, ins + at, yb, D - leg), 'mid'))
    P.append(Part(nsh, (W - ins - at, yb - ah, leg, W - ins, yb, D - leg), 'mid'))
    if shelf:
        st, bt = shelf
        ys = lower_y or H * 0.2
        ns, nbl, nbs = sh
        P.append(Part(ns, (leg, ys, leg, W - leg, ys + st, D - leg)))
        for z in (leg, D - leg - bt):
            P.append(Part(nbl, (leg, ys - bt, z, W - leg, ys, z + bt), 'mid'))
        for x in (leg, W - leg - bt):
            P.append(Part(nbs, (x, ys - bt, leg + bt, x + bt, ys, D - leg - bt), 'mid'))
    return P


def seat_back(W, H, D, Ds, leg, post=(70, 30), slat=(70, 18), seat_t=24, legh=436):
    """Стол/пейка: седалка + 4 крака + царги + 2 стълба на облегалката + 3 летви."""
    ys = legh + seat_t
    P = table(W, ys, Ds, seat_t, leg)
    pw, pt = post
    for x in (0, W - pw):
        P.append(Part(5, (x, H - 650 if H - 650 > 0 else 0, Ds, x + pw, H, Ds + pt), 'dark'))
    for i in range(3):
        y1 = H - 25 - i * 105
        P.append(Part(6, (pw - 25, y1 - slat[0], Ds - slat[1], W - pw + 25, y1, Ds)))
    return P


def carcase(W, H, D, t=18, y0=0, shelves=(), back='rails', parts_n=None, top=True, bottom=True, zf=0, zb=None):
    """Корпус: страници отвън, горна/долна дъска между тях, рафтове, гръб (летви или HDF)."""
    n = parts_n or {'side': 1, 'tb': 2, 'sh': 3, 'back': 4}
    zb = D if zb is None else zb
    P = [Part(n['side'], (0, y0, zf, t, y0 + H, zb), 'dark'), Part(n['side'], (W - t, y0, zf, W, y0 + H, zb), 'dark')]
    if top: P.append(Part(n['tb'], (t, y0 + H - t, zf, W - t, y0 + H, zb)))
    if bottom: P.append(Part(n['tb'], (t, y0, zf, W - t, y0 + t, zb)))
    for ys, dep in shelves:
        P.append(Part(n['sh'], (t, y0 + ys, zf + (zb - zf - dep), W - t, y0 + ys + t, zb)))
    if back == 'rails':
        P.append(Part(n['back'], (t, y0 + H - t - 65, zb - t, W - t, y0 + H - t, zb), 'back'))
        P.append(Part(n['back'], (t, y0 + t, zb - t, W - t, y0 + t + 65, zb), 'back'))
    elif back == 'hdf':
        P.append(Part(n['back'], (0, y0, zb, W, y0 + H, zb + 6), 'back'))
    return P


def rack(W, H, D, post, levels, st, rh, rt, n=(1, 2, 3, 4)):
    npo, nsh, nl, ns = n
    P = []
    for x in (0, W - post):
        for z in (0, D - post):
            P.append(Part(npo, (x, 0, z, x + post, H, z + post), 'mid'))
    for ys in levels:
        P.append(Part(nsh, (post, ys, post, W - post, ys + st, D - post)))
        P.append(Part(nl, (post, ys - rh, post - rt, W - post, ys, post), 'mid'))
        P.append(Part(nl, (post, ys - rh, D - post, W - post, ys, D - post + rt), 'mid'))
        P.append(Part(ns, (post - rt, ys - rh, post, post, ys, D - post), 'mid'))
        P.append(Part(ns, (W - post, ys - rh, post, W - post + rt, ys, D - post), 'mid'))
    return P


def box(W, H, D, t=18, bat=20, lid=None, n=(1, 2, 3, 4, 5), lid_lift=0):
    ns, nf, nb, nbt, nl = n
    P = [Part(ns, (0, 0, 0, t, H, D), 'dark'), Part(ns, (W - t, 0, 0, W, H, D), 'dark'),
         Part(nf, (t, 0, D - t, W - t, H, D))]
    front = Part(nf, (t, 0, 0, W - t, H, t))
    yb = 30
    P.append(Part(nb, (t, yb, t, W - t, yb + t, D - t)))
    P.append(Part(nbt, (t, yb - bat, t, W - t, yb, t + bat), 'mid'))
    P.append(Part(nbt, (t, yb - bat, D - t - bat, W - t, yb, D - t), 'mid'))
    FV = list(P) + [front]
    P.append(Part(nf, (t - W * 0.62, 0, -230, W - t - W * 0.62, H, -230 + t)))  # предната стена издърпана напред (разглобен изглед)
    if lid:
        P.append(Part(nl, (0, H + lid_lift, 0, W, H + lid + lid_lift, D)))
        FV.append(Part(nl, (0, H, 0, W, H + lid, D)))
    return P, FV


def doors_open(P, W, H, y0, dw, dh, dt=18, n=5, open_right=True):
    """Лява врата затворена, дясна отворена на 90°. Връща (3D части, части за изгледа отпред)."""
    left = Part(n, (2, y0 + 2, -dt, 2 + dw, y0 + 2 + dh, 0))
    right_c = Part(n, (W - 2 - dw, y0 + 2, -dt, W - 2, y0 + 2 + dh, 0))
    right_o = Part(n, (W - 2, y0 + 2, -dt - dw, W - 2 + dt, y0 + 2 + dh, -dt))
    shift = lambda p: Part(p.n, (p.b[0], p.b[1], p.b[2] + dt, p.b[3], p.b[4], p.b[5] + dt), p.tone)
    left_o = Part(n, (2 - dt, y0 + 2, -dt - dw, 2, y0 + 2 + dh, -dt))
    P3 = P + [left_o, right_o]
    FV = [shift(p) for p in P] + [Part(n, (2, y0 + 2, 0, 2 + dw, y0 + 2 + dh, dt)), Part(n, (W - 2 - dw, y0 + 2, 0, W - 2, y0 + 2 + dh, dt))]
    return P3, FV


def build(pid):
    """Връща (parts3d, parts_front, W, H, prefer)."""
    if pid == 1: P = table(420, 220, 300, 24, 40); return P, P, 420, 220, {}
    if pid == 3:
        P, FV = box(320, 340, 320); return P, FV, 320, 340, {}
    if pid == 5:
        P = rack(500, 650, 320, 40, (90, 560), 18, 65, 18); return P, P, 500, 650, {}
    if pid == 6:
        P = carcase(440, 420, 145, shelves=((134, 140), (268, 140))); return P, P, 440, 420, {}
    if pid == 7:
        P, FV = box(400, 242, 300, lid=18, lid_lift=110); return P, FV, 400, 260, {}
    if pid == 8:
        P = carcase(520, 460, 180, shelves=((147, 175), (295, 175))); return P, P, 520, 460, {}
    if pid == 9:
        P = carcase(720, 620, 300, shelves=((200, 295), (401, 295))); return P, P, 720, 620, {}
    if pid == 10: P = table(360, 450, 360, 24, 45); return P, P, 360, 450, {}
    if pid == 11: P = table(720, 450, 340, 24, 45); return P, P, 720, 450, {}
    if pid == 12: P = table(820, 420, 480, 24, 45); return P, P, 820, 420, {}
    if pid == 13: P = table(900, 480, 360, 24, 45, shelf=(18, 25), lower_y=110); return P, P, 900, 480, {}
    if pid == 16: P = table(1200, 750, 650, 24, 50); return P, P, 1200, 750, {}
    if pid == 17: P = table(1400, 760, 800, 28, 70); return P, P, 1400, 760, {}
    if pid == 18:
        W, H, D, t = 1250, 520, 440, 18
        P = carcase(W, H, D, shelves=(), back='rails', parts_n={'side': 1, 'tb': 2, 'sh': 4, 'back': 5})
        xs = [t + 392, t + 392 + t + 392]
        for x in xs: P.append(Part(3, (x, t, 0, x + t, H - t, D), 'dark'))
        for x in (t, xs[0] + t, xs[1] + t):
            P.append(Part(4, (x, 250, 5, x + 392, 268, D)))
        return P, P, W, H, {}
    if pid == 19: P = seat_back(1200, 860, 560, 515, 45); return P, P, 1200, 860, {}
    if pid == 20: P = seat_back(480, 850, 520, 475, 45); return P, P, 480, 850, {}
    if pid == 21: P = seat_back(520, 870, 560, 510, 50); return P, P, 520, 870, {}
    if pid == 22: P = table(1300, 880, 700, 36, 70, shelf=(18, 25), lower_y=170); return P, P, 1300, 880, {}
    if pid == 23:
        sh = tuple((y, 315) for y in (300, 590, 880, 1170, 1460))
        P = carcase(800, 1800, 320, shelves=sh); return P, P, 800, 1800, {}
    if pid == 24:
        P = rack(1050, 1850, 450, 50, (110, 660, 1210, 1760), 24, 65, 24); return P, P, 1050, 1850, {}
    if pid == 25:
        W, H, D = 520, 550, 420
        C = carcase(W, H, 414, zf=18, zb=414, back='hdf', parts_n={'side': 1, 'tb': 2, 'sh': 0, 'back': 3})
        FV = [Part(p.n, p.b, p.tone) for p in C] + [Part(4, (2, 4, 0, 518, 546, 18))]
        pull = 230
        dr = [Part(4, (2, 4, -pull, 518, 546, -pull + 18)),
              Part(5, (40, 40, -pull + 18, 56, 509, -pull + 18 + 350)), Part(5, (464, 40, -pull + 18, 480, 509, -pull + 18 + 350)),
              Part(6, (56, 40, -pull + 18 + 350 - 16, 464, 509, -pull + 18 + 350), 'mid'),
              Part(7, (56, 40, -pull + 18, 464, 46, -pull + 18 + 334))]
        return C + dr, FV, W, H, {}
    if pid == 26:
        W, H = 800, 1000
        C = carcase(W, H, 346, zf=0, zb=346, back='hdf', shelves=((250, 336), (500, 336), (750, 336)),
                    parts_n={'side': 1, 'tb': 2, 'sh': 3, 'back': 4})
        P3, FV = doors_open(C, W, H, 0, 397, 996, n=5)
        return P3, FV, W, H, {}
    if pid == 27:
        W, H = 900, 900
        C = carcase(W, H, 446, zf=0, zb=446, back='hdf', parts_n={'side': 1, 'tb': 2, 'sh': 0, 'back': 3})
        sh = lambda p: Part(p.n, (p.b[0], p.b[1], p.b[2] + 18, p.b[3], p.b[4], p.b[5] + 18), p.tone)
        C = [sh(p) for p in C]
        fr = []
        for i in range(4):
            y = 2 + i * 224
            fr.append((y, y + 220))
        FV = C + [Part(4, (2, a, 0, 898, b, 18)) for a, b in fr]
        pull = 260
        P = C + [Part(4, (2, a, 0, 898, b, 18)) for a, b in fr[:3]]
        a, b = fr[3]
        P += [Part(4, (2, a, -pull, 898, b, -pull + 18)),
              Part(5, (39, a + 40, -pull + 18, 55, a + 180, -pull + 18 + 390)), Part(5, (845, a + 40, -pull + 18, 861, a + 180, -pull + 18 + 390)),
              Part(6, (55, a + 40, -pull + 18 + 374, 845, a + 180, -pull + 18 + 390), 'mid'),
              Part(7, (55, a + 40, -pull + 18, 845, a + 52, -pull + 18 + 374))]
        return P, FV, W, H, {}
    if pid == 28:
        W, H = 1000, 1900
        C = carcase(W, H, 556, zf=0, zb=556, back='hdf', shelves=((1600, 546),), parts_n={'side': 1, 'tb': 2, 'sh': 3, 'back': 4})
        C += [Part(6, (18, 1480, 260, 36, 1515, 320), 'mid'), Part(6, (W - 36, 1480, 260, W - 18, 1515, 320), 'mid')]
        P3, FV = doors_open(C, W, H, 0, 497, 1896, n=5)
        return P3, FV, W, H, {}
    if pid == 29:
        W, H = 800, 850
        y0 = 100
        C = [Part(1, (0, y0, 0, 18, y0 + 726, 576), 'dark'), Part(1, (W - 18, y0, 0, W, y0 + 726, 576), 'dark'),
             Part(2, (18, y0, 0, W - 18, y0 + 18, 576)),
             Part(3, (18, y0 + 726 - 18, 0, W - 18, y0 + 726, 90)), Part(3, (18, y0 + 726 - 18, 486, W - 18, y0 + 726, 576)),
             Part(4, (18, y0 + 360, 10, W - 18, y0 + 378, 576)),
             Part(5, (0, y0, 576, W, y0 + 726, 582), 'back'),
             Part(7, (0, 826, -18, W, 850, 582)),
             Part(8, (18, 0, 40, W - 18, 100, 58), 'mid')]
        P3, FV = doors_open(C[:7], W, H, y0, 397, 722, n=6)
        top = Part(7, (0, 826, -18, W, 850, 582))
        P3 = P3 + [top, C[8]]
        FV = FV + [Part(7, (0, 826, 0, W, 850, 600)), Part(8, (18, 0, 30, W - 18, 100, 48), 'mid')]
        return P3, FV, W, H, {}
    if pid == 30: P = table(1200, 900, 720, 36, 70, shelf=(18, 25), lower_y=170); return P, P, 1200, 900, {}
    raise KeyError(pid)


IMG = {1: 'image1', 3: 'image8', 5: 'image10', 6: 'image14', 7: 'image18', 8: 'image20', 9: 'image22', 10: 'image23',
       11: 'image24', 12: 'image25', 13: 'image27', 16: 'image46', 17: 'image48', 18: 'image66', 19: 'image33',
       20: 'image36', 21: 'image39', 22: 'image50', 23: 'image52', 24: 'image56', 26: 'image64', 27: 'image68',
       28: 'image73', 29: 'image80', 30: 'image86', 25: 'image60'}
