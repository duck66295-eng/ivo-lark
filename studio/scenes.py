"""The case study photographs. blender -b --factory-startup -P scenes.py -- OUT SCALE SAMPLES name [name ...]
SCALE 1 is full size. Everything is modelled here or in products.py; the artwork comes from art/art.html."""
import bpy, sys, os, math, random, time
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit, products
from kit import *

kit.SCREENS = os.path.join(HERE, "screens")
kit.FONT = os.path.join(HERE, "legend.ttf")
ART = os.path.join(HERE, "art")
OUT, SCALE, SAMPLES, *NAMES = sys.argv[sys.argv.index("--") + 1:]
SCALE, SAMPLES = float(SCALE), int(SAMPLES)
WIDE, SQUARE = (2000, 1125), (1400, 1400)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    products.keycap_mesh.__defaults__[0].clear()
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "OPTIX"
    p.get_devices()
    for d in p.devices:
        d.use = d.type == "OPTIX"
    c = s.cycles
    c.device = "GPU"
    c.samples = SAMPLES
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.02
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.max_bounces = 7
    c.sample_clamp_indirect = 5
    s.view_settings.view_transform = "Khronos PBR Neutral"
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.image_settings.color_depth = "16"
    s.world = bpy.data.worlds.new("w")
    s.world.use_nodes = True
    ambient(0.004)


def ambient(v, tint=(1, 1, 1)):
    bg = bpy.context.scene.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*tint, 1)
    bg.inputs[1].default_value = v


def light(loc, target, w, h, power, tint=(1, 1, 1), spread=180):
    l = bpy.data.lights.new("soft", "AREA")
    l.shape = "RECTANGLE"
    l.size, l.size_y = w * U, h * U
    l.energy = power
    l.color = tint
    l.spread = math.radians(spread)
    o = bpy.data.objects.new("soft", l)
    bpy.context.collection.objects.link(o)
    o.location = Vector(loc) * U
    o.rotation_euler = (Vector(target) * U - o.location).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    return o


def camera(target, az, el, dist, lens=85, shift=(0, 0), fstop=0, focus=None):
    """target and dist in millimetres."""
    cd = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cd)
    bpy.context.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    cd.lens, cd.clip_end = lens, 5000
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    t = Vector(target) * U
    cam.location = t + d * dist * U
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cd.shift_x, cd.shift_y = shift
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = (cam.location - Vector(focus or target) * U).length


def render(name, size):
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y = round(size[0] * SCALE), round(size[1] * SCALE)
    s.render.filepath = os.path.join(OUT, name + ".png")
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print("SHOT", name, f"{time.time() - t:.0f}s", flush=True)


def art(name, w, h, plane="XZ", glow=0.0, z0=0.5, rough=0.5, bump=0.0, coat=0.0):
    """Artwork laid over an object by its own measurements. glow lights it from behind; otherwise it is ink on the surface."""
    m = material(f"art_{name}_{glow}", 0.0 if glow else 0.8, rough, coat=coat, bump=bump, bump_scale=180)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    co = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeSeparateXYZ")
    cb = nt.nodes.new("ShaderNodeCombineXYZ")
    t = nt.nodes.new("ShaderNodeTexImage")
    path = name if os.path.isabs(name) else os.path.join(ART, name + ".png")
    t.image = bpy.data.images.load(path, check_existing=True)
    t.extension = "EXTEND"
    nt.links.new(co.outputs["Object"], mp.inputs[0])
    for axis, size, off, dst in (("X", w, 0.5, "X"), (plane[1], h, z0, "Y")):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = "MULTIPLY_ADD"
        n.inputs[1].default_value = 1 / (size * U)
        n.inputs[2].default_value = off
        nt.links.new(mp.outputs[axis], n.inputs[0])
        nt.links.new(n.outputs[0], cb.inputs[dst])
    nt.links.new(cb.outputs[0], t.inputs["Vector"])
    nt.links.new(t.outputs["Color"], b.inputs["Emission Color" if glow else "Base Color"])
    if glow:
        b.inputs["Emission Strength"].default_value = glow
    return m


def wet(name="wet", color=0.012, lo=0.06, hi=0.55, scale=0.35):
    """Street after rain: puddles are smooth, the rest is rough."""
    m = material(name, color, 0.4, bump=0.25, bump_scale=9)
    nt = m.node_tree
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = 5
    r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.42, 0.60
    r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = lo, hi
    co = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(co.outputs["Object"], n.inputs["Vector"])
    nt.links.new(n.outputs["Fac"], r.inputs["Value"])
    nt.links.new(r.outputs["Result"], nt.nodes["Principled BSDF"].inputs["Roughness"])
    return m


def floor(mat, size=9000, z=0):
    return box(size, size, 10, 0, (0, 0, z - 10), mat, name="floor")


def lift(root, x=0, y=0, z=0, turn=0, lean=0):
    root.location = Vector((x, y, z)) * U
    root.rotation_euler = (math.radians(lean), 0, math.radians(turn))
    bpy.context.view_layer.update()


def make(pid, M):
    return kit.group(pid, products.PRODUCTS[pid], M)


def phone(M, screen):
    def b():
        plate(72.5, 150, 8, 11.5, 2.6, "Y", (0, 0, 75), M["dark_alu"], name="phone")
        plate(70.5, 148, 1, 10.5, 0.4, "Y", (0, -0.5, 75), M["glass"], name="front")
        plate(67, 145, 0.3, 8.8, 0.1, "Y", (0, -0.7, 75), art(screen, 67, 145, glow=0.9, rough=0.1), name="screen")
    return kit.group("phone", b)


def slab(M, w, d, h, x=0, y=0, top=0, mat="coal"):
    material("coal", 0.014, 0.62, bump=0.1, bump_scale=60)
    return box(w, d, h, 2.4, (x, y, top - h), bpy.data.materials[mat], name="slab")


def lightbox(name, M, w=240, h=360):
    """Street poster case, 1:5."""
    def b():
        fr = material("frame", 0.16, 0.3, metal=0.9)
        box(w + 26, 30, h + 30, 3, (0, 0, 46), fr, name="case")
        plate(w, h, 1, 0.5, 0.2, "Y", (0, -15.6, 61 + h / 2), art(name, w, h, glow=1.0, rough=0.12, coat=1), name="poster")
        for x in (-w * .34, w * .34):
            box(16, 16, 50, 1.5, (x, 0, 0), fr, name="leg")
    return kit.group("lightbox", b)


def ribbed(M, y, color=0.16):
    m = material("wall", color, 0.8, bump=0.25, bump_scale=14)
    for i in range(-22, 23):
        box(66, 20, 900, 5, (i * 78, y, 0), m, name="rib")
    box(4000, 10, 900, 0, (0, y + 12, 0), m, name="wall")


# ---------- the shots ----------

def plinth_1(M):
    slab(M, 520, 280, 1000)
    lift(make("slate-34", M), 0, -20, 0, 0)
    floor(material("dark", 0.01, 0.5), z=-1000)
    light((-900, 700, 700), (0, 0, 200), 260, 1000, 1300)
    light((900, 600, 500), (0, 0, 150), 200, 900, 900)
    light((0, -500, 1500), (0, 0, 0), 900, 500, 420)
    camera((0, 0, 215), -17, 5, 3000, lens=85)
    render("plinth-1", WIDE)


def plinth_2(M):
    slab(M, 190, 170, 600)
    lift(phone(M, "screen-plinth-phone"), 0, 0, 0, 0, -9)
    slab(M, 60, 30, 34, 0, 26, 34)
    light((-420, 300, 380), (0, 0, 80), 120, 520, 480)
    light((380, 240, 260), (0, 0, 80), 110, 480, 300)
    light((-60, -300, 640), (0, 0, 0), 300, 200, 60)
    camera((0, 0, 62), 24, 11, 620, lens=85, fstop=5.6, focus=(0, -5, 90))
    render("plinth-2", SQUARE)


def plinth_3(M):
    slab(M, 330, 260, 1000)
    lift(make("hush-over", M), 0, 0, 0, 0)
    light((-420, 330, 330), (0, 0, 110), 120, 620, 1150)
    light((460, 260, 300), (0, 0, 110), 120, 620, 900)
    light((-80, 100, 640), (0, 0, 100), 420, 160, 330)
    light((520, -520, 260), (0, 0, 90), 160, 520, 200)
    camera((0, 0, 80), 40, 10, 1150, lens=100)
    render("plinth-3", SQUARE)


def tern_1(M):
    floor(wet())
    ribbed(M, 420)
    lift(lightbox("tern-poster", M), 0, 0, 0, 0)
    light((-900, 100, 1000), (-420, 420, 0), 200, 200, 900, (0.7, 0.82, 1))
    light((1100, 60, 1000), (560, 420, 0), 200, 200, 800, (0.7, 0.82, 1))
    light((-420, 330, 420), (0, 0, 220), 60, 420, 160, (0.7, 0.82, 1))
    camera((0, 0, 176), 20, 3.2, 1960, lens=62)
    render("tern-1", WIDE)


def tern_2(M):
    floor(material("dark", 0.013, 0.42, bump=0.15, bump_scale=40))
    r = random.Random(4)
    for i, (x, y, a, n) in enumerate([(-34, 62, 21, "ticket-white"), (22, 34, 9, "ticket-red"), (-18, -4, -7, "ticket-white"), (16, -44, 14, "ticket-red")]):
        plate(150, 64, 0.35, 2.5, 0.12, "Z", (x, y, 0.2 + i * 0.75), art(n, 150, 64, "XY", rough=0.55, bump=0.03), rot=(r.uniform(-.25, .25), r.uniform(-.25, .25), a), name="ticket")
    light((-260, 260, 260), (0, 0, 0), 200, 200, 125)
    light((330, 100, 150), (0, 0, 0), 60, 320, 20)
    camera((-4, 6, 0), -16, 42, 640, lens=85, fstop=4, focus=(4, -20, 2))
    render("tern-2", SQUARE)


def tern_3(M):
    floor(wet())
    def sign():
        st = material("post", 0.35, 0.35, metal=1)
        plate(300, 300, 12, 14, 1.5, "Y", (0, 0, 420), art("tern-sign", 300, 300, rough=0.6), name="sign")
        for x in (-95, 95):
            cyl(6, 565, 1, "Z", (x, 18, 0), st, name="post")
    lift(kit.group("sign", sign), 0, 0, 0, 0)
    light((-700, -900, 760), (0, 0, 420), 300, 300, 900)
    light((620, 420, 700), (0, 0, 380), 160, 600, 500, (0.6, 0.78, 1))
    ambient(0.012, (0.35, 0.55, 1))
    camera((0, 0, 400), 27, -8, 1260, lens=85)
    render("tern-3", SQUARE)


def moonless_1(M):
    sodium = (1, 0.42, 0.07)
    floor(material("earth", 0.03, 0.9, bump=0.8, bump_scale=3), 60000)
    post = material("post", 0.18, 0.45, metal=0.6)
    def board():
        box(622, 22, 322, 2, (0, 0, 189), post, name="frame")
        plate(600, 300, 1, 0.5, 0.2, "Y", (0, -11.8, 350), art("moon-board", 600, 300, glow=0.85, rough=0.6), name="face")
        for x in (-210, 210):
            box(16, 16, 200, 1, (x, 4, 0), post, name="leg")
    lift(kit.group("board", board), 60, 0, 0, 0)
    # one streetlight, still on
    def lamp():
        cyl(5, 560, 1, "Z", (0, 0, 0), post, r2=3.2, name="pole")
        box(70, 16, 6, 2, (30, 0, 556), post, name="arm")
        m = material("sodium", (*sodium, 1), 0.5, emit=30)
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*sodium, 1)
        box(34, 11, 3, 1, (46, 0, 552.5), m, name="bulb")
    lift(kit.group("lamp", lamp), -470, 40, 0, 0)
    light((-424, 40, 548), (-424, 40, 0), 40, 14, 420, sodium, 130)
    m = material("star", 1.0, 1.0, emit=3.5)
    r = random.Random(11)
    me = bpy.data.meshes.new("star")
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); bm.to_mesh(me); bm.free()
    me.materials.append(m)
    for _ in range(620):
        o = bpy.data.objects.new("star", me)
        o.location = Vector((r.uniform(-9000, 9000), 14000, r.uniform(400, 8200))) * U
        o.scale = [(4 + 12 * r.random() ** 9) * U] * 3
        bpy.context.collection.objects.link(o)
    ambient(0.0055, (0.5, 0.65, 1))
    light((900, 500, 700), (300, 0, 300), 200, 500, 700, (0.5, 0.65, 1))
    camera((-20, 0, 315), 9, -4.5, 1750, lens=52)
    render("moonless-1", WIDE)


def moonless_2(M):
    slab(M, 420, 270, 1000)
    lift(make("slate-27", M), 0, -20, 0, 0)
    sodium = (1, 0.42, 0.07)
    light((-800, 520, 520), (0, 0, 250), 200, 900, 760)
    light((760, 480, 380), (0, 0, 200), 200, 900, 620, sodium)
    light((0, -500, 1300), (0, 0, 0), 700, 400, 150)
    camera((0, 0, 225), 22, 5, 1900, lens=85)
    render("moonless-2", SQUARE)


def moonless_3(M):
    floor(material("dark", 0.012, 0.36, bump=0.12, bump_scale=30))
    p = phone(M, "screen-moonless-phone")
    p.rotation_euler = (math.radians(-90), 0, math.radians(18))
    p.location = Vector((0, -72, 8.2)) * U
    light((-300, 260, 200), (0, 0, 0), 60, 420, 110)
    light((330, 260, 120), (0, 0, 0), 60, 420, 70, (1, 0.42, 0.07))
    camera((-9, -6, 0), -18, 46, 540, lens=85, fstop=4, focus=(10, 0, 8))
    render("moonless-3", SQUARE)


def bag(name, seed, w=118, d=72, h=177):
    """Paper flour bag: a soft box with creases, artwork wrapped from the front."""
    ob = box(w, d, h, 5, (0, 0, 0), art(name, w, h, "XZ", z0=0.0, rough=0.72, bump=0.09), seg=3, name="bag")
    for m in list(ob.modifiers):
        ob.modifiers.remove(m)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for _ in range(5):
        long = [e for e in bm.edges if e.calc_length() > 5.2 * U]
        if not long:
            break
        bmesh.ops.subdivide_edges(bm, edges=long, cuts=1, use_grid_fill=True)
    r = random.Random(seed)
    from mathutils import noise
    off = Vector((r.uniform(0, 90), r.uniform(0, 90), r.uniform(0, 90)))
    for v in bm.verts:
        x, y, z = (v.co / U)
        t = z / h
        k = math.sin(math.pi * min(1, max(0, t))) ** 0.6
        bx = 1 - (2 * x / w) ** 2
        by = 1 - (2 * y / d) ** 2
        n = noise.noise(Vector((x * .022, y * .022, z * .017)) + off)
        c = abs(noise.noise(Vector((x * .030, y * .02, z * .034)) + off * 2))   # creases
        out = 4.6 * k + 1.1 * n - 0.75 * max(0, .10 - c) / .10
        v.co.y += math.copysign(max(0, bx) ** .5 * out, y) * U if abs(y) > d * .3 else 0
        v.co.x += math.copysign(max(0, by) ** .5 * out * .7, x) * U if abs(x) > w * .3 else 0
        if t > .97:
            v.co.z += (1.6 * n - 1.4 * abs(noise.noise(Vector((x * .07, y * .07, 3)) + off))) * U
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    # the folded-over top
    flap = plate(w * .93, 25, 1.6, 1.5, 0.6, "Z", (0, -4, h + .4), ob.data.materials[0], name="flap")
    flap.data.materials.clear()
    flap.data.materials.append(ob.data.materials[0])
    root = bpy.data.objects.new("bag", None)
    bpy.context.collection.objects.link(root)
    for o in (ob, flap):
        o.parent = root
    return root


def grist_light():
    light((-520, -420, 560), (0, 0, 90), 260, 260, 760)
    light((620, -300, 300), (0, 0, 90), 200, 300, 130)
    for o in (light((560, 420, 420), (0, 0, 90), 90, 560, 420), light((-520, 520, 420), (0, 0, 90), 90, 560, 330)):
        o.visible_glossy = False


def grist_1(M):
    floor(material("dark", 0.012, 0.3, bump=0.05, bump_scale=30))
    lift(bag("bag-cake", 5), -152, 26, 0, 13)
    lift(bag("bag-bread", 2), 0, -22, 0, -4)
    lift(bag("bag-pizza", 9), 150, 20, 0, -17)
    grist_light()
    camera((0, 0, 84), -6, 7, 1300, lens=85)
    render("grist-1", WIDE)


def grist_2(M):
    floor(material("dark", 0.012, 0.3, bump=0.05, bump_scale=30))
    lift(bag("bag-bread", 2), 0, 0, 0, 0)
    lift(bag("bag-pizza", 9), 150, 120, 0, -12)
    grist_light()
    camera((8, -36, 112), -34, 9, 400, lens=85, fstop=4, focus=(-12, -40, 110))
    render("grist-2", SQUARE)


def grist_3(M):
    floor(wet())
    ribbed(M, 330)
    lift(lightbox("grist-poster", M), 0, 0, 0, 0)
    light((-700, 60, 1000), (-300, 330, 0), 200, 200, 800, (0.7, 0.82, 1))
    light((420, 260, 420), (0, 0, 220), 60, 420, 150, (0.7, 0.82, 1))
    camera((0, 0, 176), -24, 3, 1320, lens=78)
    render("grist-3", SQUARE)


def studio(M):
    blue = (0.013, 0.047, 1.0)
    floor(material("desk", 0.012, 0.34, bump=0.08, bump_scale=30))
    lift(make("slate-27", M), 0, 60, 0, 0)
    lift(make("row-84", M), -30, -190, 0, 3)
    lift(make("hush-over", M), 440, -20, 0, -24)
    light((-1000, 500, 620), (0, 0, 120), 220, 900, 620)
    light((1000, 420, 520), (200, 0, 120), 220, 900, 1100, (0.25, 0.4, 1)).visible_glossy = False
    light((760, 420, 420), (440, 0, 100), 160, 500, 3000).visible_glossy = False
    light((200, -500, 1300), (100, -100, 0), 900, 400, 1500)
    camera((90, -40, 214), -14, 9, 2850, lens=85, shift=(0.0, 0.0))
    render("studio", WIDE)


SHOTS = {f.__name__.replace("_", "-"): f for f in (plinth_1, plinth_2, plinth_3, tern_1, tern_2, tern_3, moonless_1, moonless_2, moonless_3, grist_1, grist_2, grist_3, studio)}
SCREEN = {"plinth-1": ("c", "screen-plinth-wide"), "moonless-2": ("b", "screen-moonless-wide"), "studio": ("b", "screen-studio")}
for n in NAMES:
    try:
        reset()
        if n in SCREEN:
            slot, src = SCREEN[n]
            import shutil
            shutil.copy(os.path.join(ART, src + ".png"), os.path.join(kit.SCREENS, slot + ".png"))
        SHOTS[n](mats())
    except Exception:
        import traceback
        print("FAIL", n)
        traceback.print_exc()
