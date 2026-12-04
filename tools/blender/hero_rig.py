# 主角骨架＋動畫，匯出遊戲用的 glb（assets/chars/hero.glb）
# 骨架很簡單（跟 Magic Rift 一樣的做法）：root、hips、chest、head、arm_L/R、thigh_L/R，零件整塊跟著骨頭動（不用權重）
# 動畫：Idle 待機、Walk 走、Run 跑、Cast 拋竿、Hold 拿竿等魚、Reel 收線、Cheer 舉魚、Sit 騎車、Wave 招手（店家）、Eat 吃東西
# 用法：MOYU_OUT=輸出資料夾 python3 hero_rig.py [preview]
from shape import *
import hero

FPS = 30
SIT_RZ = float(os.environ.get('SIT_RZ', '.35'))   # 騎車時手臂往外張的角度（握在手把兩端）
BONES = {   # 名字: (關節位置, 父骨頭)
    'root': ((0, 0, 0), None), 'hips': ((0, 0, .56), 'root'), 'chest': ((0, 0, .7), 'hips'), 'head': ((0, 0, 1.1), 'chest'),
    'arm_L': ((.19, 0, .99), 'chest'), 'arm_R': ((-.19, 0, .99), 'chest'), 'thigh_L': ((.1, 0, .56), 'hips'), 'thigh_R': ((-.1, 0, .56), 'hips'),
    'shin_L': ((.1, 0, .29), 'thigh_L'), 'shin_R': ((-.1, 0, .29), 'thigh_R'),   # 膝蓋
}
ATTACH = {   # 零件掛在哪根骨頭
    'head': ('Head', 'Face', 'Hair', 'Cap'), 'chest': ('Hoodie', 'HoodieDetail', 'Bag', 'FishingRod'),
    'arm_L': ('Sleeve_L', 'Hand_L', 'Watch'), 'arm_R': ('Sleeve_R', 'Hand_R'), 'hips': ('Shorts',),
    'thigh_L': ('ShortLeg_L', 'Leg_L'), 'thigh_R': ('ShortLeg_R', 'Leg_R'),
    'shin_L': ('Shin_L', 'Sock_L', 'Shoe_L'), 'shin_R': ('Shin_R', 'Sock_R', 'Shoe_R'),
}

def decimate(target=9000, floor=500, keep=('Cap', 'Face')):
    ms = [o for o in bpy.data.objects if o.type == 'MESH']
    big = [o for o in ms if len(o.data.polygons) > max(min(300, floor * 4), floor) and o.name not in keep]   # 帽子分色、眼睛不減
    small = sum(len(o.data.polygons) for o in ms if o not in big); bigN = sum(len(o.data.polygons) for o in big)
    r = max(.012 if floor >= 100 else .002, (target - small) / max(1, bigN))
    for o in big:
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        md = o.modifiers.new('dc', 'DECIMATE'); md.ratio = min(1, max(r, floor / len(o.data.polygons))); bpy.ops.object.modifier_apply(modifier='dc')   # 小零件至少留 500 面
    print('decimate ratio', round(r, 3), [o.name for o in big])
    return sum(len(o.data.polygons) for o in ms)

def rig():
    root = bpy.data.objects['Hero_Root']
    for o in list(root.children):
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    bpy.data.objects.remove(root)
    ad = bpy.data.armatures.new('HeroRig'); arm = bpy.data.objects.new('HeroRig', ad); bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    for nm, (p, par) in BONES.items():
        b = ad.edit_bones.new(nm); b.head = p; b.tail = (p[0], p[1], p[2] + .1); b.roll = 0
        if par: b.parent = ad.edit_bones[par]
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.update()
    for bn, names in ATTACH.items():
        for nm in names:
            o = bpy.data.objects.get(nm)
            if not o: print('missing part', nm); continue
            mw = o.matrix_world.copy(); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = bn
            bpy.context.view_layer.update(); o.matrix_world = mw
    for pb in arm.pose.bones: pb.rotation_mode = 'XYZ'
    return arm

def fw(a): return -a   # 往前擺 a 弧度（垂著的手腳往前）＝繞 X 轉 -a

def action(arm, name, n, keys, loop=True):
    """keys：{骨頭: [(第幾格, (rx, ry, rz) 或 None, 位移z 或 None), ...]}"""
    act = bpy.data.actions.new(name); arm.animation_data.action = act
    for pb in arm.pose.bones: pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)
    for bn in BONES:   # 沒指定的骨頭也打上原始姿勢，動作之間不會殘留
        if bn not in keys: keys[bn] = [(1, (0, 0, 0), 0), (n, (0, 0, 0), 0)]
        elif not any(lz is not None for _, _, lz in keys[bn]): keys[bn] = keys[bn] + [(1, None, 0), (n, None, 0)]
    for bn, ks in keys.items():
        pb = arm.pose.bones[bn]
        for f, rot, lz in ks:
            if rot is not None: pb.rotation_euler = rot; pb.keyframe_insert('rotation_euler', frame=f)
            if lz is not None: pb.location = (0, lz, 0); pb.keyframe_insert('location', frame=f)   # 骨頭的 Y 是往上
    act.use_fake_user = True
    tr = arm.animation_data.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, 1, act); tr.mute = True
    arm.animation_data.action = None
    return act

def cyc(n, fn, steps=8):
    """把一個週期函式取樣成關鍵格（最後一格＝第一格，可以無縫循環）"""
    return [(round(1 + n * k / steps), *fn(k / steps * math.tau)) for k in range(steps + 1)]

def anims(arm):
    arm.animation_data_create()
    S = math.sin
    # 待機：呼吸、手微微晃、頭偶爾歪
    action(arm, 'Idle', 60, {
        'chest': cyc(60, lambda t: ((.03 * S(t), 0, 0), None)), 'hips': cyc(60, lambda t: (None, -.004 * (1 - math.cos(t)))),
        'arm_L': cyc(60, lambda t: ((fw(.04 * S(t)), 0, -.06), None)), 'arm_R': cyc(60, lambda t: ((fw(-.04 * S(t)), 0, .06), None)),
        'head': cyc(60, lambda t: ((.02 * S(t), 0, .04 * S(t * .5 + 1)), None))})
    # 走路：大腿 ±0.5、手反向擺、身體上下彈、胸口微扭
    action(arm, 'Walk', 24, {
        'thigh_L': cyc(24, lambda t: ((fw(.5 * S(t)), 0, 0), None), 16), 'thigh_R': cyc(24, lambda t: ((fw(-.5 * S(t)), 0, 0), None), 16),
        'shin_L': cyc(24, lambda t: ((fw(-(.08 + .6 * max(0, math.cos(t - .4)))), 0, 0), None), 16), 'shin_R': cyc(24, lambda t: ((fw(-(.08 + .6 * max(0, math.cos(t + math.pi - .4)))), 0, 0), None), 16),
        'arm_L': cyc(24, lambda t: ((fw(-.45 * S(t)), 0, -.08), None)), 'arm_R': cyc(24, lambda t: ((fw(.45 * S(t)), 0, .08), None)),
        'hips': cyc(24, lambda t: ((0, .06 * S(t), 0), .022 * abs(math.cos(t)))), 'chest': cyc(24, lambda t: ((.04, -.1 * S(t), 0), None)),
        'head': cyc(24, lambda t: ((0, .05 * S(t), 0), None))})
    # 跑步（照參考圖）：整個人往前傾、頭也往前，重心落在前腳；步伐大、手臂大幅前後擺；每步重心上下彈一次
    action(arm, 'Run', 16, {
        'thigh_L': cyc(16, lambda t: ((fw(1.1 * S(t) + .3), 0, 0), None), 16), 'thigh_R': cyc(16, lambda t: ((fw(-1.1 * S(t) + .3), 0, 0), None), 16),
        'shin_L': cyc(16, lambda t: ((fw(-(.25 + 1.45 * max(0, math.cos(t - .5)) ** .8)), 0, 0), None), 16), 'shin_R': cyc(16, lambda t: ((fw(-(.25 + 1.45 * max(0, math.cos(t + math.pi - .5)) ** .8)), 0, 0), None), 16),
        'arm_L': cyc(16, lambda t: ((fw(-1.2 * S(t) + .15), 0, -.3), None), 16), 'arm_R': cyc(16, lambda t: ((fw(1.2 * S(t) + .15), 0, .3), None), 16),
        'hips': cyc(16, lambda t: ((.16, .2 * S(t), .07 * math.cos(t)), .085 * abs(math.cos(t)) - .035), 16),   # 骨盆跟著腳左右轉、側傾
        'chest': cyc(16, lambda t: ((.3 + .06 * abs(math.cos(t)), -.22 * S(t), .04 * S(t)), None), 16),
        'head': cyc(16, lambda t: ((-.04 + .04 * abs(math.cos(t)), .1 * S(t), 0), None), 16)})
    # 拋竿：右手往後舉過頭 → 往前甩 → 停在前面（不循環）
    action(arm, 'Cast', 30, {
        'arm_R': [(1, (fw(.9), 0, .1), None), (9, (fw(2.7), 0, .15), None), (14, (fw(1.6), 0, .1), None), (18, (fw(.9), 0, .05), None), (30, (fw(1.0), 0, .05), None)],
        'arm_L': [(1, (fw(.8), 0, -.35), None), (9, (fw(.5), 0, -.2), None), (18, (fw(.9), 0, -.35), None), (30, (fw(.8), 0, -.35), None)],
        'chest': [(1, (0, 0, 0), None), (9, (-.12, -.3, 0), None), (16, (.14, .18, 0), None), (30, (.05, 0, 0), None)],
        'head': [(1, (0, 0, 0), None), (9, (-.1, .1, 0), None), (18, (.05, 0, 0), None), (30, (0, 0, 0), None)]}, loop=False)
    # 拿竿等魚：雙手在前面握竿，輕輕呼吸
    action(arm, 'Hold', 60, {
        'arm_R': cyc(60, lambda t: ((fw(1.0 + .03 * S(t)), 0, .05), None)), 'arm_L': cyc(60, lambda t: ((fw(.85 + .03 * S(t)), 0, -.35), None)),
        'chest': cyc(60, lambda t: ((.03 + .02 * S(t), 0, 0), None)), 'head': cyc(60, lambda t: ((.08, .05 * S(t * .5), 0), None))})
    # 收線：身體往後仰、手一抖一抖
    action(arm, 'Reel', 12, {
        'arm_R': cyc(12, lambda t: ((fw(1.1 + .1 * S(t)), 0, .05), None), 4), 'arm_L': cyc(12, lambda t: ((fw(.95 + .12 * S(t + 1.5)), 0, -.3), None), 4),
        'chest': cyc(12, lambda t: ((-.15 + .03 * S(t), .04 * S(t), 0), None), 4), 'hips': cyc(12, lambda t: ((-.05, 0, 0), None), 4),
        'thigh_L': cyc(12, lambda t: ((fw(-.15), 0, 0), None), 4), 'thigh_R': cyc(12, lambda t: ((fw(.2), 0, 0), None), 4)})
    # 舉魚：右手高舉、開心地彈跳
    action(arm, 'Cheer', 30, {
        'arm_R': cyc(30, lambda t: ((fw(2.75), 0, .2 + .08 * S(t)), None)), 'arm_L': cyc(30, lambda t: ((fw(.4), 0, -.5 - .1 * S(t)), None)),
        'hips': cyc(30, lambda t: (None, .03 * abs(S(t)))), 'head': cyc(30, lambda t: ((-.1, 0, .1 * S(t)), None)), 'chest': cyc(30, lambda t: ((-.05, 0, .05 * S(t)), None))})
    # 騎車：坐著、雙手往前握龍頭
    action(arm, 'Sit', 30, {
        'thigh_L': cyc(30, lambda t: ((fw(1.4), 0, -.1), None), 2), 'thigh_R': cyc(30, lambda t: ((fw(1.4), 0, .1), None), 2),
        'shin_L': cyc(30, lambda t: ((fw(-1.3), 0, 0), None), 2), 'shin_R': cyc(30, lambda t: ((fw(-1.3), 0, 0), None), 2),   # 小腿垂下來踩在踏板上
        'arm_L': cyc(30, lambda t: ((fw(1.42), 0, SIT_RZ), None), 2), 'arm_R': cyc(30, lambda t: ((fw(1.42), 0, -SIT_RZ), None), 2),   # 手往前、往兩邊張開握手把
        'chest': cyc(30, lambda t: ((.22, 0, 0), None), 2), 'head': cyc(30, lambda t: ((-.12, 0, 0), None), 2)})
    # 坐著釣魚（老釣客）：坐姿＋雙手握竿
    action(arm, 'SitFish', 60, {
        'thigh_L': cyc(60, lambda t: ((fw(1.45), 0, -.12), None), 2), 'thigh_R': cyc(60, lambda t: ((fw(1.45), 0, .12), None), 2),
        'shin_L': cyc(60, lambda t: ((fw(-1.4), 0, 0), None), 2), 'shin_R': cyc(60, lambda t: ((fw(-1.4), 0, 0), None), 2),
        'arm_R': cyc(60, lambda t: ((fw(1.0 + .04 * S(t)), 0, .05), None)), 'arm_L': cyc(60, lambda t: ((fw(.85 + .04 * S(t)), 0, -.35), None)),
        'chest': cyc(60, lambda t: ((.12 + .02 * S(t), 0, 0), None)), 'head': cyc(60, lambda t: ((.1, .06 * S(t * .5), 0), None))})
    # 招手（店家打招呼）
    action(arm, 'Wave', 30, {
        'arm_R': cyc(30, lambda t: ((fw(2.5), 0, .35 + .3 * S(t)), None)), 'arm_L': cyc(30, lambda t: ((fw(.1), 0, -.08), None)),
        'head': cyc(30, lambda t: ((0, 0, .08), None)), 'chest': cyc(30, lambda t: ((0, .05 * S(t), 0), None))})
    # 吃東西：左手端盤子在胸前，右手把食物送到嘴邊、咬一口、放下，頭跟著點、嚼的時候一點一點
    def bite(t):   # 0→1→0：舉到嘴邊停一下再放下
        u = (t / math.tau) % 1
        return 0 if u > .62 else (math.sin(min(1, u / .22) * math.pi / 2) if u < .4 else math.cos((u - .4) / .22 * math.pi / 2))
    action(arm, 'Eat', 40, {
        'arm_R': cyc(40, lambda t: ((fw(1.15 + .85 * bite(t)), 0, .05 - .8 * bite(t)), None), 20),
        'arm_L': cyc(40, lambda t: ((fw(1.05), 0, -.25), None), 2),
        'head': cyc(40, lambda t: ((.1 + .14 * bite(t) + (.05 * abs(S(t * 4)) if bite(t) == 0 else 0), 0, 0), None), 20),
        'chest': cyc(40, lambda t: ((.06 + .05 * bite(t), 0, 0), None), 20)})

def preview(arm):
    sc = bpy.context.scene
    cam = hero.setup_render(560, 800)
    shots = [('Idle', 1), ('Walk', 7), ('Run', 5), ('Cast', 9), ('Cast', 18), ('Hold', 1), ('Reel', 4), ('Cheer', 8), ('Sit', 1), ('Wave', 8), ('Eat', 1), ('Eat', 13)]
    if os.environ.get('SHOTS'): shots = [(x.split(':')[0], int(x.split(':')[1])) for x in os.environ['SHOTS'].split(',')]
    for k, (an, f) in enumerate(shots):
        arm.animation_data.action = bpy.data.actions[an]; sc.frame_set(f)
        a = float(os.environ.get('ANG', '-.7')); cam.data.lens = 85; cam.location = (math.sin(a) * -6.2 * -1, -math.cos(a) * 6.2, .88); cam.rotation_euler = (math.radians(89.5), 0, a)
        sc.render.filepath = OUT + f'pose_{k}_{an}.png'; bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    hero.build()
    print('faces after decimate', decimate())
    arm = rig(); anims(arm)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + 'hero_rig.blend')
    if 'preview' in sys.argv: preview(arm)
    else:
        for mt in bpy.data.materials:   # 顏色寫回 Base Color（匯出器讀不到接在節點上的顏色）
            if 'hex' not in mt: continue
            bs = mt.node_tree.nodes['Principled BSDF']; inp = bs.inputs['Base Color']
            for lk in list(inp.links): mt.node_tree.links.remove(lk)
            inp.default_value = (*blib.lin(mt['hex']), 1)
        bpy.ops.object.select_all(action='DESELECT')
        for o in bpy.data.objects:
            if o.type in ('MESH', 'ARMATURE'): o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=OUT + 'hero.glb', export_format='GLB', use_selection=True, export_texcoords=False,
                                  export_animations=True, export_animation_mode='ACTIONS', export_apply=False)
        print('exported', os.path.getsize(OUT + 'hero.glb'))
