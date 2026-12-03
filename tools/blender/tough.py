# 角色試做：港邊酷哥（黑色背心、墨鏡、刺刺的黑短髮、深灰藍工作短褲、黑手錶、項鍊、黑白球鞋）
# 跟主角同一套黏土做法（shape.py 的 sweep／loft_z／clay），約 4 頭身；臉上只有墨鏡＋眉毛
# 用法：MOYU_OUT=輸出資料夾 python3 tough.py [front front45 left back back45 right face]
from shape import *
import hero
from hero import H0, Mh

def mats():
    return dict(
        skin=Mh('skin', '#ebc3a0', .55), hair=Mh('hair', '#17171b', .45), brow=Mh('brow', '#17171b', .6),
        tank=Mh('tank', '#1d1d22', .85), tank2=Mh('tank_rib', '#2a2a30', .85),
        shorts=Mh('shorts', '#3b4356', .85), shorts2=Mh('shorts_dark', '#2f3647', .85), belt=Mh('belt', '#1a1a1c', .5), buckle=Mh('buckle', '#9a9ea4', .3, .6),
        lens=Mh('lens', '#1e2228', .08), frame=Mh('frame', '#111114', .3), cord=Mh('cord', '#2a1f18', .6), pend=Mh('pendant', '#8a7a5a', .35, .5),
        watch=Mh('watch', '#141416', .35), white=Mh('white', '#f4f4f0', .6), blue=Mh('shoe_blue', '#2c2d33', .55), sole=Mh('sole', '#f2f2ec', .7),
        navy=Mh('navy', '#2c2d33', .6), navy2=Mh('navy_light', '#3a3b42', .6),
    )

def hair(m):
    """刺刺的黑短髮：先蓋住整個頭頂（像主角的頭髮），上面一撮撮短短往上、往後翹的軟尖，前面瀏海往上撥；兩側剃短"""
    P = [ell(.21, .196, .19, 0, .025, H0 + .035, m['hair']), ell(.17, .12, .11, 0, .07, H0 - .06, m['hair'])]
    for s in (-1, 1): P.append(ell(.05, .12, .09, s * .165, .0, H0 + .03, m['hair']))   # 兩側貼著頭
    import random as _r; _r.seed(4)
    for k in range(16):   # 頭頂的短尖瓣，往後上方翹
        u, v = _r.uniform(-.13, .13), _r.uniform(-.13, .1)
        base = V(u, v, H0 + .17 - (u * u + v * v) * 1.5)
        tip = base + V(u * .35 + _r.uniform(-.02, .02), .05 + v * .2, .07 + _r.uniform(0, .03))
        P.append(sweep([base, (base + tip) / 2, tip], [.05, .034, .01], m['hair'], R=10, n=3, name='spike'))
    for k, (x, ln, side) in enumerate(((-.11, .05, -.03), (-.06, .085, -.01), (-.01, .065, .02), (.045, .095, .03), (.1, .055, .04))):   # 瀏海往上撥（長短、方向不一樣，不要像一排牙齒）
        base = V(x, -.155 + abs(x) * .25, H0 + .075); tip = base + V(side, -.035 + ln * .2, ln)
        P.append(sweep([base, base * .5 + tip * .5 + V(0, -.012, 0), tip], [.05, .034, .009], m['hair'], R=10, n=3, name='fringe'))
    return clay(P, 'Hair', voxel=.006, smooth=12)

def face(hd, m):
    """墨鏡（兩片圓角鏡片＋鼻樑＋鏡腳到耳朵）、往下壓的濃眉"""
    out = []
    for s in (-1, 1):
        ex, ez = s * .08, H0 - .055
        p, n = front_pt(hd, ex, ez); n = (n + V(0, -1, 0)).normalized()
        lens = face_to(rbox(.105, .016, .078, 0, 0, 0, m['lens'], r=.028, seg=3), p + n * .012, n); out.append(lens)
        out.append(face_to(rbox(.115, .012, .088, 0, 0, 0, m['frame'], r=.032, seg=3), p + n * .006, n))
        hp, hn = front_pt(hd, s * .12, ez + .015)
        out.append(sweep([p + n * .01 + V(s * .055, 0, .022), hp + hn * .012, V(s * .2, .02, ez + .01), V(s * .195, .07, ez - .01)], [.005] * 4, m['frame'], R=6, n=3, name='temple'))
        # 眉毛：粗、內側往下壓（酷）
        bp = [front_pt(hd, ex + s * u * .032, ez + .075 - .014 * (1 - u) * .5, .004)[0] for u in (-1, 0, 1)]
        out.append(sweep(bp, [(.007, .006), (.009, .007), (.006, .005)], m['brow'], R=8, n=3, name='brow'))
    out.append(sweep([front_pt(hd, -.027, H0 - .035, .016)[0], front_pt(hd, 0, H0 - .03, .02)[0], front_pt(hd, .027, H0 - .035, .016)[0]], [.008] * 3, m['frame'], R=6, n=3, name='bridge'))
    return join(out, 'Face')

def tank_top(m):
    """黑色背心：身體比主角壯一點、肩膀露出來（背心肩帶細），領口挖低露出胸口"""
    T = loft_z([(.58, 0, .14, .2, 2.4), (.66, 0, .135, .19, 2.4), (.8, 0, .14, .2, 2.5), (.92, 0, .15, .215, 2.6),
                (.99, .0, .14, .2, 2.5), (1.03, .01, .1, .13, 2.2), (1.05, .01, .07, .085, 2)], m['tank'], name='tank')
    hem = ring_on(T, .6, .004)
    body = clay([T], 'Hoodie', voxel=.006, smooth=6)
    det = [loop(hem, (.012, .009), m['tank2'], name='hem'),
           ell(.075, .05, .07, 0, -.1, 1.0, m['skin']),   # 領口露出的胸口
           clay([sweep([V(0, .01, 1.0), V(0, .012, 1.1), V(0, .01, 1.18)], [.09, .078, .072], m['skin'], name='neck'), ell(.12, .07, .05, 0, .02, 1.05, m['skin'])], 'neck', voxel=.005, smooth=5)]   # 粗一點的脖子＋斜方肌
    # 項鍊：繩子繞脖子一圈、胸前一個小墜子
    pts = [V(math.cos(a) * .085, math.sin(a) * .075 + .005, 1.075 - .05 * max(0, -math.sin(a))) for a in [k / 24 * math.tau for k in range(24)]]
    det.append(loop(pts, .006, m['cord'], name='necklace'))
    det.append(cyl2(.016, .01, 0, -.086, 1.02, m['pend'], 12, rx=1.5708))
    return body, join(det, 'HoodieDetail')

def arms(m):
    """光著的手臂：上臂比較粗（有一點二頭肌）、圓圓的手；左手黑色方形手錶"""
    out = {}
    for s in (-1, 1):
        up = sweep([V(s * .16, .0, .99), V(s * .215, .0, .93), V(s * .238, -.004, .85), V(s * .248, -.012, .77), V(s * .252, -.016, .7)], [.075, .074, .064, .05, .043], m['skin'], R=16, name='arm')
        dl = ell(.08, .08, .075, s * .185, 0, .975, m['skin'])   # 肩膀（三角肌）熔進手臂
        hb = ell(.042, .052, .055, s * .252, -.02, .645, m['skin']); th = ell(.021, .023, .029, s * .235, -.058, .66, m['skin'], rx=.4)
        out[s] = [clay([up, dl, hb, th], 'Hand_' + ('L' if s > 0 else 'R'), voxel=.004, smooth=6)]
        if s > 0:
            out[s].append(join([loop([V(s * .25, -.016, .71) + V(math.cos(q) * .044, math.sin(q) * .044, 0) for q in [k / 16 * math.tau for k in range(16)]], (.012, .008), m['watch'], name='band'),
                                rbox(.02, .05, .05, s * .296, -.016, .71, m['watch'], r=.01)], 'Watch'))
    return out

def cargo_shorts(m):
    """工作短褲：到膝蓋、兩側有立體口袋、黑皮帶＋銀扣"""
    sh = clay([loft_z([(.5, .004, .13, .19, 2.4), (.56, .004, .138, .198, 2.4), (.63, .004, .133, .193, 2.4)], m['shorts'], name='pelvis')], 'Shorts', voxel=.006, smooth=6)
    belt = loop(ring_on(sh, .615, .003), (.016, .006), m['belt'], name='belt')
    buckle = rbox(.05, .012, .032, 0, -.14, .615, m['buckle'], r=.006)
    out = [join([sh, belt, buckle], 'Shorts')]
    for s in (-1, 1):
        sl = clay([sweep([V(s * .09, .0, .6), V(s * .1, -.002, .46), V(s * .105, -.004, .36)], [.1, .1, .096], m['shorts'], R=18, name='sleg')], 'sleg', voxel=.006, smooth=6)
        pk = rbox(.03, .085, .1, s * .2, -.01, .48, m['shorts2'], r=.012)   # 側邊口袋
        fl = rbox(.034, .09, .025, s * .202, -.01, .535, m['shorts2'], r=.008)   # 口袋蓋
        hm = loop([V(s * .105, -.004, .365) + V(math.cos(q) * .098, math.sin(q) * .098, 0) for q in [k / 24 * math.tau for k in range(24)]], (.01, .008), m['shorts2'], name='hem')
        out.append(join([sl, pk, fl, hm], 'ShortLeg_' + ('L' if s > 0 else 'R')))
        leg = sweep([V(s * .105, .0, .4), V(s * .103, .003, .29)], [.06, .059], m['skin'], R=16, name='leg')   # 大腿／小腿分開（膝蓋會彎）
        out.append(clay([leg], 'Leg_' + ('L' if s > 0 else 'R'), voxel=.005, smooth=4))
        shin = sweep([V(s * .102, .003, .3), V(s * .1, .0, .16)], [.059, .05], m['skin'], R=16, name='shin')
        out.append(clay([shin, ell(.059, .059, .059, s * .102, .003, .29, m['skin'])], 'Shin_' + ('L' if s > 0 else 'R'), voxel=.005, smooth=4))
        out.append(clay([sweep([V(s * .1, 0, .17), V(s * .1, 0, .09)], [.058, .056], m['white'], R=16, name='sock')], 'Sock_' + ('L' if s > 0 else 'R'), voxel=.005, smooth=4))
    return out

def build():
    reset(); blib._MATS.clear(); hero.VARIANT = {}; m = mats()
    hd = hero.head(m); fc = face(hd, m); hr = hair(m)
    body, det = tank_top(m)
    ar = arms(m)
    lower = cargo_shorts(m)
    shoes = [hero.shoe(s, m) for s in (-1, 1)]
    groups = {'Hero_Body': [hd, fc, hr] + ar[1] + ar[-1] + [o for o in lower if o.name.startswith(('Leg', 'Shin', 'Sock'))],
              'Hero_Clothes': [body, det] + [o for o in lower if not o.name.startswith(('Leg', 'Shin', 'Sock'))] + shoes}
    root = bpy.data.objects.new('Hero_Root', None); bpy.context.scene.collection.objects.link(root)
    for cn, objs in groups.items():
        col = bpy.data.collections.new(cn); bpy.context.scene.collection.children.link(col)
        for o in objs:
            if not o or o.name not in bpy.data.objects: continue
            for c in list(o.users_collection): c.objects.unlink(o)
            col.objects.link(o); o.parent = root
    return root

def export():
    """綁骨架、做動畫（跟主角共用，多一個雙手抱胸的待機 Cross），匯出 assets/chars/haozi.glb"""
    import hero_rig
    build(); hero_rig.decimate(target=4500, floor=200)   # NPC 面數少一點（總預算 5MB）
    arm = hero_rig.rig(); hero_rig.anims(arm)
    fw, cyc, S = hero_rig.fw, hero_rig.cyc, math.sin
    hero_rig.action(arm, 'Cross', 90, {   # 雙手抱胸、重心換腳、頭左右看
        'arm_L': cyc(90, lambda t: ((fw(1.25), 0, -.75), None), 2), 'arm_R': cyc(90, lambda t: ((fw(1.15), 0, .8), None), 2),
        'chest': cyc(90, lambda t: ((-.04, 0, .03 * S(t)), None)), 'hips': cyc(90, lambda t: ((0, 0, .04 * S(t)), None)),
        'head': cyc(90, lambda t: ((-.05, .25 * S(t), 0), None))})
    for mt in bpy.data.materials:
        if 'hex' not in mt: continue
        bs = mt.node_tree.nodes['Principled BSDF']; inp = bs.inputs['Base Color']
        for lk in list(inp.links): mt.node_tree.links.remove(lk)
        inp.default_value = (*blib.lin(mt['hex']), 1)
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects:
        if o.type in ('MESH', 'ARMATURE'): o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=OUT + 'haozi.glb', export_format='GLB', use_selection=True, export_texcoords=False, export_animations=True, export_animation_mode='ACTIONS')
    print('exported haozi', os.path.getsize(OUT + 'haozi.glb'))

if __name__ == '__main__' and 'export' in sys.argv: export(); sys.exit(0)
if __name__ == '__main__':
    root = build()
    print('faces', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'))
    bpy.ops.wm.save_as_mainfile(filepath=OUT + 'tough.blend')
    cam = hero.setup_render()
    only = sys.argv[1:]
    for nm, a in (('front', 0), ('front45', -.785), ('left', -1.5708), ('back', math.pi), ('back45', math.pi + .785), ('right', 1.5708)):
        if not only or nm in only: hero.shoot(cam, root, a, OUT + f'tough_{nm}.png')
    if not only or 'face' in only:
        bpy.context.scene.render.resolution_x = bpy.context.scene.render.resolution_y = 640
        hero.shoot(cam, root, -.35, OUT + 'tough_face.png', closeup=True)
