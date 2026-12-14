# -*- coding: utf-8 -*-
"""Post-extraction image fixes for the OM5800 deliverables.

    python3 tools/dci/fix_images.py          (idempotent; run after extract.py)

Two raster leaks the text-layer pipeline cannot see, both confirmed by visual
audit of all 83 extracted figures:

1. ``x141.png`` (source p4, 1U chassis front render) carries a silkscreened
   name plate reading "Iseelink" + 光派通信 on the left ear.  The printed ink
   (dark glyphs + red swoosh) is replaced by the plate's own row-wise median
   colour, leaving a blank silver-green plate -- no brand, geometry untouched.
2. ``x699.png`` (source p65, 32x32 OXC internal optical path) embeds two
   Chinese strings (a boxed note and the figure title).  The band below the
   diagram is cleared and re-typeset in English with the same box layout.
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, 'img')
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def debrand_x141():
    path = os.path.join(IMG, 'x141.png')
    im = Image.open(path).convert('RGB')
    a = np.asarray(im).astype(np.int32)
    x0, y0, x1, y1 = 90, 316, 515, 448          # name-plate window (inside edge)
    win = a[y0:y1, x0:x1]
    rng = np.random.default_rng(7)

    def fill_pass(thr):
        lum = win.sum(axis=2) / 3.0
        rowmed = np.median(lum, axis=1, keepdims=True)
        ink = (np.abs(lum - rowmed) > thr) \
            | ((win[:, :, 0] - win[:, :, 1] > 25) & (win[:, :, 0] > 80))
        # dilate 3 px to swallow the anti-aliasing halo
        for _ in range(3):
            ink = ink | np.roll(ink, 1, 0) | np.roll(ink, -1, 0) \
                      | np.roll(ink, 1, 1) | np.roll(ink, -1, 1)
        ink[:2, :] = ink[-2:, :] = False        # keep the window border intact
        ink[:, :2] = ink[:, -2:] = False
        for r in range(win.shape[0]):
            good = win[r][~ink[r]]
            base = np.median(good, axis=0) if len(good) \
                else np.array([154, 164, 146])
            n = int(ink[r].sum())
            if not n:
                continue
            win[r][ink[r]] = np.clip(base + rng.normal(0, 1.0, (n, 3)), 0, 255)
        return int(ink.sum())

    n_ink = fill_pass(5.0) + fill_pass(3.5)     # second pass eats faint ghosts
    a[y0:y1, x0:x1] = win
    # audit: ghost-level deviation must be gone (plate texture stays ~+-4)
    chk = a[y0 + 4:y1 - 4, x0 + 4:x1 - 4].sum(axis=2) / 3.0
    med = np.median(chk, axis=1, keepdims=True)
    assert (np.abs(chk - med) > 12).sum() == 0, 'residual ink ghost on the plate'
    Image.fromarray(a.astype(np.uint8)).save(path)
    print('x141.png: name plate blanked (%d ink px)' % n_ink)


def retitle_x699():
    path = os.path.join(IMG, 'x699.png')
    im = Image.open(path).convert('RGB')
    dr = ImageDraw.Draw(im)
    dr.rectangle([40, 415, 585, 537], fill='white')          # note box + title
    dr.rectangle([54, 427, 571, 470], outline='black', width=1)
    f_note = ImageFont.truetype(FONT, 14)
    f_title = ImageFont.truetype(FONT, 16)
    l1 = 'Note: Two inputs cannot select the same output at the same time;'
    l2 = 'such a command is invalid.'
    for txt, y in ((l1, 431), (l2, 449)):
        w = dr.textlength(txt, font=f_note)
        dr.text(((54 + 571 - w) / 2, y), txt, fill='black', font=f_note)
    title = '32\u00d732 Optical Switch Internal Optical Path Diagram'
    w = dr.textlength(title, font=f_title)
    dr.text(((621 - w) / 2, 498), title, fill='black', font=f_title)
    im.save(path)
    print('x699.png: Chinese note/title re-typeset in English')


if __name__ == '__main__':
    debrand_x141()
    retitle_x699()
