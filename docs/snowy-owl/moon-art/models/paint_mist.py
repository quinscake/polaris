"""Ribbons of mist: soft washes that lie level and thin out at both ends."""
import numpy as np
from ink import *
from ink import _enlarge
def paint_mist(i, w=720, h=180):
    r = np.random.default_rng(70 + i); x, y = np.linspace(-1, 1, w)[None], np.linspace(-1, 1, h)[:, None]; p = r.uniform(0, 6.28, 8); wave = lambda k: 0.10 * np.sin(2.3 * x + p[k]) + 0.055 * np.sin(5.1 * x + p[k + 1]); ends = np.clip(1 - np.abs(x) ** 2.4, 0, 1) ** 1.3
    n = noise(h, w // 5 + 1, 26, 90 + i, 3); fine = n[:, np.clip((np.arange(w) / 5).astype(int), 0, n.shape[1] - 1)]; fine = _soften_x(fine, 6); a = np.zeros((h, w))
    for k, (up, down, much) in enumerate(((0.10, 0.27, 0.62), (0.055, 0.13, 0.42), (0.045, 0.09, 0.34))):   # a wide pale layer, then two narrower ones: firm above, lost below
        mid = wave(k) + (k - 1) * 0.055 * np.sin(1.7 * x + p[5 + k % 3]); d = y - mid + 0.05 * fine; g = np.exp(-(d / np.where(d < 0, up, down) / (0.35 + 0.65 * ends)) ** 2); a = 1 - (1 - a) * (1 - much * g * ends * (1 + 0.35 * fine))
    a = np.clip(a, 0, 1) * step(1 - np.abs(y), 0.0, 0.22) * np.ones((h, w)); c = np.array([206, 218, 214]) / 255 * (0.96 + 0.05 * fine)[..., None]; return c, a
def _soften_x(q, s): k = np.exp(-0.5 * (np.arange(-3 * s, 3 * s + 1) / s) ** 2); k /= k.sum(); return np.stack([np.convolve(np.pad(row, 3 * s, mode='edge'), k, 'valid') for row in q])
