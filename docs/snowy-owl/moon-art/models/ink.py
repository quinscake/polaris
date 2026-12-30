"""From light passes to a painting: flat washes in two or three tones, and ink where forms meet. Needs numpy only, so it also runs inside Blender."""
import numpy as np

def _steps(n, s):   # where each point falls on a coarse grid, and the four weights of a smooth curve through it
    x = np.arange(n) / s + 1; i = np.floor(x).astype(int); f = x - i; return i, np.stack([((2 - f) * f - 1) * f / 2, ((3 * f - 5) * f * f + 2) / 2, ((4 - 3 * f) * f + 1) * f / 2, (f - 1) * f * f / 2], -1)
def _enlarge(g, h, w, s):
    (iy, wy), (ix, wx) = _steps(h, s), _steps(w, s); t = sum(g[np.clip(iy + k - 1, 0, g.shape[0] - 1)] * wy[:, k:k + 1] for k in range(4)); return sum(t[:, np.clip(ix + k - 1, 0, g.shape[1] - 1)] * wx[None, :, k] for k in range(4))
def _soften(x, s):   # the bell curve, by way of waves: quick for any width
    if s < 0.05: return x
    h, w = x.shape; p = int(4 * s) + 2; q = np.pad(x, p, mode='symmetric' if p < min(h, w) else 'edge'); f = np.exp(-2 * (np.pi * s) ** 2 * (np.fft.fftfreq(q.shape[0])[:, None] ** 2 + np.fft.rfftfreq(q.shape[1])[None] ** 2)); return np.fft.irfft2(np.fft.rfft2(q) * f, q.shape)[p:p + h, p:p + w]
def _pick(c, y, x):   # the picture's value between its points
    h, w = c.shape; y, x = np.clip(y, 0, h - 1), np.clip(x, 0, w - 1); i, j = np.minimum(y.astype(int), h - 2), np.minimum(x.astype(int), w - 2); a, b = y - i, x - j; return (c[i, j] * (1 - b) + c[i, j + 1] * b) * (1 - a) + (c[i + 1, j] * (1 - b) + c[i + 1, j + 1] * b) * a
def _around(x, best):   # the largest, or smallest, of a point and its eight neighbours
    q = np.pad(x, 1, mode='edge'); return best.reduce([q[1 + a:q.shape[0] - 1 + a, 1 + b:q.shape[1] - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)])

def srgb(x): x = np.clip(x, 0, None); return np.where(x <= 0.0031308, 12.92 * x, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - 0.055)
def lum(c): return c[..., 0] * 0.2126 + c[..., 1] * 0.7152 + c[..., 2] * 0.0722
def step(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def blur(x, s): return _soften(x, s) if x.ndim == 2 else np.stack([_soften(x[..., k], s) for k in range(x.shape[2])], -1)
def mix(a, b, k): k = k[..., None] if np.ndim(k) == 2 and np.ndim(a if np.ndim(a) > np.ndim(b) else b) >= 1 else k; return a + (b - a) * k
def noise(h, w, size, seed, octaves=4):   # soft clouds of numbers, about -1 to 1
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1; tot = 0
    for o in range(octaves):
        s = max(2, size / 2 ** o); g = r.standard_normal((int(h / s) + 4, int(w / s) + 4)).astype(np.float32)
        out += (amp * _enlarge(g, h, w, s)).astype(np.float32); tot += amp; amp *= 0.5
    return out / tot
def load(folder, name, lights):
    d = {}
    for k, l in enumerate(lights):
        z = np.load(f'{folder}/{name}-{l}.npz'); g = lambda p, ch: np.stack([z[f'ViewLayer.{p}.{c}'] for c in ch], -1)
        a = z['ViewLayer.Combined.A']; d[l] = g('Combined', 'RGB') / np.maximum(a, 1e-3)[..., None] * (a > 0.01)[..., None]
        if 'ViewLayer.Depth.Z' in z.files: d.update(crack=np.nan_to_num(g('crack', 'RGB') / np.maximum(a, 1e-3)[..., None]), A=a, Z=z['ViewLayer.Depth.Z'], N=g('Normal', 'XYZ'), piece=g('piece', 'RGB'), paint=g('paint', 'RGB') / np.maximum(z['ViewLayer.paint.A'] if 'ViewLayer.paint.A' in z.files else a, 1e-3)[..., None])
    return d
def grad(x):   # how much changes from one side of a pixel to the other
    if x.ndim == 2: x = x[..., None]
    return np.sqrt(((np.roll(x, -1, 1) - np.roll(x, 1, 1)) ** 2 + (np.roll(x, -1, 0) - np.roll(x, 1, 0)) ** 2).sum(-1)) / 2
def lines(d, piece=1.0, slope=1.0, depth=1.0, near=0.02):   # -> (inner, outer), 0 to 1
    A = d['A']; e = step(grad(d['piece'] * A[..., None]), 0.05, 0.22) * piece; n = step(grad(d['N'] * A[..., None]), 0.18, 0.50) * slope
    Z = np.where(A > 0.5, d['Z'], np.nan); zmin = _around(np.where(np.isnan(Z), 1e9, Z), np.minimum); zmax = _around(np.where(np.isnan(Z), -1e9, Z), np.maximum); jump = step((zmax - zmin), near, near * 4) * (A > 0.5) * depth
    rim = step(grad(A), 0.15, 0.45); return np.clip(np.maximum(e, n), 0, 1), np.clip(np.maximum(jump, rim), 0, 1)
def tremble(img, amount, size, seed):   # a hand, not a ruler
    h, w = img.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); dy, dx = noise(h, w, size, seed, 2) * amount, noise(h, w, size, seed + 1, 2) * amount
    f = lambda c: _pick(c, yy + dy, xx + dx); return f(img) if img.ndim == 2 else np.stack([f(img[..., k]) for k in range(img.shape[2])], -1)
def save(path, rgb, a, quality=None):   # .png, or .webp with a quality
    q = np.clip(np.concatenate([rgb, a[..., None]], -1), 0, 1).astype(np.float32)
    try: from PIL import Image
    except ImportError:   # inside Blender
        import bpy; im = bpy.data.images.new('page', q.shape[1], q.shape[0], alpha=True); im.pixels.foreach_set(q[::-1].ravel()); im.file_format = 'WEBP' if quality else 'PNG'; im.filepath_raw = path; im.save(quality=quality or 90); bpy.data.images.remove(im); return
    Image.fromarray((q * 255 + 0.5).astype('uint8'), 'RGBA').save(path, **(dict(quality=quality, method=6) if quality else {}))
def shrink(rgb, a, k):   # the same picture, smaller
    h, w = a.shape; H, W = max(2, round(h * k)), max(2, round(w * k)); y, x = np.meshgrid((np.arange(H) + 0.5) * h / H - 0.5, (np.arange(W) + 0.5) * w / W - 0.5, indexing='ij'); q = [np.clip(_pick(_soften(c, 0.40 / k), y, x), 0, 1) for c in [a] + [rgb[..., i] * a for i in range(3)]]
    return np.stack(q[1:], -1) / np.maximum(q[0], 1e-3)[..., None], q[0]
def on(bg, rgb, a): return bg * (1 - a[..., None]) + rgb * a[..., None]
