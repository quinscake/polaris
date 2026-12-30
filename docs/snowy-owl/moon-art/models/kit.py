"""Building blocks for the film's models: boxes, tubes, turned shapes, roofs. Everything is plain numbers, so it is the same each time."""
import bpy, math, os, random
import numpy as np

TAU = math.tau


def mix(a, b, k):
    return a + (b - a) * k


class Bag:
    """Collects the surfaces of one material. Each piece gets its own number, so that ink lines can be drawn between pieces."""
    count = 0

    def __init__(self):
        self.v, self.f, self.i, self.n = [], [], [], 0

    def add(self, v, f, piece=None):
        if piece is None:
            Bag.count += 1
            piece = Bag.count
        v = np.asarray(v, float).reshape(-1, 3)
        self.v.append(v)
        n = self.n
        self.f.extend(tuple(a + n for a in q) for q in f)
        self.i.extend([piece] * len(f))
        self.n += len(v)

    def make(self, name, material, smooth=False, group=""):
        if not self.f:
            return None
        me = bpy.data.meshes.new(name)
        me.from_pydata(np.concatenate(self.v).tolist(), [], self.f)
        rnd = random.Random(7)
        table = {}
        cols = np.empty((len(self.i), 4), np.float32)
        for k, p in enumerate(self.i):
            if p not in table:
                table[p] = (rnd.random(), rnd.random(), rnd.random(), 1)
            cols[k] = table[p]
        at = me.attributes.new("piece", "FLOAT_COLOR", "FACE")
        at.data.foreach_set("color", cols.ravel())
        if smooth:
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.materials.append(material)
        me.validate()
        me.update()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.lightgroup = group
        return ob


BOX = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


class Frame:
    """One side of the building: o is out from the axis, l along the wall, z up."""

    def __init__(self, a):
        self.out, self.along = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])

    def at(self, o, l, z):
        return self.out * o + self.along * l + np.array([0, 0, z])

    def box(self, bag, o, l, z, do, dl, dz, piece=None, top=1.0):
        q = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
        bag.add([self.at(o + a * do * (top if c > 0 else 1), l + b * dl * (top if c > 0 else 1), z + c * dz) for a, b, c in q], BOX, piece)


def tube(bag, pts, r, sides=6, up=(0, 0, 1), piece=None, squash=1.0, start=0.0, end=TAU, caps=True):
    """A round bar along points. r: one number or one per point. squash: height against width."""
    p = np.asarray(pts, float)
    n = len(p)
    r = np.full(n, r, float) if np.isscalar(r) else np.asarray(r, float)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12
    up = np.broadcast_to(np.asarray(up, float), p.shape)
    s = np.cross(t, up)
    s /= np.linalg.norm(s, axis=1, keepdims=True) + 1e-12
    w = np.cross(s, t)
    a = np.linspace(start, end, sides, endpoint=abs(end - start - TAU) > 1e-6)
    m = len(a)
    v = (p[:, None] + s[:, None] * (np.cos(a)[None, :, None] * r[:, None, None]) + w[:, None] * (np.sin(a)[None, :, None] * r[:, None, None] * squash)).reshape(-1, 3)
    closed = abs(end - start - TAU) < 1e-6
    f = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m if closed else m - 1)]
    if caps and closed:
        f += [tuple(range(m - 1, -1, -1)), tuple((n - 1) * m + j for j in range(m))]
    bag.add(v, f, piece)


def lathe(bag, profile, at=(0, 0, 0), sides=24, piece=None, turn=0.0, flat=0):
    """A turned shape from (radius, height) pairs. flat: number of sides for an angular one."""
    m = flat or sides
    a = np.arange(m) / m * TAU + turn
    v = [(at[0] + r * math.cos(b), at[1] + r * math.sin(b), at[2] + z) for r, z in profile for b in a]
    f = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(len(profile) - 1) for j in range(m)]
    f += [tuple(range(m - 1, -1, -1)), tuple((len(profile) - 1) * m + j for j in range(m))]
    bag.add(v, f, piece)


# ---- materials: every one also writes its piece number, for the ink ----
def pigment(name, color, rough=1.0, through=0.0, glow=0.0, shine=0.0):
    """through: how much light comes out on the other side. glow: gives light itself."""
    m = bpy.data.materials.new(name)
    t = m.node_tree
    t.nodes.clear()
    out = t.nodes.new("ShaderNodeOutputMaterial")
    lin = tuple(((c / 255) / 12.92 if c / 255 <= 0.04045 else ((c / 255 + 0.055) / 1.055) ** 2.4) for c in color) + (1,)
    d = t.nodes.new("ShaderNodeBsdfDiffuse")
    d.inputs["Color"].default_value = lin
    last = d.outputs[0]
    if through:
        tr = t.nodes.new("ShaderNodeBsdfTranslucent")
        tr.inputs["Color"].default_value = lin
        mx = t.nodes.new("ShaderNodeMixShader")
        mx.inputs[0].default_value = through
        t.links.new(last, mx.inputs[1])
        t.links.new(tr.outputs[0], mx.inputs[2])
        last = mx.outputs[0]
    if glow:
        em = t.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = lin
        em.inputs["Strength"].default_value = glow
        ad = t.nodes.new("ShaderNodeAddShader")
        t.links.new(last, ad.inputs[0])
        t.links.new(em.outputs[0], ad.inputs[1])
        last = ad.outputs[0]
    t.links.new(last, out.inputs["Surface"])
    for aov, src in (("piece", None), ("paint", lin), ("crack", None)):
        o = t.nodes.new("ShaderNodeOutputAOV")
        o.aov_name = aov
        if src:
            o.inputs["Color"].default_value = src
        else:
            at = t.nodes.new("ShaderNodeAttribute")
            at.attribute_name = aov
            t.links.new(at.outputs["Color"], o.inputs["Color"])
    return m


# ---- the darkroom: one render for each light, plus depth, slope and piece numbers ----
def setup(w, h, samples):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples, s.cycles.use_denoising = samples, True
    s.cycles.use_adaptive_sampling = True
    s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.transmission_bounces = 5, 3, 4
    s.cycles.sample_clamp_indirect = 4
    s.view_settings.view_transform = "Standard"
    s.render.film_transparent = True
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.render.use_persistent_data = True
    return s


def camera(eye, look, lens=None, ortho=None, shift=(0, 0)):
    from mathutils import Vector
    c = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    if ortho:
        c.data.type, c.data.ortho_scale = "ORTHO", ortho
    if lens:
        c.data.lens = lens
    c.data.shift_x, c.data.shift_y = shift
    c.data.clip_end = 1000
    c.location = eye
    c.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(c)
    bpy.context.scene.camera = c
    return c


def sun(direction, color, power, angle=3.0, name="sun"):
    from mathutils import Vector
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "SUN"))
    l.data.energy, l.data.color, l.data.angle = power, color, math.radians(angle)
    l.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(l)
    return l


def lamp(at, color, power, size=0.08, name="lamp"):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT"))
    l.data.energy, l.data.color, l.data.shadow_soft_size = power, color, size
    l.location = at
    bpy.context.scene.collection.objects.link(l)
    return l


def sky(color, power, floor=None):
    """An even light from above, a little less from below: what the ink calls the soft side."""
    w = bpy.data.worlds.new("sky")
    bpy.context.scene.world = w
    t = w.node_tree
    bg = t.nodes.get("Background") or t.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (*color, 1)
    bg.inputs["Strength"].default_value = power
    return w


def shoot(folder, name, lights, data=True, samples=None):
    """lights: { name: function that switches the lights }. Saves one array per light, and the data passes with the first."""
    import OpenImageIO as oiio
    s = bpy.context.scene
    vl = s.view_layers[0]
    os.makedirs(folder, exist_ok=True)
    for k, (light, switch) in enumerate(lights.items()):
        switch()
        first = data and k == 0
        vl.use_pass_z = vl.use_pass_normal = first
        while len(vl.aovs):
            vl.aovs.remove(vl.aovs[0])
        if first:
            for n in ("piece", "paint", "crack"):
                a = vl.aovs.add()
                a.name, a.type = n, "COLOR"
        im = s.render.image_settings
        im.media_type = "MULTI_LAYER_IMAGE"
        im.file_format = "OPEN_EXR_MULTILAYER"
        im.color_depth, im.exr_codec = "32", "ZIP"
        path = os.path.join(folder, "%s-%s.exr" % (name, light))
        s.render.filepath = path
        bpy.ops.render.render(write_still=True)
        i = oiio.ImageInput.open(path)
        spec, px, out = None, None, {}
        sub = 0
        while i.seek_subimage(sub, 0):
            spec = i.spec()
            px = np.asarray(i.read_image(sub, 0, 0, spec.nchannels, oiio.FLOAT)).reshape(spec.height, spec.width, spec.nchannels)
            for c, ch in enumerate(spec.channelnames):
                out[(spec.getattribute("name") or "") + "|" + ch if "." not in ch else ch] = px[:, :, c]
            sub += 1
        i.close()
        os.remove(path)
        if k == 0:
            print("PASSES", sorted(out))
        np.savez(os.path.join(folder, "%s-%s.npz" % (name, light)), **{a.replace("/", "_"): b.astype(np.float32) for a, b in out.items()})
        print("SHOT", name, light, px.shape, flush=True)
