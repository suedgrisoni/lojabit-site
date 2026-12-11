"""Decant modelo v3 (03/11) — versão local (13/11) juntando decant.py + df_local.py + v3local.py do projeto.
Frasco desfocado + seta dourada + 'RETIRADO DO FRASCO ORIGINAL' + cartão 'O que você recebe' + etiqueta + selo.
Uso: python3 v3gen.py frasco_2000.jpg "NOME ETIQUETA" pasta_saida prefixo [5,10,30]"""
import sys, os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SC = os.path.dirname(os.path.abspath(__file__)) + '/'
N, BASE = 2000, 1800
INK = (52, 26, 40)
GOLD = (176, 138, 62); GOLDD = (140, 104, 40)
ALT = {3: 1090, 5: 1090, 10: 1270, 30: 1225}
VIAL = {3: 5, 5: 5, 10: 10, 30: 30}
CW, CH = 560, 500
F_NOME = SC + 'fonts/CormorantGaramond[wght].ttf'
F_VOL = SC + 'fonts/Montserrat[wght].ttf'
F_MARCA = SC + 'fonts/Cinzel[wght].ttf'


# ---------------- decant.py ----------------
def fonte(path, size, wght):
    f = ImageFont.truetype(path, size)
    try: f.set_variation_by_axes([wght])
    except Exception: pass
    return f


def achar_etiqueta(a, xr=None):
    D = 1 - a.min(2); D[BASE - 4:] = 0
    obj = D > 0.03
    rows = np.where(obj.any(1))[0]; y0o, y1o = rows.min(), rows.max()
    inner = np.zeros_like(obj)
    for y in range(y0o, y1o + 1):
        xs = np.where(obj[y])[0]
        if len(xs) > 4:
            m = max(3, int((xs.max() - xs.min()) * 0.12)); inner[y, xs.min() + m:xs.max() - m] = True
    L = a.mean(2); sat = a.max(2) - a.min(2)
    cand = (inner & (L > 0.82) & (sat < 0.07)).astype(np.uint8)
    if xr is not None: cand[:, :xr[0]] = 0; cand[:, xr[1]:] = 0
    cand = cv2.morphologyEx(cand, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); cand = cv2.morphologyEx(cand, cv2.MORPH_OPEN, np.ones((15, 15), np.uint8))
    n, l, st, _ = cv2.connectedComponentsWithStats(cand, 4)
    i = 1 + np.argmax(st[1:, 4])
    x, y, w, h, _ = st[i]
    lab = (L > 0.78) & (sat < 0.08) & (D > 0.035)
    lefts, rights = [], []
    for row in range(y + h // 4, y + 3 * h // 4, max(1, h // 12)):
        xl = x
        while xl > 0 and lab[row, xl - 1]: xl -= 1
        xr_ = x + w - 1
        while xr_ < lab.shape[1] - 1 and lab[row, xr_ + 1]: xr_ += 1
        lefts.append(xl); rights.append(xr_)
    x0 = int(np.median(lefts)); x1 = int(np.median(rights)) + 1
    gx = np.where(obj[y + h // 2])[0]; g0, g1 = gx.min(), gx.max()
    if (x1 - x0) > 0.88 * (g1 - g0) or (g1 - g0) < 0.30 * h * 3:
        e = int((g1 - g0) * 0.03); x0, x1 = g0 + e, g1 - e
    return x0, y, x1, y + h, g0, g1


def _render_flat(W, H, linhas, coroa, padf=0.10):
    img = Image.new('L', (W, H), 0); d = ImageDraw.Draw(img)
    padf0 = padf
    E = linhas.get('escala', 1.0)
    if E != 1.0: padf = padf * 0.7
    pad = int(W * padf); cw = W - 2 * pad
    blocos = []
    if coroa is not None:
        cr = coroa.rotate(6.5, resample=Image.BICUBIC, expand=True)
        bb = cr.getbbox(); cr = cr.crop(bb)
        wc = int(min(cw * 0.42 * E, H * 0.20 * E * cr.width / cr.height)); hc = int(wc * cr.height / cr.width)
        blocos.append(('img', cr.resize((wc, hc), Image.LANCZOS), hc, int(H * 0.035)))
    nome = linhas['nome'].upper()
    palavras = nome.split()
    best = None
    for size in range(int(H * 0.16 * E), 8, -1):
        f = fonte(F_NOME, size, 640)
        ls = []; cur = ''
        for p in palavras:
            t = (cur + ' ' + p).strip()
            if d.textlength(t, font=f) <= cw: cur = t
            else:
                if cur: ls.append(cur)
                cur = p
        ls.append(cur)
        if len(ls) <= 3 and all(d.textlength(x, font=f) <= cw for x in ls):
            best = (f, ls, size); break
    f, ls, size = best
    for x in ls: blocos.append(('txt', (x, f), int(size * 0.92), int(size * 0.12)))
    blocos.append(('sep', None, max(2, int(H * 0.004)), int(H * 0.035)))
    fv = fonte(F_VOL, int(min(size * 0.62, H * 0.075 * E)), 520)
    blocos.append(('txt', (linhas['vol'], fv), int(fv.size * 0.95), int(H * 0.03)))
    fm = fonte(F_MARCA, int(min(size * 0.48, H * 0.055)), 600) if '@' not in linhas.get('marca', '') else fonte(F_VOL, int(min(size * 0.5, H * 0.058 * E)), 600)
    blocos.append(('txt', (linhas.get('marca', 'LOJABIT'), fm), int(fm.size * 0.95), int(H * 0.025)))
    tot = sum(b[2] + b[3] for b in blocos)
    if E != 1.0 and tot > H * 0.94 and E > 0.6:
        return _render_flat(W, H, dict(linhas, escala=E - 0.07), coroa, padf0)
    y = (H - tot) // 2
    for kind, obj, h, gap in blocos:
        if kind == 'img':
            img.paste(255, ((W - obj.width) // 2, y), obj)
        elif kind == 'sep':
            sw = int(cw * 0.35); d.rectangle(((W - sw) // 2, y, (W + sw) // 2, y + h), fill=200)
        else:
            t, fo = obj
            sp = 0.18 if fo.path.endswith(('Montserrat[wght].ttf', 'Cinzel[wght].ttf')) else 0.04
            tw = sum(d.textlength(c, font=fo) for c in t) + sp * fo.size * (len(t) - 1)
            x = (W - tw) / 2
            for c in t:
                d.text((x, y - fo.getbbox('H')[1]), c, font=fo, fill=255)
                x += d.textlength(c, font=fo) + sp * fo.size
        y += h + gap
    return img


def etiqueta(src, linhas, out, cilindro=True, xr=None, bbox=None):
    im = Image.open(src).convert('RGB'); a = np.asarray(im).astype(np.float32) / 255
    if bbox: x0, y0, x1, y1, g0, g1 = bbox
    else:
        x0, y0, x1, y1, g0, g1 = achar_etiqueta(a, xr)
        y0 += int((y1 - y0) * 0.03); y1 -= int((y1 - y0) * 0.03)
    bw, bh = x1 - x0, y1 - y0
    coroa = Image.open(SC + 'dec/coroa-mask.png').convert('L')
    if cilindro:
        sphi = min(0.995, bw / max(1, (g1 - g0)))
        phi = math.asin(sphi)
        flatW = int(bw * phi / sphi)
        padf = 0.10 + 0.14 * (phi / (math.pi / 2)) ** 2
        flat = np.asarray(_render_flat(flatW, bh, linhas, coroa, padf)).astype(np.float32) / 255
        xs = (np.arange(bw) - bw / 2 + 0.5) / (bw / 2)
        th = np.arcsin(np.clip(xs * sphi, -0.999, 0.999))
        srcx = ((th / phi + 1) / 2 * (flatW - 1)).astype(np.float32)
        mapx = np.tile(srcx, (bh, 1)); mapy = np.repeat(np.arange(bh, dtype=np.float32)[:, None], bw, 1)
        al = cv2.remap(flat, mapx, mapy, cv2.INTER_LINEAR)
    else:
        al = np.asarray(_render_flat(bw, bh, linhas, coroa)).astype(np.float32) / 255
    reg = a[y0:y1, x0:x1]
    lum = reg.mean(2, keepdims=True); shade = np.clip(lum / np.percentile(lum, 95), 0, 1.05)
    ink = np.array(INK, np.float32)[None, None] / 255 * shade
    al = al[..., None]
    a = a.copy(); a[y0:y1, x0:x1] = reg * (1 - al) + ink * al
    Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).save(out, quality=94, subsampling=0)
    return (x0, y0, x1, y1)


def _objeto(path):
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    D = 1 - a.min(2); D[BASE:] = 0
    ys, xs = np.where(D > 0.02)
    return a[ys.min():BASE, xs.min():xs.max() + 1]


# ---------------- df_local.py ----------------
def obj(O, h):
    k = h / O.shape[0]
    return cv2.resize(O, (max(1, int(O.shape[1] * k)), int(h)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC).clip(0, 1)


def put(cv, o, x, b, refl=0.10, sh=0.45, blur=6):
    h, w = o.shape[:2]
    for rx, ry, bl, st in [(0.46, 0.009, 9, 0.36 * sh / 0.45), (0.60, 0.020, 22, 0.14 * sh / 0.45)]:
        s = np.zeros(cv.shape[:2], np.float32); cv2.ellipse(s, (x + w // 2, b + 4), (int(w * rx), int(N * ry)), 0, 0, 360, 1, -1)
        cv *= 1 - cv2.GaussianBlur(s, (0, 0), bl)[..., None] * st
    rh = min(220, h, N - b)
    if rh > 0 and refl:
        fl = o[::-1][:rh]; al = np.linspace(refl, 0, rh)[:, None, None]; cv[b:b + rh, x:x + w] *= 1 - (1 - fl) * al
    y0 = b - h; oy = max(0, -y0); cv[y0 + oy:b, x:x + w] *= o[oy:]


def selo(im, vol):
    s = Image.open(SC + f'assets/selo-{vol if vol != 3 else 5}.png').convert('RGB')
    K = 2000 / 1448; x, y = int(1020 * K), int(60 * K)
    a = np.asarray(im).astype(np.float32) / 255; b = np.asarray(s).astype(np.float32) / 255
    h, w = b.shape[:2]; a[y:y + h, x:x + w] *= b
    im.paste(Image.fromarray((a * 255).astype(np.uint8)))


# ---------------- v3local.py ----------------
def fnt(n, s, w=500):
    f = ImageFont.truetype(SC + 'fonts/' + n, s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    f._ax = [w]; return f


MON = lambda s, w=500: fnt('Montserrat[wght].ttf', int(s * 1.6), w)


def base(frasco, lab, vol=10, sigma=14, fade=0.18, frasco_x=None, ha=930):
    A = _objeto(frasco); B = _objeto(lab)
    a = obj(A, int(ha)); b = obj(B, ALT[vol])
    lim = N - 200 - b.shape[1]
    if a.shape[1] * 0.92 > lim: a = obj(A, int(a.shape[0] * lim / (a.shape[1] * 0.92)))
    sep = int(a.shape[1] * 0.92)
    grupo = sep + b.shape[1]
    xa = max(80, int(N * 0.47 - grupo / 2)) if frasco_x is None else frasco_x; xb = xa + sep
    fundo = np.ones((N, N, 3), np.float32)
    put(fundo, a, xa, 1650, refl=0.08, sh=0.55, blur=6)
    fundo = cv2.GaussianBlur(fundo, (0, 0), sigma, borderType=cv2.BORDER_REPLICATE)
    fundo = 1 - (1 - fundo) * (1 - fade)
    cv = fundo.copy(); put(cv, b, xb, 1840)
    im = Image.fromarray((cv.clip(0, 1) * 255).astype(np.uint8))
    selo(im, vol)
    ha2, wa = a.shape[:2]; hb, wb = b.shape[:2]
    return im, (xa, 1650 - ha2, xa + wa, 1650), (xb, 1840 - hb, xb + wb, 1840)


class Cam:
    def __init__(s): s.im = Image.new('RGBA', (N * 2, N * 2), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def P(s, p): return (p[0] * 2, p[1] * 2)
    def line(s, pts, cor, w):
        pts = [s.P(p) for p in pts]
        s.d.line(pts, fill=cor, width=int(w * 2), joint='curve')
        for p in (pts[0], pts[-1]): s.d.ellipse((p[0] - w, p[1] - w, p[0] + w, p[1] + w), fill=cor)
    def poly(s, pts, cor): s.d.polygon([s.P(p) for p in pts], fill=cor)
    def ell(s, c, r, cor=None):
        x, y = s.P(c); r *= 2; s.d.ellipse((x - r, y - r, x + r, y + r), fill=cor)
    def rrect(s, box, r, cor=None, outline=None, w=0):
        s.d.rounded_rectangle([v * 2 for v in box], radius=r * 2, fill=cor, outline=outline, width=int(w * 2))
    def text(s, xy, t, f, cor, anchor='mm'):
        f2 = ImageFont.truetype(f.path, f.size * 2)
        try: f2.set_variation_by_axes(f._ax)
        except Exception: pass
        s.d.text(s.P(xy), t, font=f2, fill=cor, anchor=anchor)
    def sobre(s, im, sombra=0):
        lay = s.im.resize((N, N), Image.LANCZOS)
        if sombra:
            a = lay.split()[3].filter(ImageFilter.GaussianBlur(sombra))
            sh = Image.new('RGBA', (N, N), (60, 40, 20, 0)); sh.putalpha(a.point(lambda v: int(v * 0.35)))
            im.paste(sh, (6, 10), sh)
        im.paste(lay, (0, 0), lay); return im


def bez(p0, p1, p2, p3, n=80):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t * t * p2[0] + t ** 3 * p3[0]
        y = (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t * t * p2[1] + t ** 3 * p3[1]
        pts.append((x, y))
    return pts


def ponta(c, pts, cor, L=46, W=30):
    (x0, y0), (x1, y1) = pts[-6], pts[-1]; a = math.atan2(y1 - y0, x1 - x0)
    tip = (x1 + math.cos(a) * 6, y1 + math.sin(a) * 6)
    l = (tip[0] - L * math.cos(a) + W * math.sin(a), tip[1] - L * math.sin(a) - W * math.cos(a))
    r = (tip[0] - L * math.cos(a) - W * math.sin(a), tip[1] - L * math.sin(a) + W * math.cos(a))
    m = (tip[0] - L * 0.7 * math.cos(a), tip[1] - L * 0.7 * math.sin(a)); c.poly([tip, l, m, r], cor)


def foto(src, nome, v, out):
    lab = SC + f'lab-{os.getpid()}-{v}.jpg'
    import json
    bb = json.load(open(SC + 'assets/etiquetas.json'))[str(VIAL[v])]
    etiqueta(SC + f'assets/vial-{VIAL[v]}.jpg', {'nome': nome, 'vol': f'{v} ML', 'marca': '@lojabit', 'escala': 1.35}, lab, bbox=bb)
    im, A, B = base(src, lab, vol=v)
    falta = B[2] + 30 + CW - (N - 30)
    if falta > 0:
        nx = A[0] - falta
        if nx >= 40: im, A, B = base(src, lab, vol=v, frasco_x=nx)
        else:
            sep = B[0] - A[0]; ha = 930 * max(0.45, (sep - (40 - nx)) / sep)
            im, A, B = base(src, lab, vol=v, frasco_x=40, ha=ha)
    ha2 = 930
    while B[2] + 30 + CW > N - 25 and ha2 > 380:
        ha2 *= 0.85; im, A, B = base(src, lab, vol=v, frasco_x=40, ha=ha2)
    ax0, ay0, ax1, ay1 = A; bx0, by0, bx1, by1 = B
    c = Cam(); topo = min(ay0, by0)
    p = bez((ax0 + (ax1 - ax0) * 0.55, ay0 - 30), ((ax0 + bx1) / 2, topo - 330), (min(bx1 + 150, 1400), by0 - 120), (bx0 + (bx1 - bx0) * 0.8, by0 - 40))
    c.line(p, GOLD + (255,), 7); ponta(c, p, GOLD + (255,), 54, 30)
    ty = min(q[1] for q in p) - 55
    ft = MON(34, 600); txt = 'RETIRADO DO FRASCO ORIGINAL'; tw = ft.getlength(txt)
    cx = (ax0 + bx1) / 2 - 20
    if ty < 560: cx = min(cx, 1420 - tw / 2)
    cx = max(cx, 40 + tw / 2)
    c.text((cx, ty), txt, ft, INK + (255,))
    x0 = bx1 + 30; y0 = max(by0 + 140, 900)
    c.rrect((x0, y0, x0 + CW, y0 + CH), 26, cor=(255, 255, 255, 245), outline=GOLD + (255,), w=4)
    c.text((x0 + CW / 2, y0 + 65), 'O QUE VOCÊ RECEBE', MON(24, 700), GOLDD + (255,))
    for i, t in enumerate([f'1 decant de {v} ml', 'perfume original', 'frasco de vidro', 'com borrifador']):
        yy = y0 + 160 + i * 82; c.ell((x0 + 62, yy), 16, GOLD + (255,))
        c.line([(x0 + 54, yy), (x0 + 60, yy + 7), (x0 + 71, yy - 7)], (255, 255, 255, 255), 4)
        c.text((x0 + 100, yy), t, MON(25, 500), INK + (255,), 'lm')
    c.sobre(im, 4).convert('RGB').save(out, quality=88, subsampling=0)
    os.remove(lab)


if __name__ == '__main__':
    src, nome, outd, pref = sys.argv[1:5]
    vols = [int(x) for x in (sys.argv[5] if len(sys.argv) > 5 else '5,10,30').split(',')]
    os.makedirs(outd, exist_ok=True)
    for v in vols:
        foto(src, nome, v, os.path.join(outd, f'{pref}-decant-{v}ml.jpg')); print('ok', v)
