"""Fades the soft floor shadow of a transparent render toward the image edges, so a cutout sits
on the canvas without showing the edge of its frame. Opaque pixels (the object) are untouched."""
import numpy as np
from PIL import Image


def fade(im, feather=0.12, bottom=0.0):
    im = im.convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    h, w = a.shape[:2]
    f = feather * min(w, h)
    x = np.arange(w)
    y = np.arange(h)
    dx = np.minimum(x, w - 1 - x)[None, :]
    dy = np.minimum(y, h - 1 - y)[:, None]
    d = np.clip(np.minimum(dx, dy) / f, 0, 1)
    m = d * d * (3 - 2 * d)
    alpha = a[:, :, 3] / 255.0
    soft = alpha < 0.985
    alpha = np.where(soft, alpha * m, alpha)
    if bottom > 0:
        # let everything dissolve toward the bottom edge (table legs cut by the frame)
        yy = (h - 1 - np.arange(h)) / (bottom * h)
        rb = np.clip(yy, 0, 1)
        rb = rb * rb * (3 - 2 * rb)
        alpha = alpha * rb[:, None]
    a[:, :, 3] = np.clip(alpha * 255.0, 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")
