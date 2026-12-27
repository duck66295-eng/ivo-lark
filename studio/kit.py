"""Modelling helpers. All sizes are millimetres; one Blender unit is 100 mm."""
import bpy, bmesh, math
from mathutils import Vector, Matrix

U = 0.01
FONT = None


def material(name, color, rough=0.5, metal=0.0, coat=0.0, bump=0.0, bump_scale=400, emit=0.0, spec=0.5, image=None):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    c = (color, color, color, 1) if not isinstance(color, tuple) else color
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.05
    if emit:
        b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
        b.inputs["Emission Strength"].default_value = emit
    if image:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(image, check_existing=True)
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
    if bump:
        co = nt.nodes.new("ShaderNodeTexCoord")
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = bump_scale
        n.inputs["Detail"].default_value = 3
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.003
        nt.links.new(co.outputs["Object"], n.inputs["Vector"])
        nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def mats():
    M = {}
    M["black"] = material("black", 0.012, 0.42, bump=0.05, bump_scale=900)
    M["soft"] = material("soft", 0.016, 0.62, bump=0.12, bump_scale=700)
    M["white"] = material("white", 0.78, 0.36)
    M["pale"] = material("pale", 0.58, 0.45)
    M["mid"] = material("mid", 0.20, 0.48)
    M["alu"] = material("alu", 0.72, 0.30, metal=1, bump=0.03, bump_scale=1200)
    M["dark_alu"] = material("dark_alu", 0.075, 0.34, metal=1, bump=0.03, bump_scale=1200)
    M["steel"] = material("steel", 0.78, 0.16, metal=1)
    M["glass"] = material("glass", 0.004, 0.06, coat=1.0)
    M["void"] = material("void", 0.002, 0.8, spec=0.1)
    M["rubber"] = material("rubber", 0.02, 0.8)
    M["leather"] = material("leather", 0.017, 0.5, bump=0.5, bump_scale=130)
    M["cloth"] = material("cloth", 0.33, 0.95, bump=0.9, bump_scale=160)
    M["mesh"] = material("mesh", 0.03, 0.9, bump=1.0, bump_scale=190)
    M["led"] = material("led", 1.0, 0.5, emit=6)
    M["ink_light"] = material("ink_light", 0.75, 0.6)
    M["ink_dark"] = material("ink_dark", 0.02, 0.6)
    M["plinth"] = material("plinth", 0.52, 0.85, bump=0.10, bump_scale=60)
    return M


def finish(name, bm, mat, smooth=True, loc=(0, 0, 0), rot=None, weighted=True):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.location = Vector(loc) * U
    if rot:
        ob.rotation_euler = [math.radians(a) for a in rot]
    if mat:
        me.materials.append(mat)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        if weighted:
            w = ob.modifiers.new("wn", "WEIGHTED_NORMAL")
            w.weight = 100
    return ob


def box(w, d, h, r=2, loc=(0, 0, 0), mat=None, seg=5, rot=None, name="box"):
    """Rounded box centred on loc in x and y, sitting on loc z."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(w * U, d * U, h * U), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, h * U / 2), verts=bm.verts)
    if r:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r * U, segments=seg, profile=0.5, affect="EDGES", clamp_overlap=True)
    return finish(name, bm, mat, loc=loc, rot=rot)


def outline(w, h, rc, n=12, nx=1):
    """Rounded rectangle as 2D points. nx splits the long edges so they can be bent."""
    pts = []
    for cx, cy, a0 in ((w / 2 - rc, h / 2 - rc, 0), (-w / 2 + rc, h / 2 - rc, 90), (-w / 2 + rc, -h / 2 + rc, 180), (w / 2 - rc, -h / 2 + rc, 270)):
        arc = [(cx + rc * math.cos(math.radians(a0 + 90 * i / n)), cy + rc * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
        if nx > 1 and a0 in (90, 270):
            x0, y0 = pts[-1]
            x1 = arc[0][0]
            pts += [(x0 + (x1 - x0) * i / nx, y0) for i in range(1, nx)]
        pts += arc
    return pts


def plate(w, h, t, rc, re=1.0, axis="Z", loc=(0, 0, 0), mat=None, rot=None, seg=4, bend=None, name="plate"):
    """Flat slab with rounded corners and softened edges.
    axis Z lies flat with thickness upwards from loc. axis Y stands up, front face at loc y, thickness going back."""
    steps = [(re * (1 - math.sin(a)), re * (1 - math.cos(a))) for a in [math.pi / 2 * i / seg for i in range(seg + 1)]]
    # (inset, depth) from the front edge round to the side
    rings = [(i, d) for i, d in steps] + [(i, t - d) for i, d in reversed(steps)]
    bm = bmesh.new()
    loops = []
    nx = 64 if bend else 1
    for inset, depth in rings:
        pts = outline(w - 2 * inset, h - 2 * inset, max(rc - inset, 0.05), nx=nx)
        ring = []
        for x, y in pts:
            if axis == "Z":
                co = Vector((x, y, depth))
            else:
                yy = depth
                if bend:
                    yy -= bend - math.sqrt(bend * bend - x * x)
                co = Vector((x, yy, y))
            ring.append(bm.verts.new(co * U))
        loops.append(ring)
    n = len(loops[0])
    for a, b in zip(loops, loops[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if bend:
        # caps as strips so they follow the curve
        for ring in (loops[0], loops[-1]):
            cap_strip(bm, ring)
    else:
        bm.faces.new(loops[0])
        bm.faces.new(loops[-1])
    return finish(name, bm, mat, loc=loc, rot=rot)


def cap_strip(bm, ring):
    n = len(ring)
    top = sorted(ring, key=lambda v: (round(v.co.x, 6), v.co.z))
    # pair points by mirrored z
    mid = sum(v.co.z for v in ring) / n
    upper = sorted([v for v in ring if v.co.z >= mid], key=lambda v: v.co.x)
    lower = sorted([v for v in ring if v.co.z < mid], key=lambda v: v.co.x)
    m = min(len(upper), len(lower))
    for i in range(m - 1):
        try:
            bm.faces.new((upper[i], upper[i + 1], lower[i + 1], lower[i]))
        except ValueError:
            pass


def cyl(r, h, re=1.0, axis="Z", loc=(0, 0, 0), mat=None, rot=None, r2=None, seg=4, name="cyl"):
    r2 = r if r2 is None else r2
    arc = [math.pi / 2 * i / seg for i in range(seg + 1)]
    prof = [(0, 0)] + [(r - re * (1 - math.sin(a)), re * (1 - math.cos(a))) for a in arc]
    prof += [(r2 - re * (1 - math.cos(a)), h - re * (1 - math.sin(a))) for a in arc] + [(0, h)]
    return lathe(prof, axis, loc, mat, rot, name=name)


def lathe(profile, axis="Z", loc=(0, 0, 0), mat=None, rot=None, n=128, sx=1, sy=1, name="lathe"):
    """Spin (radius, height) points. axis is the direction height runs."""
    bm = bmesh.new()
    loops = []
    for r, z in profile:
        if r <= 1e-6:
            loops.append([bm.verts.new(orient(0, 0, z, axis) * U)])
        else:
            loops.append([bm.verts.new(orient(r * sx * math.cos(2 * math.pi * i / n), r * sy * math.sin(2 * math.pi * i / n), z, axis) * U) for i in range(n)])
    for a, b in zip(loops, loops[1:]):
        for i in range(n):
            j = (i + 1) % n
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1:
                bm.faces.new((a[i], a[j], b[0]))
            else:
                bm.faces.new((a[i], a[j], b[j], b[i]))
    return finish(name, bm, mat, loc=loc, rot=rot)


def orient(x, y, z, axis):
    return {"Z": Vector((x, y, z)), "Y": Vector((x, z, y)), "X": Vector((z, x, y)), "-Y": Vector((x, -z, y)), "-X": Vector((-z, x, y))}[axis]


def loft(rings, axis="Z", loc=(0, 0, 0), mat=None, rot=None, n=128, closed=False, name="loft"):
    """Skin through superellipse rings: (a, b, height, exponent). closed joins last to first (cushions)."""
    bm = bmesh.new()
    loops = []
    for a, b, z, e in rings:
        ring = []
        for i in range(n):
            t = 2 * math.pi * i / n
            c, s = math.cos(t), math.sin(t)
            x = a * math.copysign(abs(c) ** (2 / e), c)
            y = b * math.copysign(abs(s) ** (2 / e), s)
            ring.append(bm.verts.new(orient(x, y, z, axis) * U))
        loops.append(ring)
    pairs = list(zip(loops, loops[1:])) + ([(loops[-1], loops[0])] if closed else [])
    for a, b in pairs:
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if not closed:
        bm.faces.new(loops[0])
        bm.faces.new(loops[-1])
    return finish(name, bm, mat, loc=loc, rot=rot)


def pebble(a, b, h, e=2.6, edge=2.4, base=0.35, axis="Z", loc=(0, 0, 0), mat=None, rot=None, steps=28, lo=0.0, hi=1.0, name="pebble"):
    """Soft stone shape. base is the share of the height below the widest line. lo and hi cut a slice of it."""
    rings = []
    for i in range(steps + 1):
        v = lo + (hi - lo) * i / steps
        if v < base:
            t = 1 - v / base
        else:
            t = (v - base) / (1 - base)
        s = max(1e-3, (1 - min(t, 0.99999) ** edge)) ** (1 / edge)
        rings.append((a * s, b * s, v * h, e))
    return loft(rings, axis, loc, mat, rot, name=name)


def sweep(points, width, thick, r, mat, side=Vector((0, 1, 0)), loc=(0, 0, 0), name="sweep", closed=False):
    """Run a rounded rectangle along points. width lies along side."""
    sec = outline(width, thick, r, n=6)
    bm = bmesh.new()
    loops = []
    P = [Vector(p) for p in points]
    for i, p in enumerate(P):
        a = P[max(i - 1, 0)]
        b = P[min(i + 1, len(P) - 1)]
        tan = (b - a).normalized()
        nor = tan.cross(side).normalized()
        loops.append([bm.verts.new((p + side * u + nor * v) * U) for u, v in sec])
    n = len(sec)
    for a, b in zip(loops, loops[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(loops[0])
    bm.faces.new(loops[-1])
    return finish(name, bm, mat, loc=loc)


def tube(points, r, mat, loc=(0, 0, 0), smooth=True, name="tube"):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r * U
    cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new("NURBS" if smooth else "POLY")
    sp.points.add(len(points) - 1)
    for q, p in zip(sp.points, points):
        q.co = (p[0] * U, p[1] * U, p[2] * U, 1)
    if smooth:
        sp.use_endpoint_u = True
        sp.order_u = 4
        sp.resolution_u = 24
    ob = bpy.data.objects.new(name, cu)
    ob.location = Vector(loc) * U
    cu.materials.append(mat)
    bpy.context.collection.objects.link(ob)
    return ob


def text(s, size, loc, mat, rot=(0, 0, 0), align="CENTER"):
    cu = bpy.data.curves.new("text", "FONT")
    cu.body = s
    cu.size = size * U
    cu.align_x = align
    cu.align_y = "CENTER"
    if FONT:
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.materials.append(mat)
    ob = bpy.data.objects.new("text", cu)
    ob.location = Vector(loc) * U
    ob.rotation_euler = [math.radians(a) for a in rot]
    bpy.context.collection.objects.link(ob)
    return ob


def cut(ob, cutter, weighted=True):
    """Boolean difference, then hide the cutter."""
    m = ob.modifiers.new("cut", "BOOLEAN")
    m.object = cutter
    m.operation = "DIFFERENCE"
    m.solver = "EXACT"
    for w in [x for x in ob.modifiers if x.type == "WEIGHTED_NORMAL"]:
        ob.modifiers.remove(w)
    for old in [x for x in ob.modifiers if x.type == "EDGE_SPLIT"]:
        ob.modifiers.remove(old)
    e = ob.modifiers.new("split", "EDGE_SPLIT")
    e.split_angle = math.radians(38)
    if weighted:
        ob.modifiers.new("wn", "WEIGHTED_NORMAL").weight = 100
    cutter.hide_render = True
    cutter.display_type = "WIRE"
    cutter["cutter"] = True
    return ob


def group(name, fn, *a):
    """Build into a parent empty so a whole product can be placed or turned."""
    before = set(bpy.data.objects)
    fn(*a)
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    for ob in set(bpy.data.objects) - before - {root}:
        if ob.parent is None:
            ob.parent = root
    return root
