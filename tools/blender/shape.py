# 角色建模用的造型工具：沿曲線長管子 sweep、疊截面 loft、ray cast 貼表面、體素重建成黏土感 clay()
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from items import rbox, ell, cyl2, M
from blib import *
import blib, bmesh

def V(*a): return Vector(a)

def catmull(ctrl, n=6):
    """Catmull-Rom 把控制點補成平滑曲線，回傳 (點, 參數)"""
    P = [Vector(p) for p in ctrl]
    if len(P) < 3: return P, [i / (len(P) - 1) for i in range(len(P))]
    ext = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out, ts = [], []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for k in range(n):
            t = k / n
            out.append(.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
            ts.append((i + t) / (len(P) - 1))
    out.append(P[-1]); ts.append(1.)
    return out, ts

def lerp_list(vals, t):
    """vals 平均分布在 0～1，取 t 的內插值（可以是數字或 tuple）"""
    n = len(vals) - 1; f = t * n; i = min(int(f), n - 1); u = f - i
    a, b = vals[i], vals[i + 1]
    if isinstance(a, tuple): return tuple(x + (y - x) * u for x, y in zip(a, b))
    return a + (b - a) * u

def sweep(ctrl, rads, m, R=14, n=6, caps=True, sub=1, up=None, name='sweep'):
    """沿著平滑曲線長出管狀網格；rads 是每個控制點的半徑（數字或 (a, b) 橢圓）"""
    pts, ts = catmull(ctrl, n)
    T = []
    for i in range(len(pts)):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; T.append(d.normalized())
    upv = Vector(up) if up else (Vector((0, 0, 1)) if abs(T[0].z) < .9 else Vector((0, -1, 0)))
    N = (upv - T[0] * upv.dot(T[0])).normalized()
    Vs, F = [], []
    for i, p in enumerate(pts):
        if i: N = (N - T[i] * N.dot(T[i])).normalized()
        B = T[i].cross(N)
        r = lerp_list(rads, ts[i]); a, b = (r, r) if not isinstance(r, tuple) else r
        for k in range(R):
            q = k / R * math.tau
            Vs.append(tuple(p + N * a * math.cos(q) + B * b * math.sin(q)))
    L = len(pts)
    for i in range(L - 1):
        for k in range(R): F.append((i * R + k, i * R + (k + 1) % R, (i + 1) * R + (k + 1) % R, (i + 1) * R + k))
    if caps:
        for i, rev in ((0, True), (L - 1, False)):
            c = len(Vs); Vs.append(tuple(pts[i]))
            for k in range(R):
                a_, b_ = i * R + k, i * R + (k + 1) % R; F.append((c, b_, a_) if rev else (c, a_, b_))
    o = mesh_from(Vs, F, m, smooth=True, name=name)
    fix_normals(o)
    if sub: subsurf(o, sub)
    return o

def loft_z(secs, m, R=32, sub=1, name='loft'):
    """沿 z 疊橫截面（超橢圓）：(z, 中心y, 半深, 半寬, 次方, 中心x=0)"""
    Vs, F = [], []
    for s in secs:
        z, cy, hd, hw, pw = s[:5]; cx = s[5] if len(s) > 5 else 0
        for k in range(R):
            q = k / R * math.tau; c, si = math.cos(q), math.sin(q)
            Vs.append((cx + hw * math.copysign(abs(c) ** (2 / pw), c), cy + hd * math.copysign(abs(si) ** (2 / pw), si), z))
    for i in range(len(secs) - 1):
        for k in range(R): F.append((i * R + k, i * R + (k + 1) % R, (i + 1) * R + (k + 1) % R, (i + 1) * R + k))
    for i, rev in ((0, True), (len(secs) - 1, False)):
        c = len(Vs); s = secs[i]; Vs.append((s[5] if len(s) > 5 else 0, s[1], s[0]))
        for k in range(R): a_, b_ = i * R + k, i * R + (k + 1) % R; F.append((c, b_, a_) if rev else (c, a_, b_))
    o = mesh_from(Vs, F, m, smooth=True, name=name); fix_normals(o)
    if sub: subsurf(o, sub)
    return o

def loft_y(secs, m, cx=0, R=28, sub=1, name='loft'):
    """沿 y 疊橫截面（鞋子）：(y, 中心z, 半高, 半寬, 次方)"""
    Vs, F = [], []
    for y, cz, hh, hw, pw in secs:
        for k in range(R):
            q = k / R * math.tau; c, si = math.cos(q), math.sin(q)
            Vs.append((cx + hw * math.copysign(abs(c) ** (2 / pw), c), y, cz + hh * math.copysign(abs(si) ** (2 / pw), si)))
    for i in range(len(secs) - 1):
        for k in range(R): F.append((i * R + k, i * R + (k + 1) % R, (i + 1) * R + (k + 1) % R, (i + 1) * R + k))
    for i, rev in ((0, True), (len(secs) - 1, False)):
        c = len(Vs); y, cz = secs[i][:2]; Vs.append((cx, y, cz))
        for k in range(R): a_, b_ = i * R + k, i * R + (k + 1) % R; F.append((c, b_, a_) if rev else (c, a_, b_))
    o = mesh_from(Vs, F, m, smooth=True, name=name); fix_normals(o)
    if sub: subsurf(o, sub)
    return o

def fix_normals(o):
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')

def subsurf(o, lv=1):
    bpy.context.view_layer.objects.active = o
    md = o.modifiers.new('ss', 'SUBSURF'); md.levels = lv; bpy.ops.object.modifier_apply(modifier='ss')

def solid(o, t, off=-1):
    bpy.context.view_layer.objects.active = o
    md = o.modifiers.new('so', 'SOLIDIFY'); md.thickness = t; md.offset = off; bpy.ops.object.modifier_apply(modifier='so')

def hit(o, org, d):
    """在物件表面找點（物件的變換都已套用，區域座標＝世界座標）"""
    bpy.context.view_layer.update(); ok, p, n, _ = o.ray_cast(Vector(org), Vector(d).normalized())
    return (p, n) if ok else (None, None)

def front_pt(o, x, z, off=0., back=False):
    p, n = hit(o, (x, 2 if back else -2, z), (0, -1 if back else 1, 0))
    return (p + n * off, n) if p is not None else (Vector((x, 0, z)), Vector((0, 1 if back else -1, 0)))

def face_to(o, p, n, base=(0, -1, 0)):
    """把在原點、朝 -Y 做好的零件轉到表面 p、朝法線 n"""
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(base).rotation_difference(n); o.location = p
    bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o

def ring_on(o, z, off, n=40, cy=0.):
    """在物件 z 高度繞一圈打 ray，取表面外 off 的點（衣襬、袖口、褲頭的滾邊）"""
    pts = []
    for k in range(n):
        q = k / n * math.tau; d = Vector((math.cos(q), math.sin(q), 0))
        p, nn = hit(o, Vector((0, cy, z)) + d * 1.0, -d)
        if p is not None: pts.append(p + d * off)
    return pts

def loop(pts, r, m, R=8, name='loop', sub=1):
    """閉合的一圈管子（滾邊）"""
    P = [Vector(p) for p in pts]; L = len(P); Vs, F = [], []
    for i in range(L):
        t = (P[(i + 1) % L] - P[i - 1]).normalized(); N = Vector((0, 0, 1)); N = (N - t * N.dot(t)).normalized(); B = t.cross(N)
        a, b = r if isinstance(r, tuple) else (r, r)
        for k in range(R):
            q = k / R * math.tau; Vs.append(tuple(P[i] + N * a * math.cos(q) + B * b * math.sin(q)))
    for i in range(L):
        for k in range(R): F.append((i * R + k, i * R + (k + 1) % R, ((i + 1) % L) * R + (k + 1) % R, ((i + 1) % L) * R + k))
    o = mesh_from(Vs, F, m, smooth=True, name=name); fix_normals(o)
    if sub: subsurf(o, sub)
    return o

def join(objs, name):
    objs = [o for o in objs if o]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    ob = bpy.context.object; ob.name = name; ob.data.name = name
    return ob

def taken(fn):
    n0 = len(PARTS); fn(); return [o for o in PARTS[n0:] if o.name in bpy.data.objects]

def clay(objs, name, voxel=.007, smooth=8, keep=1.0):
    """把一組零件熔成一塊再磨圓（不會有一片片貼上去的接縫），材質用第一個零件的"""
    o = join(objs, name)
    o.data.remesh_voxel_size = voxel; o.data.remesh_voxel_adaptivity = 0
    bpy.context.view_layer.objects.active = o; bpy.ops.object.voxel_remesh()
    md = o.modifiers.new('sm', 'SMOOTH'); md.factor = .6; md.iterations = smooth; bpy.ops.object.modifier_apply(modifier='sm')
    if keep < 1:
        md = o.modifiers.new('dc', 'DECIMATE'); md.ratio = keep; bpy.ops.object.modifier_apply(modifier='dc')
    bpy.ops.object.shade_smooth()
    return o

def apply_tf(o):
    bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); return o
