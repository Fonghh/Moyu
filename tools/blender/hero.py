# 主角（竹圍漁港釣魚玩家）：休閒遊戲風格 3D 人物，約 5.5 頭身
# 不用方塊、圓柱直接拼：身體、四肢、衣服都用「沿曲線長出來」的 sweep／loft（有肩膀、腰、手肘、膝蓋的粗細變化），
# 臉部零件用 ray cast 貼在臉的曲面上；帽子、背包、釣竿是獨立物件。
# 用法：MOYU_OUT=輸出資料夾 python3 hero.py        → hero.blend＋正面／45 度／側面／背面／臉部特寫渲染
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from items import rbox, ell, cyl2, M
from blib import *
import blib, bmesh

# ---------- 共用工具 ----------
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

# ---------- 顏色（低飽和、乾淨）----------
def mats():
    return dict(
        skin=M('skin', '#f4d2b8', .55), skin2=M('skin2', '#eab89c', .6), blush=M('blush', '#f2a7a0', .7),
        hair=M('hair', '#3b2a22', .5), hair2=M('hair2', '#4a362b', .55),
        hood=M('hoodie', '#e7dfd0', .85), hood2=M('hoodie_dark', '#d6ccba', .85), shirt=M('shirt', '#f6f5f0', .8),
        navy=M('navy', '#26386b', .7), navy2=M('navy_light', '#33497f', .7), white=M('white', '#f5f4ef', .55),
        blue=M('shoe_blue', '#2f58a8', .5), sole=M('sole', '#f1f0ea', .6),
        eyew=M('eye_white', '#fbfaf6', .3), iris=M('iris', '#5a3a26', .25), pupil=M('pupil', '#1c120d', .2), shine=M('shine', '#ffffff', .1, emit='#ffffff'),
        lash=M('lash', '#2a1d17', .5), lip=M('mouth', '#b5574e', .5), zip=M('zipper', '#9a9488', .35, .4),
        cord=M('cord', '#f3f1ea', .7), cork=M('cork', '#c8a06a', .8), rod=M('rod', '#22314d', .3), reel=M('reel', '#b9c0c8', .3, .6),
    )

# ---------- 身體 ----------
HC = 1.445   # 頭的中心高度（全身約 1.62，加帽子約 1.68）

def build_head(m):
    """頭：UV 球改形狀——下巴收窄往前、臉頰鼓起、後腦圓、頭頂略平"""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=48, ring_count=32, location=(0, 0, 0))
    o = bpy.context.object; o.name = 'Head'
    for v in o.data.vertices:
        x, y, z = v.co
        sx, sy, sz = .126, .134, .152
        if z < 0:   # 下半臉：下巴收窄
            t = -z; w = 1 - .2 * t ** 1.6; sx *= w; sy *= 1 - .1 * t ** 2; sz *= .92
            if y < 0: sy *= 1 + .06 * t   # 下巴往前一點
        if y < 0 and -.65 < z < .05: sx *= 1 + .06 * math.cos((z + .3) / .35 * 1.5) * (-y)   # 臉頰
        if y > 0: sy *= 1 + .05 * y; sz *= 1 + .02 * y   # 後腦勺圓一點
        if z > .6: sz *= 1 - .08 * (z - .6)   # 頭頂略平（戴帽子）
        v.co = (x * sx, y * sy, z * sz + HC)
    blib._assign(o, m['skin']); bpy.ops.object.shade_smooth()
    return o

def build_face(head, m):
    out = []
    # 眼睛：眼白、大大的咖啡色虹膜、瞳孔、兩個亮點、上睫毛線
    for s in (-1, 1):
        ex, ez = s * .047, HC - .012
        p, n = front_pt(head, ex, ez)
        n = (n + Vector((0, -1, 0)) * 1.2).normalized()
        sc = ell(.026, .01, .033, 0, 0, 0, m['eyew']); face_to(sc, p - n * .003, n); out.append(sc)
        ir = ell(.0205, .007, .026, 0, 0, 0, m['iris']); face_to(ir, p + n * .0045 + Vector((0, 0, -.003)), n); out.append(ir)
        pu = ell(.011, .005, .014, 0, 0, 0, m['pupil']); face_to(pu, p + n * .0085 + Vector((0, 0, -.004)), n); out.append(pu)
        h1 = ell(.0065, .003, .0075, 0, 0, 0, m['shine']); face_to(h1, p + n * .0115 + Vector((s * -.006 + .0, 0, .008)), n); out.append(h1)
        h2 = ell(.003, .002, .003, 0, 0, 0, m['shine']); face_to(h2, p + n * .011 + Vector((s * .007, 0, -.011)), n); out.append(h2)
        # 上睫毛：沿眼睛上緣的弧線，外側比較粗、尾巴微翹
        lp = []
        for k in range(7):
            u = -1 + k / 3; x = ex + s * u * .027; z = ez + .029 * (1 - .55 * u * u) + (.004 if u > .8 else 0) * 0
            q, nn = front_pt(head, x, z, .006); lp.append(q)
        if s < 0: lp.reverse()
        out.append(sweep(lp, [.0028, .0035, .0042, .0048, .0052, .0058, .006], m['lash'], R=8, n=3, name='lash'))
        # 眉毛：粗一點、微微上揚
        bp = [front_pt(head, ex + s * (u * .022), ez + .052 + .006 * (1 - u * u) - .004 * u, .004)[0] for u in (-1, -.3, .4, 1)]
        out.append(sweep(bp, [(.0035, .005), (.005, .006), (.0045, .0055), (.0025, .003)], m['hair'], R=8, n=3, name='brow'))
        # 腮紅
        bl = ell(.019, .003, .011, 0, 0, 0, m['blush']); q, nn = front_pt(head, s * .072, HC - .055); face_to(bl, q + nn * .0005, nn); out.append(bl)
        # 耳朵：外耳＋耳窩
        e1 = ell(.016, .026, .036, 0, 0, 0, m['skin']); e1.location = (s * .123, .012, HC - .01); e1.rotation_euler = (0, s * .25, 0)
        bpy.context.view_layer.objects.active = e1; bpy.ops.object.select_all(action='DESELECT'); e1.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True); out.append(e1)
        e2 = ell(.007, .016, .024, s * .133, .008, HC - .01, m['skin2']); out.append(e2)
    # 鼻子：小小的
    p, n = front_pt(head, 0, HC - .045); out.append(ell(.011, .009, .009, p.x, p.y + .002, p.z, m['skin']))
    # 嘴巴：微笑弧線
    mp = [front_pt(head, x, HC - .08 + 45 * x * x, .002)[0] for x in (-.013, -.007, 0, .007, .013)]
    out.append(sweep(mp, [.0022, .003, .0034, .003, .0022], m['lip'], R=8, n=3, name='mouth'))
    return out

def build_hair(head, m):
    """頭髮：貼著頭的底層（前面挖掉露出臉），再加一撮撮有方向的髮束（瀏海、鬢角、後頸）"""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=40, ring_count=24)
    o = bpy.context.object
    bm = bmesh.new(); bm.from_mesh(o.data)
    kill = []
    for v in bm.verts:
        x, y, z = v.co
        face = y < -.2 and z < .55   # 臉的部分挖掉
        low = z < -.35 and y < .5 or z < -.62
        if face or low: kill.append(v)
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(o.data); bm.free()
    for v in o.data.vertices:
        x, y, z = v.co; v.co = (x * .134, y * .143 + .004, z * .158 + HC + .006)
    blib._assign(o, m['hair']); bpy.ops.object.shade_smooth(); solid(o, .008); subsurf(o, 1)
    parts = [o]
    # 瀏海：從帽簷下冒出來的尖尖髮束
    for k, x in enumerate((-.1, -.068, -.036, -.004, .03, .062, .094)):
        top, n = front_pt(head, x * .9, HC + .085, .004)
        tip_z = HC + .035 + (.012 if k in (0, 6) else 0) + (.006 if k % 2 else 0)
        mid, _ = front_pt(head, x, (top.z + tip_z) / 2, .011)
        tip, _ = front_pt(head, x * 1.12 + (.008 if x > 0 else -.008), tip_z, .009)
        parts.append(sweep([top, mid, tip], [(.006, .02), (.007, .016), (.001, .002)], m['hair'], R=10, n=4, up=tuple(-n), name='bang'))
    # 鬢角（耳朵前）、後頸、耳上翹起的髮束
    for s in (-1, 1):
        for zz, yy, ln in ((HC + .03, -.055, .04),):
            a = Vector((s * .128, yy, zz)); b = Vector((s * .131, yy - .004, zz - ln * .6)); c = Vector((s * .127, yy + .002, zz - ln))
            parts.append(sweep([a, b, c], [(.016, .007), (.012, .006), (.001, .001)], m['hair'], R=10, n=4, up=(s, 0, 0), name='side'))
        for k in range(3):
            x = s * (.035 + k * .035); a = Vector((x, .125 - k * .012, HC - .04)); b = Vector((x * 1.06, .14 - k * .01, HC - .075)); c = Vector((x * 1.1, .136 - k * .012, HC - .095))
            parts.append(sweep([a, b, c], [(.018, .007), (.014, .006), (.001, .001)], m['hair'], R=10, n=4, up=(0, 1, 0), name='nape'))
    return join(parts, 'Hair')

def build_neck(m):
    return sweep([(0, .008, 1.2), (0, .01, 1.27), (0, .012, 1.34)], [.046, .041, .043], m['skin'], name='Neck')

def build_torso(m):
    """外套身體：衣襬微寬、腰收、胸口、肩膀斜線、領口"""
    T = loft_z([
        (.755, 0, .118, .178, 2.6), (.79, 0, .114, .172, 2.6), (.86, .002, .105, .162, 2.5), (.95, .0, .108, .168, 2.6),
        (1.04, -.004, .116, .182, 2.7), (1.11, -.002, .114, .19, 2.9), (1.165, .002, .1, .188, 2.8), (1.205, .006, .08, .156, 2.4),
        (1.24, .008, .06, .1, 2.2), (1.258, .008, .05, .068, 2)], m['hood'], name='Hoodie')
    return T

def build_arm(s, m):
    """手臂：外套袖子（肩膀圓、手肘略細、反摺袖口）＋前臂＋手（手掌、四根手指、大拇指）"""
    sh = V(s * .155, .004, 1.185)
    ctrl = [sh, V(s * .2, .006, 1.15), V(s * .228, .008, 1.04), V(s * .242, .01, .95), V(s * .25, .0, .87), V(s * .255, -.012, .8)]
    sl = sweep(ctrl, [.062, .062, .055, .049, .05, .052], m['hood'], R=16, name='Sleeve')
    cuff = loop([V(s * .255, -.012, .8) + V(math.cos(q) * .053, math.sin(q) * .053, -.006 * math.cos(q) * s) for q in [k / 20 * math.tau for k in range(20)]], (.012, .016), m['hood2'], name='SleeveCuff')
    fa = sweep([V(s * .255, -.012, .82), V(s * .258, -.018, .76), V(s * .258, -.022, .705)], [.035, .031, .026], m['skin'], name='Forearm')
    parts = [sl, cuff, fa]
    if s > 0:   # 左手腕：深藍色手錶帶
        parts.append(loop([V(s * .258, -.021, .725) + V(math.cos(q) * .029, math.sin(q) * .029, 0) for q in [k / 16 * math.tau for k in range(16)]], (.008, .005), m['navy'], name='Watch'))
    parts.append(build_hand(s, V(s * .258, -.022, .7), m))
    return parts

def build_hand(s, w, m):
    pn = Vector((-s, 0, 0))   # 手心朝身體
    parts = [ell(.017, .033, .04, w.x + pn.x * .002, w.y, w.z - .036, m['skin'])]
    for k, (yo, ln) in enumerate(((-.022, .042), (-.007, .048), (.008, .045), (.021, .036))):
        a = V(w.x, w.y + yo, w.z - .062); b = a + V(pn.x * .006, 0, -ln * .55); c = a + V(pn.x * .018, yo * .1, -ln)
        parts.append(sweep([a, b, c], [.0085, .0078, .0068], m['skin'], R=10, n=4, name='finger'))
    a = V(w.x + pn.x * .01, w.y - .026, w.z - .026); b = a + V(pn.x * .012, -.016, -.022); c = a + V(pn.x * .022, -.02, -.04)
    parts.append(sweep([a, b, c], [.01, .009, .0075], m['skin'], R=10, n=4, name='thumb'))
    return join(parts, 'Hand_' + ('L' if s > 0 else 'R'))

def build_shorts(m):
    pel = loft_z([(.69, .004, .104, .168, 2.6), (.76, .004, .106, .17, 2.6), (.82, .004, .104, .164, 2.6)], m['navy'], name='Shorts')
    parts = [pel]
    for s in (-1, 1):
        parts.append(sweep([V(s * .078, .004, .78), V(s * .088, .004, .66), V(s * .095, -.002, .55), V(s * .097, -.004, .505)], [.09, .088, .084, .083], m['navy'], R=18, name='ShortLeg'))
        parts.append(loop([V(s * .097, -.004, .512) + V(math.cos(q) * .086, math.sin(q) * .086, 0) for q in [k / 22 * math.tau for k in range(22)]], (.012, .009), m['navy2'], name='ShortCuff'))
        # 側邊縫線
        parts.append(sweep([V(s * .178, .0, .79), V(s * .182, .0, .66), V(s * .179, -.004, .53)], [.003, .003, .003], m['navy2'], R=6, n=3, name='seam'))
    return join(parts, 'Shorts')

def build_leg(s, m):
    leg = sweep([V(s * .095, .0, .54), V(s * .096, -.002, .44), V(s * .095, .008, .33), V(s * .093, .002, .2), V(s * .093, .0, .1)], [.054, .048, .053, .037, .032], m['skin'], R=16, name='Leg')
    sock = sweep([V(s * .093, .0, .17), V(s * .093, .0, .07)], [.038, .036], m['white'], R=16, name='Sock')
    band = loop([V(s * .093, 0, .165) + V(math.cos(q) * .035, math.sin(q) * .039, 0) for q in [k / 16 * math.tau for k in range(16)]], .005, m['white'], name='SockBand')
    return [leg, sock, band]

def build_shoe(s, m):
    cx = s * .097
    up = loft_y([(.075, .058, .03, .036, 2.2), (.06, .064, .052, .05, 2.5), (.01, .066, .056, .057, 2.7), (-.05, .056, .046, .059, 2.7),
                 (-.1, .046, .034, .054, 2.5), (-.137, .04, .022, .043, 2.3), (-.15, .036, .01, .027, 2)], m['blue'], cx=cx, name='ShoeUpper')
    sole = loft_y([(.083, .016, .016, .041, 2.6), (.05, .015, .017, .058, 2.8), (-.05, .015, .017, .064, 2.8), (-.13, .016, .016, .052, 2.6), (-.158, .018, .012, .03, 2.2)], m['sole'], cx=cx, name='ShoeSole')
    toe = ell(.05, .045, .028, cx, -.115, .042, m['white']); toe.rotation_euler = (.25, 0, 0)
    bpy.context.view_layer.objects.active = toe; bpy.ops.object.select_all(action='DESELECT'); toe.select_set(True); bpy.ops.object.transform_apply(rotation=True)
    parts = [up, sole, toe]
    # 側邊兩條白色斜線、鞋帶、鞋舌、鞋口
    for side in (-1, 1):
        for k in range(2):
            y0 = -.02 + k * .03
            parts.append(sweep([V(cx + side * .058, y0 - .03, .03), V(cx + side * .06, y0, .06), V(cx + side * .052, y0 + .02, .085)], [(.003, .007)] * 3, m['white'], R=8, n=3, up=(side, 0, 0), name='stripe'))
    for k in range(4):
        y = -.075 + k * .028; z = .095 + k * .01
        parts.append(rbox(.07, .009, .008, cx, y, z, m['white'], rx=-.35, r=.003, seg=2))
    parts.append(ell(.03, .03, .012, cx, .02, .125, m['blue'], rx=-.5))
    parts.append(ell(.034, .036, .01, cx, .045, .12, m['navy']))
    return join(parts, 'Shoe_' + ('L' if s > 0 else 'R'))

def build_hoodie_details(torso, m):
    parts = []
    # 衣襬滾邊、帽子（攤在脖子後面）、抽繩、拉鍊、口袋縫線、領口露出的白 T
    parts.append(loop(ring_on(torso, .772, .006), (.014, .01), m['hood2'], name='Hem'))
    hood = [(.085, -.05, 1.24), (.115, .02, 1.245), (.1, .1, 1.23), (.0, .14, 1.205), (-.1, .1, 1.23), (-.115, .02, 1.245), (-.085, -.05, 1.24)]
    parts.append(sweep(hood, [(.03, .022), (.04, .03), (.05, .042), (.058, .05), (.05, .042), (.04, .03), (.03, .022)], m['hood'], R=14, name='Hood'))
    parts.append(ell(.07, .03, .05, 0, .12, 1.15, m['hood2']))   # 帽子垂在背上的那片
    parts.append(ell(.055, .03, .04, 0, -.058, 1.205, m['shirt']))
    for s in (-1, 1):
        a, _ = front_pt(torso, s * .035, 1.19, .012); b, _ = front_pt(torso, s * .038, 1.12, .012); c, _ = front_pt(torso, s * .04, 1.07, .012)
        parts.append(sweep([a, b, c], [.0045, .0045, .0045], m['cord'], R=8, n=4, name='cord'))
        parts.append(rbox(.011, .011, .02, c.x, c.y, c.z - .006, m['zip'], r=.004))
    zp = [front_pt(torso, 0, z, .003)[0] for z in (.785, .88, .98, 1.08, 1.17)]
    parts.append(sweep(zp, [(.004, .007)] * 5, m['zip'], R=8, n=3, up=(0, -1, 0), name='zip'))
    p, n = front_pt(torso, 0, 1.15, .008); parts.append(rbox(.012, .006, .026, p.x + .006, p.y, p.z, m['zip'], r=.003))
    for s in (-1, 1):   # 口袋：斜的開口＋縫線
        pk = [front_pt(torso, s * x, z, .004)[0] for x, z in ((.06, .96), (.11, .9), (.14, .83))]
        parts.append(sweep(pk, [(.004, .004)] * 3, m['hood2'], R=6, n=3, name='pocket'))
    return join(parts, 'HoodieDetail')

# ---------- 配件（獨立物件，可以拆）----------
def build_cap(head, m):
    """棒球帽：前面兩片白、其他深藍、頂上鈕扣、魚的圖案、深藍帽簷"""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=64, ring_count=32)
    o = bpy.context.object
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.2], context='VERTS'); bm.to_mesh(o.data); bm.free()
    o.data.materials.append(m['navy']); o.data.materials.append(m['white'])
    for f in o.data.polygons:   # 前面兩片白色（依經度分，縫線是直的）
        c = f.center; f.material_index = 1 if (c.y < 0 and abs(math.atan2(c.x, -c.y)) < .72) else 0
    tilt = Matrix.Rotation(-.15, 4, 'X')   # 帽子微微往後戴，露出額頭
    for v in o.data.vertices:
        x, y, z = v.co; q = tilt @ Vector((x * .152, y * .161, z * .13)); v.co = q + Vector((0, .01, HC + .062))
    PARTS.append(o); bpy.ops.object.shade_smooth(); solid(o, .007, 1); subsurf(o, 1)
    parts = [o]
    top = max(v.co.z for v in o.data.vertices); parts.append(ell(.016, .016, .01, 0, .01, top - .002, m['navy']))
    rim = [v.co for v in o.data.vertices if v.co.y < -.12 and abs(v.co.x) < .03]
    zf = min(c.z for c in rim)
    # 帽簷：接在帽子前緣，往前伸、兩側往下彎
    Vs, F = [], []; Nn = 24
    for i in range(Nn + 1):
        a = -1.05 + 2.1 * i / Nn; d = Vector((math.sin(a), -math.cos(a), 0))
        inner = Vector((.15 * math.sin(a), -.158 * math.cos(a) + .008, 0)); L = .105 * max(.05, math.cos(a * 1.1)) ** .5
        outer = inner + d * L
        zi = zf + .003 - .03 * (1 - math.cos(a)); zo = zi - .006 - .02 * math.sin(a) ** 2
        Vs += [(inner.x, inner.y, zi), (outer.x, outer.y, zo)]
    for i in range(Nn): F.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    br = mesh_from(Vs, F, m['navy'], smooth=True, name='brim'); solid(br, .009, 0); subsurf(br, 1); parts.append(br)
    # 魚的圖案：平面魚形，貼到帽子前面
    fish = []
    for k in range(20):
        q = k / 20 * math.tau; fish.append((.03 * math.cos(q), .0, .013 * math.sin(q) * (1 - .3 * math.cos(q))))
    tail = [(.028, 0, .003), (.05, 0, .016), (.044, 0, 0), (.05, 0, -.016), (.028, 0, -.003)]
    for pts, nm in ((fish, 'fish'), (tail, 'tail')):
        me = bpy.data.meshes.new(nm); bm = bmesh.new()
        vs = [bm.verts.new(p) for p in pts]; bm.faces.new(vs); bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
        bm.to_mesh(me); bm.free()
        fo = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(fo); blib._assign(fo, m['navy'])
        fo.location = (-.008, -.2, zf + .07)
        bpy.context.view_layer.objects.active = fo; bpy.ops.object.select_all(action='DESELECT'); fo.select_set(True); bpy.ops.object.transform_apply(location=True)
        md = fo.modifiers.new('sw', 'SHRINKWRAP'); md.target = o; md.wrap_method = 'PROJECT'; md.use_project_y = True; md.use_negative_direction = True; md.use_positive_direction = True; md.offset = .0025
        bpy.ops.object.modifier_apply(modifier='sw'); solid(fo, .002); parts.append(fo)
    eye = ell(.0035, .002, .0035, 0, 0, 0, m['white']); p, n = front_pt(o, -.026, zf + .073, .005); eye.location = p
    parts.append(eye)
    return join(parts, 'Cap')

def build_bag(torso, m):
    """斜背包：右肩斜到左腰，深藍包身、掀蓋、白色魚標、扣環"""
    bx, by, bz, rz = .16, -.08, .82, -.55
    parts = [rbox(.19, .07, .14, 0, 0, 0, m['navy'], r=.03, seg=3), rbox(.194, .078, .075, 0, -.003, .036, m['navy2'], r=.025, seg=3),
             rbox(.036, .012, .036, 0, -.041, .0, m['zip'], r=.007)]
    # 白色小魚
    parts.append(ell(.028, .003, .011, -.025, -.043, .038, m['white'])); parts.append(ell(.01, .003, .01, .004, -.043, .038, m['white'], ry=.8))
    for o in parts:
        o.rotation_euler = (0, 0, rz); o.location = (bx, by, bz)
        bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
        bpy.ops.object.transform_apply(location=True, rotation=True)
    # 背帶：前面沿著胸口、後面沿著背
    fr = [V(-.12, .06, 1.215), V(-.13, -.02, 1.2)] + [front_pt(torso, x, z, .008)[0] for x, z in ((-.1, 1.13), (-.03, 1.04), (.05, .96), (.11, .9))] + [V(.13, -.09, .875)]
    parts.append(sweep(fr, [(.005, .022)] * len(fr), m['navy'], R=10, n=4, up=(0, -1, 0), name='strap_f'))
    bk = [V(-.12, .06, 1.215)] + [front_pt(torso, x, z, .008, back=True)[0] for x, z in ((-.08, 1.13), (.02, 1.02), (.12, .92))] + [V(.19, -.03, .87)]
    parts.append(sweep(bk, [(.005, .022)] * len(bk), m['navy'], R=10, n=4, up=(0, 1, 0), name='strap_b'))
    return join(parts, 'Bag')

def build_rod(m):
    """背後的釣竿：軟木握把、捲線器、深藍竿身、導線環"""
    a, b = V(.17, .16, .52), V(-.3, .2, 1.8)
    d = (b - a).normalized()
    parts = [sweep([a, a + d * .2], [.016, .014], m['cork'], R=12, n=2, name='grip'),
             sweep([a + d * .2, a + d * .5, b], [.009, .006, .0025], m['rod'], R=10, n=3, name='blank'),
             sweep([a - d * .02, a], [.018, .018], m['rod'], R=12, n=2, name='butt')]
    rp = a + d * .26 + Vector((0, .03, 0))
    parts.append(cyl2(.025, .02, rp.x, rp.y + .012, rp.z, m['reel'], 16, rx=1.5708))
    parts.append(sweep([a + d * .25, rp], [.004, .004], m['reel'], R=6, n=2, name='stem'))
    for k, t in enumerate((.65, .85, 1.05, 1.25)):
        p = a + d * t; parts.append(torus(.012 - k * .002, .0016, p.x, p.y + .012, p.z, m['reel'], rx=1.5708))
    return join(parts, 'FishingRod')

def build():
    reset(); blib._MATS.clear(); m = mats()
    head = build_head(m); face = build_face(head, m)
    hair = build_hair(head, m)
    face_o = join(face, 'Face')
    neck = build_neck(m)
    torso = build_torso(m); det = build_hoodie_details(torso, m)
    arms = {s: build_arm(s, m) for s in (-1, 1)}
    shorts = build_shorts(m)
    legs = {s: build_leg(s, m) for s in (-1, 1)}
    shoes = {s: build_shoe(s, m) for s in (-1, 1)}
    cap = build_cap(head, m); bag = build_bag(torso, m); rod = build_rod(m)
    # 命名、分組（之後綁骨架：頭、身體、左右手、左右腳分開）
    head = join([head, face_o], 'Head')
    Tm = Matrix.Translation((0, 0, 1.29)) @ Matrix.Scale(1.17, 4) @ Matrix.Translation((0, 0, -1.29))
    for o in (head, hair, cap): o.data.transform(Tm)
    armL = join([o for o in arms[1] if o.name.startswith(('Sleeve', 'Forearm', 'Watch'))], 'Arm_L'); armR = join([o for o in arms[-1] if o.name.startswith(('Sleeve', 'Forearm'))], 'Arm_R')
    legL = join(legs[1], 'Leg_L'); legR = join(legs[-1], 'Leg_R')
    body = join([torso, det, neck], 'Body')
    groups = {'Hero_Body': [head, hair, armL, armR, bpy.data.objects.get('Hand_L'), bpy.data.objects.get('Hand_R'), legL, legR],
              'Hero_Clothes': [body, shorts, shoes[1], shoes[-1]], 'Hero_Accessories': [cap, bag, rod]}
    root = bpy.data.objects.new('Hero_Root', None); bpy.context.scene.collection.objects.link(root)
    for cn, objs in groups.items():
        col = bpy.data.collections.new(cn); bpy.context.scene.collection.children.link(col)
        for o in objs:
            if not o or o.name not in bpy.data.objects: continue
            for c in list(o.users_collection): c.objects.unlink(o)
            col.objects.link(o); o.parent = root
    return root

def setup_render(W=640, H=900):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 64; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = W, H
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (.80, .86, .94, 1); bg.inputs['Strength'].default_value = .55
    try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 85
    for loc, en, size in (((1.6, -3.2, 3.0), 160, 2.5), ((-2.6, -2.2, 1.6), 55, 3), ((.5, 3.0, 2.6), 120, 2), ((0, -1, -1), 10, 4)):
        L = bpy.data.objects.new('Light', bpy.data.lights.new('Light', 'AREA')); sc.collection.objects.link(L); L.data.energy = en; L.data.size = size
        L.location = loc; L.rotation_euler = (Vector((0, 0, .9)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    # 地面陰影
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0)); g = bpy.context.object; g.name = 'Ground'
    gm = M('ground', '#cfd9e8', .9); g.data.materials.append(gm); g.is_shadow_catcher = True
    return cam

def shoot(cam, root, ang, path, closeup=False):
    root.rotation_euler = (0, 0, ang)
    if closeup:
        cam.data.lens = 85; cam.location = (0, -1.25, HC + .03); cam.rotation_euler = (math.radians(90), 0, 0)
    else:
        cam.data.lens = 85; cam.location = (0, -6.2, .9); cam.rotation_euler = (math.radians(89), 0, 0)
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    root = build()
    fc = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
    print('faces', fc)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + 'hero.blend')
    cam = setup_render()
    views = (('front', 0), ('front45', -.785), ('left', -1.5708), ('back', math.pi), ('back45', math.pi + .785), ('right', 1.5708))
    only = [a for a in sys.argv[1:]]
    for nm, a in views:
        if only and nm not in only: continue
        shoot(cam, root, a, OUT + f'hero_{nm}.png')
    if not only or 'face' in only:
        bpy.context.scene.render.resolution_x = bpy.context.scene.render.resolution_y = 640
        shoot(cam, root, -.35, OUT + 'hero_face.png', closeup=True)
