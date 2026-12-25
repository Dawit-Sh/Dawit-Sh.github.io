"""Shared tools for the holiday art: soft toy-like 3D props and characters, built in code and rendered with Cycles.

Run a holiday's file with Blender in the background:
    blender -b --factory-startup -P _season-art/christmas.py -- deer santa      (names of what to render; none = all)
Raw frames go to $SEASON_OUT (a scratch folder), then pack.py turns them into the small .webp files the site uses.
Units: 1 = about a person's height. X right, Z up, the camera looks along +Y.
"""
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix, Euler

OUT = os.environ.get('SEASON_OUT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '_out')
QUICK = os.environ.get('SEASON_QUICK') == '1'
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
wanted = lambda name: not ARGS or name in ARGS
TAU = math.tau


# ---------- scene, light, camera ----------
def reset():
    for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.curves, bpy.data.lights, bpy.data.cameras):
        for it in list(coll):
            coll.remove(it)


def engine(samples=96):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'OPTIX'
    p.get_devices()
    for d in p.devices:
        d.use = d.type == 'OPTIX'
    s.cycles.device = 'GPU'
    s.cycles.samples = 24 if QUICK else samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.03
    s.cycles.use_denoising = True
    try:
        s.cycles.denoiser = 'OPENIMAGEDENOISE'
        s.cycles.denoising_use_gpu = True
    except Exception:
        pass
    s.cycles.max_bounces = 8
    s.cycles.transparent_max_bounces = 16
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.render.film_transparent = True
    s.cycles.film_transparent_glass = True
    s.render.use_persistent_data = True
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGBA'
    s.render.image_settings.color_depth = '8'
    for v in ('Khronos PBR Neutral', 'AgX', 'Standard'):
        try:
            s.view_settings.view_transform = v
            break
        except TypeError:
            continue
    return s


def world(color=(1, 1, 1), strength=0.55, top=None, low=None):
    """Soft light from all around: a gradient from low to top, which also gives shiny things something to reflect."""
    w = bpy.data.worlds.new('w')
    bpy.context.scene.world = w
    w.use_nodes = True
    t = w.node_tree
    t.nodes.clear()
    out = t.nodes.new('ShaderNodeOutputWorld')
    bg = t.nodes.new('ShaderNodeBackground')
    bg.inputs['Strength'].default_value = strength
    if top or low:
        geo = t.nodes.new('ShaderNodeTexCoord')
        sep = t.nodes.new('ShaderNodeSeparateXYZ')
        ramp = t.nodes.new('ShaderNodeValToRGB')
        add = t.nodes.new('ShaderNodeMapRange')
        add.inputs['From Min'].default_value = -1
        ramp.color_ramp.elements[0].color = (*lin(low or color), 1)
        ramp.color_ramp.elements[1].color = (*lin(top or color), 1)
        ramp.color_ramp.elements[0].position = .3
        ramp.color_ramp.elements[1].position = .8
        t.links.new(geo.outputs['Generated'], sep.inputs[0])
        t.links.new(sep.outputs['Z'], add.inputs['Value'])
        t.links.new(add.outputs[0], ramp.inputs[0])
        t.links.new(ramp.outputs[0], bg.inputs['Color'])
    else:
        bg.inputs['Color'].default_value = (*lin(color), 1)
    t.links.new(bg.outputs[0], out.inputs[0])


def area(loc, target, size, power, color=(1, 1, 1), shape='DISK'):
    d = bpy.data.lights.new('a', 'AREA')
    d.shape = shape
    d.size = size
    d.energy = power
    d.color = lin(color)
    o = bpy.data.objects.new('a', d)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.collection.objects.link(o)
    return o


def studio(c=(0, 0, 0), r=1.0, key=(1.0, .96, .9), rim=(.86, .92, 1.0), power=1.0, amb=.5):
    """Big soft key from the upper left, cool rims from behind, a little fill: the look every holiday shares."""
    c = Vector(c)
    k = 85 * r * r * power
    area(c + Vector((-2.4, -3.0, 3.6)) * r, c, 2.6 * r, k * 2.3, key)
    area(c + Vector((3.4, -2.2, 1.2)) * r, c, 3.0 * r, k * .55, (1, .93, .88))
    area(c + Vector((2.2, 3.0, 2.8)) * r, c, 1.8 * r, k * 2.0, rim)
    area(c + Vector((-2.8, 2.8, 1.8)) * r, c, 1.5 * r, k * 1.1, rim)
    world(strength=amb, top='#ffffff', low='#c9c2ba')


def camera(target=(0, 0, 0), width=2.0, az=0, el=8, dist=14, persp=True):
    """Looks at target from the front, turned az degrees to the side and el up. width: what fits across the picture."""
    d = bpy.data.cameras.new('c')
    o = bpy.data.objects.new('c', d)
    bpy.context.collection.objects.link(o)
    a, e = math.radians(az), math.radians(el)
    t = Vector(target)
    o.location = t + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
    o.rotation_euler = (t - o.location).to_track_quat('-Z', 'Y').to_euler()
    if persp:
        d.sensor_fit = 'HORIZONTAL'
        d.lens = d.sensor_width * dist / width
    else:
        d.type = 'ORTHO'
        d.sensor_fit = 'HORIZONTAL'
        d.ortho_scale = width
    d.clip_end = 500
    bpy.context.scene.camera = o
    return o


def render(name, w, h, frame=None):
    s = bpy.context.scene
    k = .5 if QUICK else 1
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = int(w * k), int(h * k), 100
    p = os.path.join(OUT, name if frame is None else f'{name}.{frame:03d}')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    s.render.filepath = p + '.png'
    bpy.ops.render.render(write_still=True)
    print('RENDERED', p, flush=True)


# ---------- colours and materials ----------
def lin(c):
    if isinstance(c, str):
        c = c.lstrip('#')
        c = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
    return tuple(c)


_mats = {}


def mat(color, rough=.45, sss=0, metal=0, coat=0, sheen=0, bump=0, scale=30, glass=0, emit=0, mix=None, mixscale=4, alpha=1, ior=1.45, detail=4, aniso=0):
    """One physically based material. bump: strength of a fine noise relief. mix: a second colour clouded into the first."""
    key = (str(color), rough, sss, metal, coat, sheen, bump, scale, glass, emit, str(mix), mixscale, alpha, ior, detail)
    if key in _mats:
        try:
            _mats[key].name
            return _mats[key]
        except ReferenceError:
            pass
    m = bpy.data.materials.new('m')
    m.use_nodes = True
    t = m.node_tree
    b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    i = b.inputs
    i['Base Color'].default_value = (*lin(color), 1)
    i['Roughness'].default_value = rough
    i['Metallic'].default_value = metal
    i['IOR'].default_value = ior
    i['Alpha'].default_value = alpha
    if sss:
        i['Subsurface Weight'].default_value = sss
        i['Subsurface Radius'].default_value = (.09, .045, .03)
        i['Subsurface Scale'].default_value = .6
    if coat:
        i['Coat Weight'].default_value = coat
        i['Coat Roughness'].default_value = .08
    if sheen:
        i['Sheen Weight'].default_value = sheen
        i['Sheen Roughness'].default_value = .4
    if glass:
        i['Transmission Weight'].default_value = glass
    if emit:
        i['Emission Color'].default_value = (*lin(color), 1)
        i['Emission Strength'].default_value = emit
    co = t.nodes.new('ShaderNodeTexCoord')
    if mix:
        n = t.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = mixscale
        n.inputs['Detail'].default_value = 5
        r = t.nodes.new('ShaderNodeValToRGB')
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .38, .64
        r.color_ramp.elements[0].color = (*lin(color), 1)
        r.color_ramp.elements[1].color = (*lin(mix), 1)
        t.links.new(co.outputs['Object'], n.inputs['Vector'])
        t.links.new(n.outputs[0], r.inputs[0])
        t.links.new(r.outputs[0], i['Base Color'])
    if bump:
        n = t.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail
        u = t.nodes.new('ShaderNodeBump')
        u.inputs['Strength'].default_value = bump
        u.inputs['Distance'].default_value = .02
        t.links.new(co.outputs['Object'], n.inputs['Vector'])
        t.links.new(n.outputs[0], u.inputs['Height'])
        t.links.new(u.outputs[0], i['Normal'])
    _mats[key] = m
    return m


# ---------- shapes ----------
def obj(mesh, m, smooth=True, parent=None):
    o = bpy.data.objects.new('o', mesh)
    bpy.context.collection.objects.link(o)
    if m:
        mesh.materials.append(m)
    if smooth:
        mesh.shade_smooth()
    if parent:
        o.parent = parent
    return o


def empty(loc=(0, 0, 0), rot=(0, 0, 0), parent=None, scale=1):
    o = bpy.data.objects.new('e', None)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    bpy.context.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


def ball(loc, r, m=None, parent=None, rot=(0, 0, 0), seg=40):
    """A sphere, or an ellipsoid when r is (x, y, z)."""
    b = bmesh.new()
    bmesh.ops.create_uvsphere(b, u_segments=seg, v_segments=seg // 2, radius=1)
    me = bpy.data.meshes.new('b')
    b.to_mesh(me)
    b.free()
    o = obj(me, m, parent=parent)
    o.location = loc
    o.scale = (r, r, r) if isinstance(r, (int, float)) else r
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def tube(pts, radii, m=None, parent=None, n=20, sub=6, caps=True, flat=1):
    """A smooth tube through pts. radii: one number or one per point. flat squashes it sideways (ribbons, belts)."""
    P = [Vector(p) for p in pts]
    R = [radii] * len(P) if isinstance(radii, (int, float)) else list(radii)
    if len(P) > 2 and sub > 1:                      # Catmull-Rom through the points
        Q, S = [], []
        for i in range(len(P) - 1):
            p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
            for k in range(sub):
                t = k / sub
                Q.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
                S.append(R[i] + (R[i + 1] - R[i]) * (t * t * (3 - 2 * t)))
        P, R = Q + [P[-1]], S + [R[-1]]
    if caps:                                        # rounded ends
        a, z = (P[0] - P[1]).normalized(), (P[-1] - P[-2]).normalized()
        P = [P[0] + a * R[0] * .96, P[0] + a * R[0] * .7] + P + [P[-1] + z * R[-1] * .7, P[-1] + z * R[-1] * .96]
        R = [R[0] * .22, R[0] * .72] + R + [R[-1] * .72, R[-1] * .22]
    b = bmesh.new()
    rings = []
    up = Vector((0, 1, 0))
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        side = d.cross(up)
        if side.length < 1e-3:
            side = d.cross(Vector((1, 0, 0)))
        side.normalize()
        up = side.cross(d).normalized()
        rings.append([b.verts.new(p + (side * math.cos(TAU * k / n) + up * math.sin(TAU * k / n) * flat) * R[i]) for k in range(n)])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(n):
            b.faces.new((r0[k], r0[(k + 1) % n], r1[(k + 1) % n], r1[k]))
    b.faces.new(rings[0][::-1])
    b.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    me = bpy.data.meshes.new('t')
    b.to_mesh(me)
    b.free()
    return obj(me, m, parent=parent)


def lathe(profile, m, loc=(0, 0, 0), parent=None, n=72, rot=(0, 0, 0), sub=0):
    """Turns a profile [(radius, height), ...] around the up axis: bottles, bells, bowls."""
    b = bmesh.new()
    rings = []
    for r, z in profile:
        if r < 1e-5:
            rings.append([b.verts.new((0, 0, z))])
        else:
            rings.append([b.verts.new((r * math.cos(TAU * k / n), r * math.sin(TAU * k / n), z)) for k in range(n)])
    for a, c in zip(rings, rings[1:]):
        for k in range(n):
            k2 = (k + 1) % n
            if len(a) == 1 and len(c) > 1:
                b.faces.new((a[0], c[k], c[k2]))
            elif len(c) == 1 and len(a) > 1:
                b.faces.new((a[k], a[k2], c[0]))
            elif len(a) > 1:
                b.faces.new((a[k], a[k2], c[k2], c[k]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    me = bpy.data.meshes.new('l')
    b.to_mesh(me)
    b.free()
    o = obj(me, m, parent=parent)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    if sub:
        o.modifiers.new('s', 'SUBSURF').render_levels = sub
    return o


def curve_profile(pts, sub=8):
    """Smooths a hand-written lathe profile."""
    out = []
    P = [Vector((x, z, 0)) for x, z in pts]
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(sub):
            t = k / sub
            q = .5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
            out.append((max(0, q.x), q.y))
    return out + [(pts[-1][0], pts[-1][1])]


def slab(pts, depth, m, loc=(0, 0, 0), bevel=.02, parent=None, rot=(0, 0, 0), smooth=True, seg=4):
    """A flat outline [(x, z), ...] given thickness along Y, with soft edges."""
    b = bmesh.new()
    f = b.faces.new([b.verts.new((x, -depth / 2, z)) for x, z in pts])
    r = bmesh.ops.extrude_face_region(b, geom=[f])
    bmesh.ops.translate(b, verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(0, depth, 0))
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    me = bpy.data.meshes.new('s')
    b.to_mesh(me)
    b.free()
    o = obj(me, m, smooth=False, parent=parent)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    if bevel:
        x = o.modifiers.new('b', 'BEVEL')
        x.width = bevel
        x.segments = seg
        x.limit_method = 'ANGLE'
        x.angle_limit = math.radians(40)
        x.harden_normals = False
    if smooth:
        me.shade_smooth()
        try:
            me.set_sharp_from_angle(angle=math.radians(50))
        except Exception:
            pass
    return o


def box(size, m, loc=(0, 0, 0), bevel=.02, parent=None, rot=(0, 0, 0), seg=4):
    x, y, z = [s / 2 for s in size]
    return slab([(-x, -z), (x, -z), (x, z), (-x, z)], size[1], m, loc, bevel, parent, rot, seg=seg)


def text(s, font, size, depth, m, loc=(0, 0, 0), bevel=.01, parent=None, rot=(90, 0, 0), align='CENTER', valign='CENTER'):
    c = bpy.data.curves.new('t', 'FONT')
    c.body = s
    if font:
        c.font = bpy.data.fonts.load(font, check_existing=True)
    c.size = size
    c.extrude = depth / 2
    c.bevel_depth = bevel
    c.bevel_resolution = 3
    c.align_x = align
    c.align_y = valign
    o = bpy.data.objects.new('t', c)
    bpy.context.collection.objects.link(o)
    c.materials.append(m)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    if parent:
        o.parent = parent
    return o


def blend(objs, voxel=.02, m=None, smooth=6, factor=.6):
    """Melts several shapes into one soft body, the way clay is pressed together."""
    bpy.context.view_layer.update()
    b = bmesh.new()
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        me = o.evaluated_get(dg).to_mesh()
        me.transform(o.matrix_world)
        b.from_mesh(me)
    me = bpy.data.meshes.new('blend')
    b.to_mesh(me)
    b.free()
    for o in objs:
        bpy.data.objects.remove(o)
    me.materials.clear()
    o = obj(me, m)
    r = o.modifiers.new('r', 'REMESH')
    r.mode = 'VOXEL'
    r.voxel_size = voxel
    r.use_smooth_shade = True
    s = o.modifiers.new('s', 'SMOOTH')
    s.factor = factor
    s.iterations = smooth
    return o


def rough_up(o, strength=.02, size=.2, depth=2, sub=0):
    """Pushes the surface about with noise: snow, fur, rock, whipped foam."""
    if sub:
        o.modifiers.new('sub', 'SUBSURF').render_levels = sub
    t = bpy.data.textures.new('n', 'CLOUDS')
    t.noise_scale = size
    t.noise_depth = depth
    d = o.modifiers.new('d', 'DISPLACE')
    d.texture = t
    d.texture_coords = 'GLOBAL'
    d.strength = strength
    d.mid_level = .5
    return o


def shadow_floor(z=0, size=60):
    """Catches shadows only, so a prop sits on the page."""
    b = bmesh.new()
    bmesh.ops.create_grid(b, x_segments=1, y_segments=1, size=size)
    me = bpy.data.meshes.new('f')
    b.to_mesh(me)
    b.free()
    o = obj(me, mat('#ffffff'))
    o.location.z = z
    o.is_shadow_catcher = True
    return o


# ---------- snow, trees, ground ----------
def snowy(base, amount=.45, rough=.7, snow='#f6faff', scale=9, bump=.3, mix=None):
    """A material with snow lying on everything that faces up. amount: 0 a dusting, 1 buried."""
    m = bpy.data.materials.new('snowy')
    m.use_nodes = True
    t = m.node_tree
    N, L = t.nodes.new, t.links.new
    b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    geo, sep, noise, co = N('ShaderNodeNewGeometry'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeTexNoise'), N('ShaderNodeTexCoord')
    noise.inputs['Scale'].default_value = scale
    noise.inputs['Detail'].default_value = 5
    L(co.outputs['Object'], noise.inputs['Vector'])
    L(geo.outputs['Normal'], sep.inputs[0])
    add = N('ShaderNodeMath')
    add.operation = 'MULTIPLY_ADD'
    L(noise.outputs[0], add.inputs[0])
    add.inputs[1].default_value = .7
    L(sep.outputs['Z'], add.inputs[2])
    ramp = N('ShaderNodeMapRange')
    ramp.interpolation_type = 'SMOOTHSTEP'
    lo = 1.15 - amount
    ramp.inputs['From Min'].default_value = lo - .09
    ramp.inputs['From Max'].default_value = lo + .09
    L(add.outputs[0], ramp.inputs['Value'])
    col = N('ShaderNodeMix')
    col.data_type = 'RGBA'
    c = [i for i in col.inputs if i.type == 'RGBA']
    c[0].default_value = (*lin(base), 1)
    c[1].default_value = (*lin(snow), 1)
    L(ramp.outputs[0], next(i for i in col.inputs if i.type == 'VALUE' and i.enabled))
    L(next(o for o in col.outputs if o.type == 'RGBA'), b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    if bump:
        u = N('ShaderNodeBump')
        u.inputs['Strength'].default_value = bump
        u.inputs['Distance'].default_value = .03
        L(ramp.outputs[0], u.inputs['Height'])
        L(u.outputs[0], b.inputs['Normal'])
    return m


def ground(w, d, m, height=lambda x, y: 0, loc=(0, 0, 0), res=.12):
    """A sheet of land, its height given by height(x, y)."""
    b = bmesh.new()
    nx, ny = int(w / res), int(d / res)
    v = [[b.verts.new((x, y, height(x, y))) for x in [(-.5 + i / nx) * w for i in range(nx + 1)]] for y in [(-.5 + j / ny) * d for j in range(ny + 1)]]
    for j in range(ny):
        for i in range(nx):
            b.faces.new((v[j][i], v[j][i + 1], v[j + 1][i + 1], v[j + 1][i]))
    me = bpy.data.meshes.new('g')
    b.to_mesh(me)
    b.free()
    o = obj(me, m)
    o.location = loc
    return o


def pine(loc, h, m, trunk=None, tiers=5, seed=0, fat=.36, parent=None, rot=0):
    """A fir built from ragged skirts of branches."""
    r = random.Random(seed)
    e = empty(loc, (0, 0, rot or r.uniform(0, 360)), parent)
    tube([(0, 0, -.05 * h), (0, 0, .25 * h)], .045 * h, trunk or mat('#4a2f1d', .9), e, n=10)
    b = bmesh.new()
    n = 44
    for k in range(tiers):
        f = k / tiers
        z0 = h * (.12 + .8 * f)
        z1 = min(h, z0 + h * (.36 - .12 * f))
        R = h * fat * (1 - f) ** .85 + .03 * h
        rows = []
        for a, (rr, zz) in enumerate([(.0, z1), (.32, z1 - (z1 - z0) * .3), (.68, z1 - (z1 - z0) * .66), (1, z0), (.72, z0 + .035 * h), (.2, z0 + .1 * h)]):
            ring = []
            for j in range(n):
                th = TAU * j / n + k * .7
                tooth = 1 + (.17 * (1 if j % 4 < 2 else -1) + r.uniform(-.05, .05)) * (rr if a <= 3 else rr * .9)
                droop = -.045 * h * (1 if j % 4 < 2 else -.6) * rr if a <= 4 else 0
                ring.append(b.verts.new((math.cos(th) * R * rr * tooth, math.sin(th) * R * rr * tooth, zz + droop)))
            rows.append(ring)
        for x, y in zip(rows, rows[1:]):
            for j in range(n):
                b.faces.new((x[j], x[(j + 1) % n], y[(j + 1) % n], y[j]))
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    me = bpy.data.meshes.new('p')
    b.to_mesh(me)
    b.free()
    o = obj(me, m, parent=e)
    o.modifiers.new('s', 'SUBSURF').render_levels = 1
    return e


def fade_y(m, far=(4, 7), near=(-3, -1.8), axis='Y'):
    """Lets land dissolve into the page: see-through beyond far and nearer than near."""
    t = m.node_tree
    N, L = t.nodes.new, t.links.new
    b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    geo, sep = N('ShaderNodeNewGeometry'), N('ShaderNodeSeparateXYZ')
    L(geo.outputs['Position'], sep.inputs[0])
    a, c, mul = N('ShaderNodeMapRange'), N('ShaderNodeMapRange'), N('ShaderNodeMath')
    for n, (lo, hi), (x, y) in ((a, far, (1, 0)), (c, near, (0, 1))):
        n.interpolation_type = 'SMOOTHSTEP'
        n.inputs['From Min'].default_value, n.inputs['From Max'].default_value = lo, hi
        n.inputs['To Min'].default_value, n.inputs['To Max'].default_value = x, y
        L(sep.outputs[axis], n.inputs['Value'])
        L(n.outputs[0], mul.inputs[0 if n is a else 1])
    mul.operation = 'MULTIPLY'
    L(mul.outputs[0], b.inputs['Alpha'])
    return m


def hide(objs):
    for o in objs:
        o.hide_render = True
        hide(o.children)


def show(objs):
    for o in objs:
        o.hide_render = False
        show(o.children)
