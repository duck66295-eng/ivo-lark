"""The twelve products. Each builder stands its product on z = 0, facing -Y, at real size in millimetres."""
import bpy, math
from mathutils import Vector
import kit
from kit import *


# ---------- Monitors ----------

def monitor(M, w, h, body, stand, screen, bend=None, foot=(230, 190), lift=130, chin=9, bezel=6, neck=22, t=16):
    z = lift
    H = h + bezel + chin
    W = w + 2 * bezel
    cz = z + H / 2
    # shell, glass, picture
    plate(W, H, t, 5, 1.6, "Y", (0, 0, cz), M[body], bend=bend, name="shell")
    plate(W - 3, H - 3, 1.2, 4, 0.4, "Y", (0, -0.7, cz), M["glass"], bend=bend, name="glass")
    pic = material("screen_" + screen, 0.0, 0.25, emit=1.0, image=f"//../screens/{screen}.png" if False else f"{kit.SCREENS}/{screen}.png")
    picture(w, h, (0, -0.95, z + chin + h / 2), pic, bend)
    # back housing and stand
    plate(W * 0.42, H * 0.52, 26, 14, 6, "Y", (0, t - 3 + (0), cz), M[body], name="housing")
    fw, fd = foot
    plate(fw, fd, 7, 9, 1.6, "Z", (0, 42, 0), M[stand], name="foot")
    cyl(neck, cz - 5, 1.2, "Z", (0, 78, 5), M[stand], name="neck")
    cyl(neck * 0.72, 48, 1.2, "Y", (0, 32, cz), M[stand], name="hinge")
    cyl(neck + 5, 5, 1.2, "Z", (0, 78, 6), M[stand], name="collar")
    # power light on the chin
    box(9, 1, 1.1, 0.3, (0, -1.0, z + 2.6), M["led"], seg=2)


def picture(w, h, loc, mat, bend=None):
    nx = 64
    verts, faces, uvs = [], [], []
    for i in range(nx + 1):
        x = -w / 2 + w * i / nx
        y = -(bend - math.sqrt(bend * bend - x * x)) if bend else 0
        verts += [(x * U, y * U, -h / 2 * U), (x * U, y * U, h / 2 * U)]
    for i in range(nx):
        faces.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    me = bpy.data.meshes.new("picture")
    me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new()
    for p in me.polygons:
        for li in p.loop_indices:
            v = me.loops[li].vertex_index
            uv.data[li].uv = ((v // 2) / nx, v % 2)
    me.materials.append(mat)
    ob = bpy.data.objects.new("picture", me)
    ob.location = Vector(loc) * U
    bpy.context.collection.objects.link(ob)
    return ob


def slate24(M):
    monitor(M, 527, 296, "white", "white", "a", foot=(210, 180), lift=118, chin=10, bezel=7)


def slate27(M):
    monitor(M, 597, 336, "dark_alu", "dark_alu", "b", foot=(240, 200), lift=132)


def slate34(M):
    monitor(M, 797, 334, "black", "black", "c", bend=1500, foot=(300, 220), lift=132, neck=25)


# ---------- Keyboards ----------

P = 19.05
R61 = [
    ["Esc", *"1234567890-=", ("Back", 2)],
    [("Tab", 1.5), *"QWERTYUIOP[]", ("\\", 1.5)],
    [("Caps", 1.75), *"ASDFGHJKL;'", ("Enter", 2.25)],
    [("Shift", 2.25), *"ZXCVBNM,./", ("Shift", 2.75)],
    [("Ctrl", 1.25), ("Opt", 1.25), ("Cmd", 1.25), ("", 6.25), ("Cmd", 1.25), ("Opt", 1.25), ("Fn", 1.25), ("Ctrl", 1.25)],
]
F = ["F%d" % i for i in range(1, 13)]
R84 = [
    ["Esc", *F, "Prt", "Ins", "Del"],
    ["`", *"1234567890-=", ("Back", 2), "Home"],
    [("Tab", 1.5), *"QWERTYUIOP[]", ("\\", 1.5), "PgUp"],
    [("Caps", 1.75), *"ASDFGHJKL;'", ("Enter", 2.25), "PgDn"],
    [("Shift", 2.25), *"ZXCVBNM,./", ("Shift", 1.75), "\u2191", "End"],
    [("Ctrl", 1.25), ("Opt", 1.25), ("Cmd", 1.25), ("", 6.25), "Cmd", "Fn", "Ctrl", "\u2190", "\u2193", "\u2192"],
]
G = None
R104 = [
    ["Esc", (G, 1), *F[:4], (G, .5), *F[4:8], (G, .5), *F[8:], (G, .25), "Prt", "Scr", "Brk"],
    ["`", *"1234567890-=", ("Back", 2), (G, .25), "Ins", "Home", "PgUp", (G, .25), "Num", "/", "*", "-"],
    [("Tab", 1.5), *"QWERTYUIOP[]", ("\\", 1.5), (G, .25), "Del", "End", "PgDn", (G, .25), "7", "8", "9", ("+", 1, 2)],
    [("Caps", 1.75), *"ASDFGHJKL;'", ("Enter", 2.25), (G, 3.5), "4", "5", "6"],
    [("Shift", 2.25), *"ZXCVBNM,./", ("Shift", 2.75), (G, 1.25), "\u2191", (G, 1.25), "1", "2", "3", ("Ent", 1, 2)],
    [("Ctrl", 1.25), ("Opt", 1.25), ("Cmd", 1.25), ("", 6.25), ("Cmd", 1.25), ("Opt", 1.25), ("Fn", 1.25), ("Ctrl", 1.25), (G, .25), "\u2190", "\u2193", "\u2192", (G, .25), ("0", 2), "."],
]


def keycap_mesh(w, d, h, mat, cache={}):
    key = (round(w, 2), round(d, 2), h, mat.name)
    if key in cache:
        return cache[key]
    # skin from a rounded skirt up to a smaller, gently softened top
    rings = []
    bw, bd = w * P - 0.9, d * P - 0.9
    for inset, z, rc in ((0, 0, 1.2), (0, 1, 1.2), (1.5, h - 1.6, 2.4), (1.9, h - 0.7, 2.6), (2.5, h - 0.2, 2.6), (3.3, h, 2.4)):
        rings.append([(x, y - (0.35 * inset if False else 0), z) for x, y in outline(bw - 2 * inset, bd - 2 * inset * 0.92, rc, n=6)])
    bm = bmesh.new()
    loops = [[bm.verts.new(Vector(p) * U) for p in r] for r in rings]
    n = len(loops[0])
    for a, b in zip(loops, loops[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(loops[-1])
    ob = finish("cap", bm, mat)
    ob.hide_render = True
    ob["cutter"] = True
    cache[key] = ob
    return ob


def keyboard(M, rows, body, cap, accent, ink, accent_ink, accents, w, d, front=18, back=30, cap_h=8.2, gap_after_first=0.0, rc=9, legend=3.6):
    """A tilted deck: front edge front mm tall, back edge back mm tall."""
    tilt = math.degrees(math.atan2(back - front, d))
    deck = bpy.data.objects.new("deck", None)
    bpy.context.collection.objects.link(deck)
    before = set(bpy.data.objects)
    t = front
    shell = plate(w, d, t, rc, 2.2, "Z", (0, d / 2, 0), M[body], name="case")
    well_w = max(sum((k[1] if isinstance(k, tuple) else 1) for k in r) for r in rows) * P
    well_d = (len(rows) + gap_after_first) * P
    well = plate(well_w + 2.4, well_d + 2.4, 30, 2.5, 0.2, "Z", (0, d / 2, t - 5.5), None, name="well")
    cut(shell, well)
    plate(well_w + 2.2, well_d + 2.2, 0.6, 2.4, 0.1, "Z", (0, d / 2, t - 5.6), M["void"], name="floor")
    y = d / 2 + well_d / 2
    for ri, row in enumerate(rows):
        x = -well_w / 2
        for k in row:
            label, kw, kd = (k + (1,))[:3] if isinstance(k, tuple) else (k, 1, 1)
            if label is not None:
                hot = (ri, label) in accents or label in accents
                src = keycap_mesh(kw, kd, cap_h, M[accent if hot else cap])
                o = bpy.data.objects.new("key", src.data)
                bpy.context.collection.objects.link(o)
                ky = y - kd * P / 2
                o.location = Vector((x + kw * P / 2, ky, t - 4.2)) * U
                if label:
                    small = len(label) > 1
                    turn = {"\u2190": 90, "\u2192": -90, "\u2193": 180}.get(label, 0)
                    text("\u2191" if turn else label, legend * (0.72 if small else 1.25), (x + kw * P / 2, ky, t - 4.2 + cap_h + 0.04), M[accent_ink if hot else ink], rot=(0, 0, turn))
            else:
                box(kw * P - 0.1, P + 0.2, 5.5, 0, (x + kw * P / 2, y - P / 2, t - 5.5), M[body], name="blank")
            x += kw * P
        if ri == 0 and well_w / 2 - x > 1:
            box(well_w / 2 - x + 1, P + 0.2, 5.5, 0, ((well_w / 2 + x + 1) / 2, y - P / 2, t - 5.5), M[body], name="blank")
        if ri == 0 and gap_after_first:
            box(well_w + 2, gap_after_first * P - 0.3, 5.5, 0, (0, y - P * (1 + gap_after_first / 2), t - 5.5), M[body], name="blank")
        y -= P * (1 + (gap_after_first if ri == 0 else 0))
    for ob in set(bpy.data.objects) - before:
        if ob.parent is None:
            ob.parent = deck
    deck.rotation_euler = (math.radians(tilt), 0, 0)
    # feet: front pads and a rear bar that carries the tilt
    for sx in (-1, 1):
        cyl(5, 3, 0.4, "Z", (sx * (w / 2 - 22), 14, -1.2), M["rubber"])
    wedge = box(w - 60, 10, back - front - 1, 1.5, (0, d - 22, 0), M["rubber"])
    deck.location.z = 0.8 * U


def row61(M):
    keyboard(M, R61, "white", "white", "mid", "ink_dark", "ink_light", {"Esc", "Enter"}, 304, 112, 17, 29)


def row84(M):
    keyboard(M, R84, "dark_alu", "soft", "white", "ink_light", "ink_dark", {"Esc"}, 322, 134, 17, 30)


def row104(M):
    acc = {"Esc", "Back", "Tab", "Caps", "Enter", "Shift", "Ctrl", "Opt", "Cmd", "Fn", "Prt", "Scr", "Brk", "Ins", "Home", "PgUp", "Del", "End", "PgDn", "Num", "/n", "Ent", "+", "*", "\u2190", "\u2191", "\u2192", "\u2193"}
    keyboard(M, R104, "alu", "white", "pale", "ink_dark", "ink_dark", acc, 444, 142, 17, 30, gap_after_first=0.25)


# ---------- Headphones ----------

def arc(r, a0, a1, n=64, sx=1.0, cz=0, y=0):
    return [(sx * r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y, cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def band_path(half, top, spring, n=96, e=2.35):
    """Superellipse arch from (-half, spring) over the top and down again."""
    pts = []
    for i in range(n + 1):
        t = math.pi * (1 - i / n)
        c, s = math.cos(t), math.sin(t)
        pts.append((half * math.copysign(abs(c) ** (2 / e), c), 0, spring + (top - spring) * abs(s) ** (2 / e)))
    return pts


def over_ear(M):
    """Closed over-ear pair standing on its cups."""
    a, b = 37, 46            # half width (front to back) and half height of a cup
    cz = b + 0.5
    inner = 60               # half the gap between the cushions' faces
    lean = 5
    for s in (-1, 1):
        def cup(s=s):
            ax = "X" if s > 0 else "-X"
            # shell: heights run outwards from the head
            loft([(a - 3, b - 3, 0, 2.3), (a, b, 2.5, 2.3), (a, b, 15, 2.3), (a - 1.2, b - 1.2, 19, 2.3), (a - 4, b - 4, 21.6, 2.3), (a - 5, b - 5, 21.9, 2.3)], ax, (s * 22, 0, 0), M["soft"], name="cup")
            loft([(a - 5.6, b - 5.6, 21.0, 2.3), (a - 5.6, b - 5.6, 22.4, 2.3), (a - 6.4, b - 6.4, 23.0, 2.3), (0.5, 0.5, 23.6, 2.3)], ax, (s * 22, 0, 0), M["dark_alu"], name="cap")
            # cushion: a closed loop of rings
            ring = []
            for i in range(24):
                t = 2 * math.pi * i / 24
                ring.append((a - 9 + 10.5 * math.cos(t), b - 9 + 10.5 * math.cos(t), 11 + 11 * math.sin(t), 2.3))
            loft(ring, ax, (0, 0, 0), M["leather"], closed=True, name="cushion")
            loft([(a - 12, b - 12, 14, 2.3), (a - 12, b - 12, 15, 2.3)], ax, (0, 0, 0), M["mesh"], name="grille")
        g = group("cup%d" % s, cup)
        g.location = Vector((s * inner, 0, cz)) * U
        g.rotation_euler = (0, math.radians(-s * lean), 0)
        # yoke: a flat fork round the cup, front to back
        yk = []
        for i in range(49):
            t = math.pi * i / 48
            yk.append(((inner + 33) * s, (a + 4.5) * math.cos(t), cz + 4 + (b + 6) * math.sin(t) ** 0.9))
        sweep(yk, 9, 3, 1.2, M["dark_alu"], side=Vector((1, 0, 0)), name="yoke")
        for f in (-1, 1):
            cyl(5.5, 4.5, 0.8, "Y", ((inner + 33) * s, f * (a + 4.2) - 2.2, cz + 4), M["steel"], name="pivot")
        # slider
        top = cz + b + 8
        cyl(6, 12, 1, "Z", ((inner + 33) * s, 0, top - 4), M["dark_alu"], name="collar")
        sweep([((inner + 33) * s, 0, top), ((inner + 32.6) * s, 0, top + 14), ((inner + 31.6) * s, 0, top + 30), ((inner + 29.8) * s, 0, top + 46)], 11, 2.2, 1, M["steel"], name="slider")
    spring = cz + b + 34
    outer = band_path(inner + 31, 196, spring)
    sweep(outer, 27, 5, 2.2, M["soft"], name="band")
    pad = band_path(inner + 24.5, 188.5, spring + 14)
    sweep(pad[8:-8], 25, 10, 4.6, M["leather"], name="pad")


def on_ear(M):
    """Light on-ear pair with round cups and a bare steel band."""
    r = 32
    cz = r + 1
    inner = 60
    for s in (-1, 1):
        ax = "X" if s > 0 else "-X"
        def cup(s=s, ax=ax):
            lathe([(0, 0), (r - 4, 0), (r - 1.2, 0.8), (r, 3), (r, 9), (r - 1, 11.4), (r - 3.4, 12.6), (r - 9, 12.8), (r - 9.6, 12.2), (r - 10, 11.2), (0, 10.8)], ax, (s * 13, 0, 0), M["white"], name="cup")
            prof = [(r - 11 + 9.5 * math.cos(2 * math.pi * i / 32), 7 + 7 * math.sin(2 * math.pi * i / 32)) for i in range(33)]
            lathe(prof, ax, (0, 0, 0), M["cloth"], name="cushion")
            cyl(r - 13, 2, 0.5, ax, (s * 8, 0, 0), M["cloth"], name="grille")
        g = group("cup%d" % s, cup)
        g.location = Vector((s * inner, 0, cz)) * U
        g.rotation_euler = (0, math.radians(-s * 4), 0)
        x = (inner + 21.5) * s
        cyl(7, 7, 1.2, ax, ((inner + 22) * s, 0, cz), M["steel"], name="hub")
        sweep([((inner + 27) * s, 0, cz - 2), ((inner + 27.3) * s, 0, cz + 20), ((inner + 27) * s, 0, cz + 50), ((inner + 26) * s, 0, cz + 74)], 12, 2.4, 1.1, M["white"], name="arm")
    path = band_path(inner + 25, 176, cz + 48)
    sweep(path, 15, 1.6, 0.7, M["steel"], name="band")
    pad = band_path(inner + 21, 172.6, cz + 62)
    sweep(pad[26:-26], 22, 7, 3.3, M["cloth"], name="pad")


def bud(M, s):
    """One earbud lying on its back: body, stem, tip."""
    def b():
        pebble(9.2, 8.4, 15, 2.2, 2.2, 0.5, "Z", (0, 0, 0), M["soft"], name="body")
        sweep([(0, -2, 8), (0, -10, 7.6), (0, -20, 7), (0, -29, 6.6)], 7.4, 7.4, 3.65, M["soft"], side=Vector((1, 0, 0)), name="stem")
        cyl(2.6, 1.2, 0.3, "Y", (0, -30.2, 6.6), M["steel"], name="contact")
        lathe([(3.1, 0), (3.1, 3), (6.2, 3.4), (6.5, 5), (5.6, 8.4), (3.6, 10.2), (2.4, 10.4), (2.2, 9.2), (0, 9)], "Z", (s * 4.2, 1.8, 11), M["pale"], rot=(8, s * 38, 0), name="tip")
        cyl(1.1, 0.4, 0.1, "Z", (0, -22, 10.6), M["steel"], name="mic")
    return group("bud", b)


def in_ear(M):
    """Pebble case, closed, with both buds out in front."""
    def case():
        pebble(32, 14.5, 46, 2.7, 2.5, 0.5, "Z", (0, 0, 0), M["black"], lo=0.0, hi=0.665, name="case")
        pebble(31.55, 14.05, 46, 2.7, 2.5, 0.5, "Z", (0, 0, 0), M["void"], lo=0.62, hi=0.70, name="seam")
        pebble(32, 14.5, 46, 2.7, 2.5, 0.5, "Z", (0, 0, 0), M["black"], lo=0.685, hi=1.0, name="lid")
        cyl(1.1, 1, 0.3, "Y", (0, -14.7, 15), M["led"], name="light")
    c = group("case", case)
    c.location = Vector((0, 20, 0)) * U
    c.scale = (1, 1, 1)
    for s, x, y, turn in ((-1, -17, -14, 24), (1, 17, -17, -30)):
        g = bud(M, s)
        g.location = Vector((x, y, 0)) * U
        g.rotation_euler = (0, 0, math.radians(turn))


# ---------- Accessories ----------

def mouse(M):
    """Low symmetrical mouse, 62 x 112 x 38."""
    a, b, top = 31, 56, 37
    n, m = 144, 48
    def hump(y):               # y from -1 front to 1 back
        return 0.66 + 0.34 * math.exp(-((y - 0.28) / 0.62) ** 2)
    bm = bmesh.new()
    loops = []
    for j in range(m + 1):
        q = j / m
        s = 1 - q
        ring = []
        for i in range(n):
            t = 2 * math.pi * i / n
            c, k = math.cos(t), math.sin(t)
            e = 2.75
            ux = math.copysign(abs(c) ** (2 / e), c)
            uy = math.copysign(abs(k) ** (2 / e), k)
            waist = 1 - 0.055 * math.exp(-((uy - 0.05) / 0.45) ** 2)
            S = math.sin(s * math.pi / 2)
            x, y = a * waist * ux * S, b * uy * S
            z = 6 + (top * hump(uy * S) - 6) * (max(0.0, 1 - S ** 3.0)) ** (1 / 2.1)
            ring.append(bm.verts.new(Vector((x, y, z)) * U))
        if j == m:
            for v in ring[1:]:
                bm.verts.remove(v)
            loops.append([ring[0]])
        else:
            loops.append(ring)
    for A, B in zip(loops, loops[1:]):
        for i in range(n):
            j = (i + 1) % n
            if len(B) == 1:
                bm.faces.new((A[i], A[j], B[0]))
            else:
                bm.faces.new((A[i], A[j], B[j], B[i]))
    # skirt and base
    low = [bm.verts.new(Vector((v.co.x * 0.985, v.co.y * 0.99, 1.2 * U))) for v in loops[0]]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((low[i], low[j], loops[0][j], loops[0][i]))
    bm.faces.new(low)
    shell = finish("shell", bm, M["pale"], weighted=False)
    slot = plate(9, 30, 40, 4.4, 0.3, "Z", (0, -28, 14), None, name="slot")
    split = box(0.9, 60, 40, 0, (0, -46, 12), None, name="split")
    cut(shell, slot, weighted=False)
    cut(shell, split, weighted=False)
    plate(8.6, 29.6, 1, 4.2, 0.2, "Z", (0, -28, 17), M["void"], name="slotfloor")
    cyl(11.5, 6, 1.6, "X", (-3, -28, 19.6), M["rubber"], name="wheel")
    for i in range(36):
        t = 2 * math.pi * i / 36
        box(4.6, 0.8, 0.5, 0, (0, -28 + 11.3 * math.cos(t), 19.6 + 11.3 * math.sin(t)), M["mid"], rot=(math.degrees(t) - 90, 0, 0))


def dock(M):
    """Twelve-in-one block, 148 x 68 x 32."""
    w, d, h = 148, 68, 32
    body = plate(w, d, h - 2, 8, 1.8, "Z", (0, 0, 2), M["alu"], name="body")
    plate(w - 8, d - 8, 2.4, 6, 0.4, "Z", (0, 0, 0), M["rubber"], name="base")
    f = -d / 2
    ports = []
    def port(x, pw, ph, r, inner=True):
        c = plate(pw, ph, 14, r, 0.1, "Y", (x, f - 4, 16.5), None, name="port")
        cut(body, c)
        plate(pw - 0.1, ph - 0.1, 1, max(r - 0.1, 0.1), 0.05, "Y", (x, f + 8, 16.5), M["void"], name="portback")
        ports.append(x)
    port(-58, 9.2, 3.4, 1.65)
    port(-42, 9.2, 3.4, 1.65)
    for x in (-58, -42):
        plate(6.4, 0.9, 6, 0.3, 0.1, "Y", (x, f + 1.4, 16.5), M["mid"], name="tongue")
    port(-20, 13.4, 5.8, 0.5)
    port(0, 13.4, 5.8, 0.5)
    for x in (-20, 0):
        plate(11.6, 2, 7, 0.2, 0.1, "Y", (x, f + 1.2, 17.6), M["white"], name="tongue")
    port(27, 25, 2.9, 0.5)
    c = cyl(1.9, 14, 0.1, "Y", (49, f - 4, 16.5), None, name="jack")
    cut(body, c)
    cyl(1.8, 1, 0.1, "Y", (49, f + 8, 16.5), M["void"])
    cyl(3.1, 0.5, 0.2, "Y", (49, f - 0.15, 16.5), M["steel"], name="jackring")
    c2 = cyl(1.95, 14, 0.1, "Y", (49, f - 4, 16.5), None, name="jack2")
    cut(bpy.data.objects["jackring"], c2)
    cyl(1.3, 0.8, 0.2, "Y", (63, f - 0.3, 16.5), M["led"], name="light")


def webcam(M):
    """Pill body on a weighted foot, 96 wide."""
    cz = 74
    r = 17
    # body: a horizontal capsule
    prof = [(0, -48)] + [(r * math.sin(t), -48 + r * (1 - math.cos(t)) ) for t in [math.pi / 2 * i / 20 for i in range(1, 21)]]
    prof += [(r * math.cos(t), 48 - r + r * math.sin(t)) for t in [math.pi / 2 * i / 20 for i in range(0, 20)]] + [(0, 48)]
    lathe(prof, "X", (0, 0, cz), M["soft"], name="body")
    lathe([(13.4, 14), (13.4, 1.6), (13.1, 0.9), (12.4, 0.6), (11.8, 0.7), (11.6, 1.2), (11.6, 3)], "Y", (0, -r - 1.8, cz), M["steel"], name="bezel")
    cyl(11.7, 2, 0.5, "Y", (0, -r - 0.2, cz), M["glass"], name="glass")
    lathe([(0, -1.3), (2.6, -0.9), (4.6, 0), (4.6, 0.4)], "Y", (0, -r - 0.2, cz), M["glass"], name="lens")
    lathe([(4.7, -0.06), (5.5, -0.06)], "Y", (0, -r - 0.3, cz), M["mid"], name="iris")
    cyl(1.1, 0.8, 0.2, "Y", (24, -r - 0.1, cz), M["led"], name="light")
    for i in range(5):
        cyl(0.7, 1, 0.1, "Y", (-22 - i * 2.6, -r + 0.05 + 0.0, cz), M["void"])
    # neck and foot
    cyl(4.2, cz - r - 4, 0.6, "Z", (0, 0, 7), M["dark_alu"], name="neck")
    cyl(8, 7, 1.5, "Z", (0, 0, cz - r - 4.5), M["soft"], name="ball")
    cyl(29, 9, 2.2, "Z", (0, 0, 0), M["soft"], name="foot")


PRODUCTS = {
    "slate-24": slate24, "slate-27": slate27, "slate-34": slate34,
    "row-61": row61, "row-84": row84, "row-104": row104,
    "hush-over": over_ear, "hush-on": on_ear, "hush-in": in_ear,
    "pebble": mouse, "relay": dock, "sight": webcam,
}
