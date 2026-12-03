# 主角（竹圍漁港釣魚玩家）：約 4 頭身、黏土感的休閒遊戲人物
# 做法：每一區（頭、頭髮、外套、短褲、鞋、帽子…）先用簡單形狀堆出輪廓，再 clay() 體素重建熔成一整塊、磨圓，
# 所以頭髮是一整團有分瓣的髮塊、外套和帽兜是一整塊布，不會有一片片貼上去的感覺；臉用簡單的 Q 版五官（大眼睛偏下、小嘴、腮紅）。
# 帽子、背包、釣竿是獨立物件。
# 用法：MOYU_OUT=輸出資料夾 python3 hero.py [front front45 left back back45 right face]
from shape import *

H0 = 1.33   # 頭的中心高度（全身約 1.6，加帽子約 1.66；頭高約 0.4 → 4 頭身）

VARIANT = {}   # 路人變化：{材質名: 色碼}，'_cap': 'fish'／'straw'（斗笠）／None，'_bag'、'_rod'：要不要背包、釣竿，'_long'：長髮

def Mh(name, hexs, *a, **k):
    """材質＋記住原本的色碼（匯出 glb 前寫回 Base Color，不然匯出器讀不到接在節點上的顏色）"""
    hexs = VARIANT.get(name, hexs)
    m = M(name, hexs, *a, **k); m['hex'] = hexs; return m

def straw_hat(m):
    """斗笠：寬寬的圓錐，戴在頭上"""
    st = Mh('straw', '#d6c088', .85)
    a = cyl2(.34, .13, 0, .01, H0 + .17, st, 32, r2=.02)
    b = cyl2(.2, .05, 0, .01, H0 + .12, st, 24)
    return join([a, b], 'Cap')

def mats():
    return dict(
        skin=Mh('skin', '#f7d9c4', .6), blush=Mh('blush', '#f4a9a0', .75), eye=Mh('eye', '#3b2b25', .25), shine=Mh('shine', '#ffffff', .2, emit='#ffffff'),
        brow=Mh('brow', '#4a3529', .6), lip=Mh('mouth', '#b8665c', .6),
        hair=Mh('hair', '#4a3529', .55),
        hood=Mh('hoodie', '#ece3d3', .9), hood2=Mh('hoodie_dark', '#ddd2bf', .9), shirt=Mh('shirt', '#f7f6f1', .85),
        navy=Mh('navy', '#2d3f72', .75), navy2=Mh('navy_light', '#3a5088', .75), white=Mh('white', '#f6f5f0', .6),
        blue=Mh('shoe_blue', '#4a6fbf', .6), sole=Mh('sole', '#f3f2ec', .7), zip=Mh('zipper', '#a39d90', .45),
        cork=Mh('cork', '#c9a272', .8), rod=Mh('rod', '#2b3a58', .35), reel=Mh('reel', '#b9c0c8', .35, .5),
    )

def head(m):
    """頭：麻糬形（臉頰稍寬、下巴圓），耳朵熔在一起"""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=48, ring_count=32)
    o = bpy.context.object
    for v in o.data.vertices:
        x, y, z = v.co; sx, sy, sz = .2, .188, .2
        if z < 0: sx *= 1 + .05 * math.sin(-z * math.pi); sz *= .92   # 臉頰下半鼓、下巴短
        if y > 0: sy *= 1.04
        v.co = (x * sx, y * sy, z * sz + H0)
    blib._assign(o, m['skin'])
    parts = [o]
    for s in (-1, 1):
        parts.append(ell(.028, .04, .052, s * .192, .012, H0 - .02, m['skin']))
    parts.append(sweep([V(0, .01, 1.0), V(0, .01, 1.1), V(0, .005, 1.2)], [.07, .066, .07], m['skin'], name='neck'))   # 脖子（不然頭和外套之間看得到縫）
    return clay(parts, 'Head', voxel=.005, smooth=6)

def face(hd, m):
    out = []
    for s in (-1, 1):
        ex, ez = s * .082, H0 - .045
        p, n = front_pt(hd, ex, ez); n = (n + V(0, -1, 0)).normalized()
        out.append(face_to(ell(.034, .013, .049, 0, 0, 0, m['eye'], seg=20), p - n * .004, n))   # 眼睛：直立橢圓（臉上只留眼睛和眉毛）
        out.append(face_to(ell(.012, .004, .016, 0, 0, 0, m['shine'], seg=12), p + n * .008 + V(-s * .009, 0, .019), n))   # 大亮點
        out.append(face_to(ell(.0055, .003, .0055, 0, 0, 0, m['shine'], seg=10), p + n * .007 + V(s * .011, 0, -.023), n))      # 小亮點
        bp = [front_pt(hd, ex + s * u * .022, ez + .078 + .004 * (1 - u * u), .003)[0] for u in (-1, 0, 1)]   # 短短的眉毛
        out.append(sweep(bp, [.004, .0055, .0035], m['brow'], R=8, n=3, name='brow'))
    return join(out, 'Face')

def hair(m):
    """頭髮：後腦一大團＋兩側＋前面五瓣瀏海＋耳前鬢角＋後頸三瓣，熔成一整團"""
    P = [ell(.205, .19, .19, 0, .03, H0 + .03, m['hair']),           # 後腦、頭頂
         ell(.16, .11, .1, 0, .07, H0 - .03, m['hair'])]            # 後腦下半（男生短髮，不要太低）
    for s in (-1, 1):
        P.append(ell(.07, .12, .1, s * .15, .0, H0 + .05, m['hair']))   # 兩側
        P.append(ell(.035, .035, .07, s * .182, -.075, H0 - .01, m['hair'], ry=s * .15))   # 鬢角
    for k, x in enumerate((-.12, -.065, -.005, .055, .115)):   # 瀏海：圓圓的一瓣瓣，尖端往下
        z = H0 + .08 - (.012 if k in (1, 3) else 0)
        P.append(ell(.045, .045, .065, x, -.15 + abs(x) * .25, z, m['hair'], rx=-.35, ry=-x * 2.5))
    if VARIANT.get('_long'):   # 長髮：後面和兩側垂到肩膀
        P.append(ell(.19, .13, .17, 0, .07, H0 - .12, m['hair']))
        for s in (-1, 1): P.append(ell(.07, .1, .16, s * .16, .01, H0 - .1, m['hair']))
    for k, x in enumerate((-.08, 0, .08)):   # 後頸
        P.append(ell(.05, .045, .045, x, .15, H0 - .085 + (.01 if k != 1 else 0), m['hair']))
    return clay(P, 'Hair', voxel=.006, smooth=10)

def hoodie(m):
    """外套：圓胖的身體、肩膀斜、袖子、攤在後頸的帽兜，熔成一整塊布"""
    T = loft_z([(.585, 0, .14, .2, 2.4), (.62, 0, .138, .198, 2.4), (.75, .0, .13, .186, 2.4), (.88, 0, .135, .192, 2.5),
                (.97, 0, .135, .196, 2.6), (1.02, .005, .12, .18, 2.4), (1.06, .01, .09, .13, 2.2), (1.08, .01, .07, .085, 2)], m['hood'], name='torso')
    hem = ring_on(T, .6, .004)
    P = [T, ell(.07, .07, .07, .17, 0, .97, m['hood']), ell(.07, .07, .07, -.17, 0, .97, m['hood'])]   # 肩膀圓圓的
    sleeves = {}
    for s in (-1, 1):
        sl = clay([sweep([V(s * .16, .0, .99), V(s * .2, .0, .97), V(s * .232, -.004, .87), V(s * .246, -.012, .77)], [.066, .066, .062, .062], m['hood'], R=16, name='sleeve')], 'Sleeve', voxel=.006, smooth=6)
        cf = loop([V(s * .246, -.012, .775) + V(math.cos(q) * .062, math.sin(q) * .062, 0) for q in [k / 20 * math.tau for k in range(20)]], (.014, .018), m['hood2'], name='cuff')
        sleeves[s] = join([sl, cf], 'Sleeve_' + ('L' if s > 0 else 'R'))
    hood = [(.1, -.06, 1.07), (.14, .03, 1.08), (.11, .12, 1.07), (0, .16, 1.05), (-.11, .12, 1.07), (-.14, .03, 1.08), (-.1, -.06, 1.07)]
    P.append(sweep(hood, [.045, .055, .065, .07, .065, .055, .045], m['hood'], R=14, name='hood'))
    P.append(ell(.1, .05, .08, 0, .15, .98, m['hood']))   # 帽兜垂在背上
    body = clay(P, 'Hoodie', voxel=.006, smooth=8)
    det = [loop(hem, (.016, .012), m['hood2'], name='hem'), ell(.07, .05, .045, 0, -.07, 1.06, m['shirt'])]
    for s in (-1, 1):
        a, _ = front_pt(body, s * .04, 1.05, .01); b, _ = front_pt(body, s * .043, .97, .012); c, _ = front_pt(body, s * .045, .92, .012)
        det.append(sweep([a, b, c], [.006, .006, .006], m['white'], R=8, n=4, name='cord'))
        det.append(ell(.009, .009, .012, c.x, c.y, c.z - .01, m['white']))
        pk = [front_pt(body, s * x, z, .003)[0] for x, z in ((.07, .8), (.12, .74), (.15, .68))]   # 口袋開口
        det.append(sweep(pk, [.005, .005, .005], m['hood2'], R=6, n=3, name='pocket'))
    zp = [front_pt(body, 0, z, .002)[0] for z in (.62, .75, .88, 1.0)]
    det.append(sweep(zp, [(.004, .007)] * 4, m['zip'], R=8, n=3, up=(0, -1, 0), name='zip'))
    return body, join(det, 'HoodieDetail'), sleeves

def arms_hands(m):
    out = []
    for s in (-1, 1):
        fa = sweep([V(s * .246, -.012, .79), V(s * .25, -.016, .72), V(s * .252, -.018, .68)], [.042, .04, .038], m['skin'], name='fore')
        hb = ell(.04, .05, .052, s * .252, -.02, .645, m['skin'])   # 圓圓的手
        th = ell(.02, .022, .028, s * .236, -.058, .66, m['skin'], rx=.4)   # 大拇指
        out.append(clay([fa, hb, th], 'Hand_' + ('L' if s > 0 else 'R'), voxel=.004, smooth=6))
        if s > 0: out.append(loop([V(s * .25, -.016, .735) + V(math.cos(q) * .043, math.sin(q) * .043, 0) for q in [k / 16 * math.tau for k in range(16)]], (.01, .007), m['navy'], name='Watch'))
    return out

def shorts_legs(m):
    sh = clay([loft_z([(.5, .004, .125, .185, 2.4), (.56, .004, .135, .195, 2.4), (.62, .004, .13, .19, 2.4)], m['navy'], name='pelvis')], 'Shorts', voxel=.006, smooth=6)
    out = [sh]
    for s in (-1, 1):
        sl = clay([sweep([V(s * .09, .0, .6), V(s * .1, -.002, .48), V(s * .104, -.004, .4)], [.1, .1, .098], m['navy'], R=18, name='sleg')], 'sleg', voxel=.006, smooth=6)
        sc = loop([V(s * .104, -.004, .405) + V(math.cos(q) * .1, math.sin(q) * .1, 0) for q in [k / 24 * math.tau for k in range(24)]], (.014, .011), m['navy2'], name='scuff')
        sm = sweep([V(s * .2, .0, .58), V(s * .203, -.002, .5), V(s * .2, -.004, .42)], [.004] * 3, m['navy2'], R=6, n=3, name='seam')
        out.append(join([sl, sc, sm], 'ShortLeg_' + ('L' if s > 0 else 'R')))
        # 腿分成大腿（到膝蓋）和小腿（膝蓋球熔在小腿上），膝蓋才彎得了
        leg = sweep([V(s * .1, .0, .43), V(s * .1, .003, .29)], [.058, .057], m['skin'], R=16, name='leg')
        out.append(clay([leg], 'Leg_' + ('L' if s > 0 else 'R'), voxel=.005, smooth=4))
        shin = sweep([V(s * .1, .003, .3), V(s * .1, .0, .16)], [.057, .05], m['skin'], R=16, name='shin')
        out.append(clay([shin, ell(.057, .057, .057, s * .1, .003, .29, m['skin'])], 'Shin_' + ('L' if s > 0 else 'R'), voxel=.005, smooth=4))
        out.append(clay([sweep([V(s * .1, 0, .2), V(s * .1, 0, .09)], [.06, .058], m['white'], R=16, name='sock')], 'Sock_' + ('L' if s > 0 else 'R'), voxel=.005, smooth=4))
    return out

def shoe(s, m):
    cx = s * .102
    up = loft_y([(.09, .07, .04, .05, 2.2), (.07, .078, .066, .068, 2.4), (.0, .08, .07, .076, 2.6), (-.07, .068, .058, .078, 2.6),
                 (-.13, .056, .042, .07, 2.4), (-.165, .05, .028, .055, 2.2), (-.18, .046, .012, .032, 2)], m['blue'], cx=cx, name='up')
    tongue = ell(.04, .05, .02, cx, .0, .15, m['blue'], rx=-.5)
    upper = clay([up, tongue], 'ShoeUpper', voxel=.005, smooth=6)
    sole = clay([loft_y([(.1, .02, .02, .056, 2.6), (.05, .02, .022, .076, 2.8), (-.07, .02, .022, .084, 2.8), (-.16, .022, .02, .068, 2.6), (-.19, .025, .015, .04, 2.2)], m['sole'], cx=cx, name='sole')], 'ShoeSole', voxel=.005, smooth=6)
    toe = clay([ell(.07, .06, .04, cx, -.14, .055, m['white'], rx=.25)], 'Toe', voxel=.004, smooth=4)
    P = [upper, sole, toe]
    for side in (-1, 1):
        P.append(sweep([V(cx + side * .075, -.06, .045), V(cx + side * .079, -.02, .075), V(cx + side * .07, .02, .1)], [(.004, .01)] * 3, m['white'], R=8, n=3, up=(side, 0, 0), name='stripe'))
    for k in range(3):
        P.append(rbox(.085, .012, .01, cx, -.085 + k * .035, .12 + k * .012, m['white'], rx=-.35, r=.004, seg=2))
    return join(P, 'Shoe_' + ('L' if s > 0 else 'R'))

def cap(hd, m):
    """棒球帽：圓頂（前兩片白、其他深藍）、頂上鈕扣、魚的圖案、深藍帽簷"""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=56, ring_count=18)
    o = bpy.context.object; blib._assign(o, m['navy'])
    tilt = Matrix.Rotation(-.18, 4, 'X')
    for v in o.data.vertices:
        x, y, z = v.co; z = max(z, -.25); v.co = tilt @ Vector((x * .222, y * .232, z * .17)) + Vector((0, .02, H0 + .085))
    btn = ell(.022, .022, .014, 0, 0, 0, m['navy'])
    crown = o; crown.name = 'CapCrown'; bpy.ops.object.shade_smooth()   # 不重建網格，分色才會沿著經線直直的
    crown.data.materials.append(m['white'])
    for f in crown.data.polygons:
        c = f.center - Vector((0, .02, H0 + .085)); f.material_index = 1 if (c.y < 0 and abs(math.atan2(c.x, -c.y)) < .7 and c.z > -.03) else 0
    top = max(v.co.z for v in crown.data.vertices); btn.location = (0, .0, top - .003); apply_tf(btn)
    rim = [v.co for v in crown.data.vertices if v.co.y < -.15 and abs(v.co.x) < .03]; zf = min(c.z for c in rim)
    Vs, F = [], []; Nn = 24
    for i in range(Nn + 1):
        a = -1.05 + 2.1 * i / Nn; d = Vector((math.sin(a), -math.cos(a), 0))
        inner = Vector((.215 * math.sin(a), -.225 * math.cos(a) + .02, 0)); L = .13 * max(.05, math.cos(a * 1.1)) ** .5
        outer = inner + d * L; zi = zf + .006 - .03 * (1 - math.cos(a)); zo = zi - .01 - .02 * math.sin(a) ** 2
        Vs += [(inner.x, inner.y, zi), (outer.x, outer.y, zo)]
    for i in range(Nn): F.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    br = mesh_from(Vs, F, m['navy'], smooth=True, name='brim'); solid(br, .014, 0); subsurf(br, 1)
    parts = [crown, btn, br]
    # 魚的圖案（凸起的刺繡感）
    fish = [(.04 * math.cos(q), 0, .018 * math.sin(q) * (1 - .3 * math.cos(q))) for q in [k / 20 * math.tau for k in range(20)]]
    tail = [(.036, 0, .004), (.066, 0, .022), (.058, 0, 0), (.066, 0, -.022), (.036, 0, -.004)]
    for pts in (fish, tail):
        me = bpy.data.meshes.new('logo'); bm = bmesh.new()
        vs = [bm.verts.new(p) for p in pts]; bm.faces.new(vs); bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True); bm.to_mesh(me); bm.free()
        fo = bpy.data.objects.new('logo', me); bpy.context.scene.collection.objects.link(fo); blib._assign(fo, m['navy'])
        fo.location = (-.01, -.3, zf + .085); apply_tf(fo)
        md = fo.modifiers.new('sw', 'SHRINKWRAP'); md.target = crown; md.wrap_method = 'PROJECT'; md.use_project_y = True; md.use_negative_direction = True; md.use_positive_direction = True; md.offset = .003
        bpy.context.view_layer.objects.active = fo; bpy.ops.object.modifier_apply(modifier='sw'); solid(fo, .003); parts.append(fo)
    p, n = front_pt(crown, -.033, zf + .09, .007); parts.append(ell(.005, .003, .005, p.x, p.y, p.z, m['white']))
    return join(parts, 'Cap')

def bag(hoodie_o, m):
    """斜背包：右肩斜到左腰，圓圓的深藍包身、掀蓋、白色小魚"""
    bx, by, bz, rz = .19, -.1, .63, -.55
    body = clay([rbox(.2, .08, .15, 0, 0, 0, m['navy'], r=.035, seg=3)], 'bagbody', voxel=.005, smooth=4)
    flap = clay([rbox(.205, .088, .08, 0, -.003, .04, m['navy2'], r=.03, seg=3)], 'bagflap', voxel=.005, smooth=4)
    parts = [body, flap, ell(.03, .004, .012, -.025, -.048, .04, m['white']), ell(.011, .004, .011, .006, -.048, .04, m['white'], ry=.8),
             rbox(.035, .012, .035, 0, -.046, .0, m['zip'], r=.008)]
    for o in parts: o.rotation_euler = (0, 0, rz); o.location = (bx, by, bz); apply_tf(o)
    fr = [V(-.15, .05, 1.05), V(-.16, -.04, 1.03)] + [front_pt(hoodie_o, x, z, .01)[0] for x, z in ((-.12, .95), (-.04, .85), (.06, .76), (.13, .69))] + [V(.16, -.12, .67)]
    parts.append(sweep(fr, [(.007, .026)] * len(fr), m['navy'], R=10, n=4, up=(0, -1, 0), name='strap_f'))
    bk = [V(-.15, .05, 1.05)] + [front_pt(hoodie_o, x, z, .01, back=True)[0] for x, z in ((-.1, .95), (.03, .83), (.15, .72))] + [V(.25, -.05, .66)]
    parts.append(sweep(bk, [(.007, .026)] * len(bk), m['navy'], R=10, n=4, up=(0, 1, 0), name='strap_b'))
    return join(parts, 'Bag')

def rod(m):
    a, b = V(.2, .2, .42), V(-.3, .24, 1.75)
    d = (b - a).normalized()
    parts = [sweep([a, a + d * .22], [.02, .018], m['cork'], R=12, n=2, name='grip'),
             sweep([a + d * .22, a + d * .5, b], [.011, .007, .003], m['rod'], R=10, n=3, name='blank'),
             sweep([a - d * .025, a], [.022, .022], m['rod'], R=12, n=2, name='butt')]
    rp = a + d * .28 + Vector((0, .035, 0))
    parts.append(cyl2(.03, .024, rp.x, rp.y + .014, rp.z, m['reel'], 16, rx=1.5708))
    parts.append(sweep([a + d * .27, rp], [.005, .005], m['reel'], R=6, n=2, name='stem'))
    for k, t in enumerate((.65, .85, 1.05, 1.25)):
        p = a + d * t; parts.append(torus(.014 - k * .002, .002, p.x, p.y + .014, p.z, m['reel'], rx=1.5708))
    return join(parts, 'FishingRod')

def build():
    reset(); blib._MATS.clear(); m = mats()
    hd = head(m); fc = face(hd, m); hr = hair(m)
    hb, hdet, sleeves = hoodie(m)
    hands = arms_hands(m)
    lower = shorts_legs(m)
    shoes = [shoe(s, m) for s in (-1, 1)]
    ck = VARIANT.get('_cap', 'fish')
    cp = cap(hd, m) if ck == 'fish' else straw_hat(m) if ck == 'straw' else None
    bg = bag(hb, m) if VARIANT.get('_bag', True) else None
    rd = rod(m) if VARIANT.get('_rod', True) else None
    groups = {'Hero_Body': [hd, fc, hr] + hands + [o for o in lower if o.name.startswith(('Leg', 'Shin', 'Sock'))],
              'Hero_Clothes': [hb, hdet, sleeves[1], sleeves[-1]] + [o for o in lower if not o.name.startswith(('Leg', 'Shin', 'Sock'))] + shoes,
              'Hero_Accessories': [cp, bg, rd]}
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
    bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (.80, .86, .94, 1); bg.inputs['Strength'].default_value = .6
    try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera')); sc.collection.objects.link(cam); sc.camera = cam
    for loc, en, size in (((1.6, -3.2, 3.0), 170, 3), ((-2.6, -2.2, 1.6), 60, 3), ((.5, 3.0, 2.6), 120, 2), ((0, -1, -1), 10, 4)):
        L = bpy.data.objects.new('Light', bpy.data.lights.new('Light', 'AREA')); sc.collection.objects.link(L); L.data.energy = en; L.data.size = size
        L.location = loc; L.rotation_euler = (Vector((0, 0, .9)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0)); g = bpy.context.object; g.name = 'Ground'
    g.data.materials.append(M('ground', '#cfd9e8', .9)); g.is_shadow_catcher = True
    return cam

def shoot(cam, root, ang, path, closeup=False):
    root.rotation_euler = (0, 0, ang); cam.data.lens = 85
    if closeup: cam.location = (0, -1.5, H0 + .02); cam.rotation_euler = (math.radians(90), 0, 0)
    else: cam.location = (0, -6.2, .88); cam.rotation_euler = (math.radians(89.5), 0, 0)
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    root = build()
    print('faces', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'))
    bpy.ops.wm.save_as_mainfile(filepath=OUT + 'hero.blend')
    cam = setup_render()
    only = sys.argv[1:]
    for nm, a in (('front', 0), ('front45', -.785), ('left', -1.5708), ('back', math.pi), ('back45', math.pi + .785), ('right', 1.5708)):
        if not only or nm in only: shoot(cam, root, a, OUT + f'hero_{nm}.png')
    if not only or 'face' in only:
        bpy.context.scene.render.resolution_x = bpy.context.scene.render.resolution_y = 640
        shoot(cam, root, -.35, OUT + 'hero_face.png', closeup=True)
