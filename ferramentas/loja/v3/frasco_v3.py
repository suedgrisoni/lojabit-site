"""Foto do FRASCO LACRADO no mesmo padrão das fotos de decant (modelo v3 da @LOJABIT).
Frasco nítido à esquerda + selo "FRASCO X ML / LACRADO" + cartão "O que você recebe".
Uso: frasco_v3.foto(frasco_2000.jpg, ml, saida.jpg)"""
import os, numpy as np, cv2
from PIL import Image
import v3gen as V

N = V.N


def foto(src, ml, out):
    A = V._objeto(src)
    ha = 1180
    a = V.obj(A, ha)
    if a.shape[1] > 980:
        a = V.obj(A, int(ha * 980 / a.shape[1]))
    h, w = a.shape[:2]
    cv = np.ones((N, N, 3), np.float32)
    xa = max(60, int(640 - w / 2))
    V.put(cv, a, xa, 1760, refl=0.10, sh=0.55)
    im = Image.fromarray((cv.clip(0, 1) * 255).astype(np.uint8))
    c = V.Cam()
    # selo (mesmo lugar e tamanho do selo dos decants)
    cx, cy, r = 1656, 330, 205
    c.ell((cx, cy), r, V.GOLD + (255,)); c.ell((cx, cy), r - 9, (255, 255, 255, 255))
    c.ell((cx, cy), r - 22, V.GOLD + (255,)); c.ell((cx, cy), r - 25, (255, 255, 255, 255))
    c.text((cx, cy - 72), 'FRASCO', V.fnt('CormorantGaramond[wght].ttf', 78, 600), V.INK + (255,))
    c.text((cx, cy + 12), f'{ml} ML', V.MON(48, 600), V.INK + (255,))
    c.text((cx, cy + 92), 'LACRADO DE FÁBRICA', V.MON(13, 600), V.INK + (255,))
    # cartão
    CW, CH = V.CW, 420
    x0 = N - 40 - CW; y0 = 900
    c.rrect((x0, y0, x0 + CW, y0 + CH), 26, cor=(255, 255, 255, 245), outline=V.GOLD + (255,), w=4)
    c.text((x0 + CW / 2, y0 + 65), 'O QUE VOCÊ RECEBE', V.MON(24, 700), V.GOLDD + (255,))
    for i, t in enumerate([f'1 frasco de {ml} ml', 'lacrado de fábrica', 'perfume original']):
        yy = y0 + 160 + i * 82; c.ell((x0 + 62, yy), 16, V.GOLD + (255,))
        c.line([(x0 + 54, yy), (x0 + 60, yy + 7), (x0 + 71, yy - 7)], (255, 255, 255, 255), 4)
        c.text((x0 + 100, yy), t, V.MON(25, 500), V.INK + (255,), 'lm')
    c.sobre(im, 4).convert('RGB').save(out, quality=88, subsampling=0)
