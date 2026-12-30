"""Trees and bushes that hold on to the rock."""
import math
import numpy as np
from kit import Bag, tube, pigment
from rock import noise3

class Plants:
    def __init__(self, seed=3):
        self.leaf, self.leaf2, self.bark, self.rng, self.n = Bag(), Bag(), Bag(), np.random.default_rng(seed), 0
    def clump(self, c, w, tall, seed):   # a cloud of needles or leaves, bumpy all over
        n, m = 12, 18; th, ph = np.meshgrid(np.linspace(0.0, math.pi, n), np.arange(m) / m * math.tau, indexing="ij"); u = np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)], -1); b = 1 + 0.42 * noise3(u * 2.6 + seed * 3.3, seed) + 0.20 * noise3(u * 6 + seed, seed)
        v = c + u * b[..., None] * np.array([w, w * 0.85, w * tall]); (self.leaf if seed % 2 else self.leaf2).add(v.reshape(-1, 3), [(i * m + q, i * m + (q + 1) % m, (i + 1) * m + (q + 1) % m, (i + 1) * m + q) for i in range(n - 1) for q in range(m)])
    def tree(self, at, s, lean):   # a mountain pine: a crooked stem and level clouds of needles, wider below
        rng = self.rng; self.n += 1; k = np.linspace(0, 1, 9)[:, None]; stem = at + np.array([lean, 0, 1.0]) * s * k + np.array([1, 0, 0]) * s * 0.09 * np.sin(k * 6 + lean * 9); tube(self.bark, stem, np.linspace(0.050, 0.014, 9) * s, sides=5); count = rng.integers(6, 10)
        for j in range(count):
            t = 0.34 + 0.68 * j / (count - 1); side = (-1) ** j * (1.05 - t) * rng.uniform(0.15, 0.62); c = stem[min(8, int(t * 8.9))] + np.array([side * s, rng.uniform(-0.18, 0.1) * s, rng.uniform(-0.03, 0.03) * s]); self.clump(c, s * (0.33 - 0.17 * t) * rng.uniform(0.8, 1.25), 0.42, self.n * 11 + j)
    def bush(self, at, s): self.n += 1; self.clump(at, s, 0.62, self.n)
    def make(self):
        self.leaf.make("leaf", pigment("leaf", (52, 92, 80)), True); self.leaf2.make("leaf2", pigment("leaf2", (74, 116, 92)), True); self.bark.make("bark", pigment("bark", (66, 56, 54)))
