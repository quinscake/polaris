"""Mountains by displacement: a plain column, and a height map that pushes every point of it in or out."""
import bpy, math, zlib
import numpy as np

def _hash(ix, iy, iz, seed):
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + iz.astype(np.int64) * 1440662683 + seed * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1103515245) & 0xFFFFFFFF
    return (h ^ (h >> 16)) & 0xFFFFFFFF
_G = np.array([(1,1,0),(-1,1,0),(1,-1,0),(-1,-1,0),(1,0,1),(-1,0,1),(1,0,-1),(-1,0,-1),(0,1,1),(0,-1,1),(0,1,-1),(0,-1,-1)], float)
def noise3(p, seed=0):   # smooth noise in space, about -1 to 1
    i = np.floor(p); f = p - i; u = f * f * f * (f * (f * 6 - 15) + 10); out = 0
    for c in range(8):
        o = np.array([c & 1, (c >> 1) & 1, (c >> 2) & 1]); g = _G[_hash(i[..., 0] + o[0], i[..., 1] + o[1], i[..., 2] + o[2], seed) % 12]
        w = np.prod(np.where(o == 1, u, 1 - u), -1); out = out + w * ((f - o) * g).sum(-1)
    return out * 1.5
def fbm(p, seed, n=4, gain=0.5):
    a, t, out = 1.0, 0.0, 0
    for k in range(n): out = out + a * noise3(p * 2 ** k + 17.3 * k, seed + k); t += a; a *= gain
    return out / t
def smooth(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def cells(p, seed):
    """Space split into blocks: -> distance to the nearest joint (0 on it), and a number for each block."""
    i = np.floor(p).astype(np.int64); f = p - i; one = np.full(p.shape[:-1], 1e9); two = one.copy(); who = np.zeros(p.shape[:-1])
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                h = _hash(i[..., 0] + a, i[..., 1] + b, i[..., 2] + c, seed); g = np.stack([(h & 1023) / 1023.0, ((h >> 10) & 1023) / 1023.0, ((h >> 20) & 1023) / 1023.0], -1) * 0.86 + 0.07
                d = np.sqrt((((np.array([a, b, c]) + g) - f) ** 2).sum(-1)); near = d < one; two = np.where(near, one, np.minimum(two, d)); who = np.where(near, (h % 997) / 997.0, who); one = np.where(near, d, one)
    return two - one, who

def height(p, r, seed, rough=1.0):
    """The displacement map: how far the rock stands out at a point, in parts of the column's radius, and how deep in a crack it lies."""
    q = p / r; warp = np.stack([fbm(q * np.array([0.8, 0.8, 0.5]), seed + 50 + k, 3) for k in range(3)], -1); w = q + np.array([0.34, 0.34, 0.8]) * warp
    e1, c1 = cells(w * np.array([1.35, 1.35, 0.17]), seed); e2, c2 = cells(w * np.array([3.1, 3.1, 0.42]) + 5, seed + 1); e3, c3 = cells(w * np.array([6.6, 6.6, 0.75]) + 11, seed + 2)
    j1, j2, j3 = 1 - smooth(e1, 0, 0.16), 1 - smooth(e2, 0, 0.15), 1 - smooth(e3, 0, 0.16)
    bed = np.abs(((q[..., 2] * 0.62 + 0.30 * warp[..., 0] + 0.35 * c1) % 1) - 0.5); beds = smooth(bed, 0.455, 0.5); grain = fbm(w * np.array([5, 5, 2.0]), seed + 3, 4)
    d = 0.52 * (c1 - 0.5) - 0.17 * j1 + 0.20 * (c2 - 0.5) - 0.075 * j2 + 0.060 * (c3 - 0.5) - 0.026 * j3 - 0.05 * beds + 0.075 * grain
    return rough * d, np.clip(np.maximum.reduce([smooth(j1, 0.35, 0.95), 0.80 * smooth(j2, 0.45, 0.98), 0.50 * smooth(j3, 0.55, 1.0), 0.55 * smooth(beds, 0.4, 1) * (c2 > 0.35)]), 0, 1)

def column(*a, **k):
    import hashlib, os, tempfile   # working out a column takes seconds, so each one is kept until its numbers change
    me = os.environ.get("POLARIS_ROCKS") or os.path.join(tempfile.gettempdir(), "polaris-rocks"); os.makedirs(me, exist_ok=True); f = os.path.join(me, hashlib.sha1((repr(a) + repr(sorted(k.items())) + "v4").encode()).hexdigest()[:16] + ".npz")
    if not os.path.exists(f): P, c = _column(*a, **k); np.savez(f, P=P.astype(np.float32), c=c.astype(np.float32))
    z = np.load(f); return z["P"].astype(float), z["c"]

def _column(x, y, r, h, seed, foot=0.0, top=0.7, lean=0.0, ledges=2, na=320, nz=400, flat=False, squash=1.0, rough=1.0, grain=1.0):
    """-> points (nz, na, 3) and how deep in a crack each lies. top: how much of the width is left at the shoulder. grain: the size of its blocks against its width."""
    rng = np.random.default_rng(seed); a = np.arange(na) / na * math.tau; s = np.linspace(0, 1, nz)
    body = 1 - (1 - top) * smooth(s, -0.1, 1.0)
    for k in range(ledges): c = rng.uniform(0.35, 0.90); body = body * (1 - rng.uniform(0.08, 0.20) * smooth(s, c, c + 0.02))
    turn = 0.965 if not flat else 0.990; cap = np.where(s > turn, np.sqrt(np.clip(1 - ((s - turn) / (1 - turn)) ** 2, 0, 1)), 1.0); rr = r * body * cap
    ax = x + lean * h * s ** 1.5 + 0.05 * r * np.sin(s * 7 + seed); z = h * s
    p = np.stack([ax[:, None] + rr[:, None] * np.cos(a), y + rr[:, None] * np.sin(a) * squash, np.broadcast_to(z[:, None], (nz, na))], -1); n = np.stack([np.broadcast_to(np.cos(a), (nz, na)), np.broadcast_to(np.sin(a), (nz, na)), np.zeros((nz, na))], -1)
    d, crack = height(p.reshape(-1, 3) + seed * 3.1, r * grain, seed, rough); d, crack = d.reshape(nz, na), crack.reshape(nz, na)
    head = height(np.stack([x + r * 0.6 * np.cos(a) + 0 * z[:, None], y + r * 0.6 * np.sin(a) + 0 * z[:, None], np.zeros((nz, na))], -1).reshape(-1, 3) + seed * 3.1, r * 0.8, seed + 7)[0].reshape(nz, na)   # blocks end at different heights
    p = p + n * (d * r * grain * np.sqrt(np.clip(cap, 0.0, 1))[:, None])[..., None]; p[..., 2] = p[..., 2] * (1 + (0.10 if not flat else 0.004) * head * smooth(s, 0.2, 1.0)[:, None]) + foot; return p, crack

BLUE, GREEN = 0.22, 0.80   # the two stones of the old landscapes: azurite and malachite
def skin(name, P, material, crack=None, smooth_=True, hue=None):
    """A closed column of points becomes a surface, with a lid. hue: BLUE or GREEN, for rocks."""
    nz, na = P.shape[:2]; me = bpy.data.meshes.new(name); v = np.concatenate([P.reshape(-1, 3), P[-1].mean(0, keepdims=True)]).astype(np.float32); i = np.arange(nz - 1)[:, None] * na; j = np.arange(na)[None]; k = (j + 1) % na
    q = np.stack([i + j, i + k, i + na + k, i + na + j], -1).reshape(-1, 4); lid = np.stack([(nz - 1) * na + j[0], (nz - 1) * na + k[0], np.full(na, nz * na)], -1)
    me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel()); me.loops.add(q.size + lid.size); me.loops.foreach_set("vertex_index", np.concatenate([q.ravel(), lid.ravel()]).astype(np.int32))
    me.polygons.add(len(q) + len(lid)); me.polygons.foreach_set("loop_start", np.concatenate([np.arange(len(q)) * 4, q.size + np.arange(len(lid)) * 3]).astype(np.int32)); me.polygons.foreach_set("use_smooth", np.full(len(q) + len(lid), smooth_))
    me.materials.append(material); me.update(calc_edges=True); me.validate(); c = np.random.default_rng(zlib.crc32(name.encode())).random(3); c[0] = c[0] if hue is None else hue; at = me.attributes.new("piece", "FLOAT_COLOR", "FACE"); at.data.foreach_set("color", np.tile(np.append(c, 1), (len(me.polygons), 1)).astype(np.float32).ravel())
    if crack is not None: s = np.broadcast_to(np.linspace(0, 1, nz)[:, None], (nz, na)); ca = me.attributes.new("crack", "FLOAT_COLOR", "POINT"); ca.data.foreach_set("color", np.concatenate([np.stack([crack, s, np.full((nz, na), c[0]), np.ones((nz, na))], -1).reshape(-1, 4), [[0, 1, c[0], 1]]]).astype(np.float32).ravel())
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob

def ledge_spots(P, n, seed, steep=0.55, low=0.25):
    """Places level enough for a tree to hold on to."""
    a = np.roll(P, -1, 1) - np.roll(P, 1, 1); b = np.gradient(P, axis=0); m = np.cross(a, b); m /= np.linalg.norm(m, axis=-1, keepdims=True) + 1e-12; h = P[..., 2]; ok = (m[..., 2] > steep) & (h > h.min() + low * (h.max() - h.min())) & (m[..., 1] < 0.35)
    k = np.argwhere(ok); rng = np.random.default_rng(seed); return [P[tuple(q)] for q in k[rng.permutation(len(k))[:n]]] if len(k) else []
