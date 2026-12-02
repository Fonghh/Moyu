# 人物：主角（深藍白魚帽、米色連帽外套、深藍短褲、斜背包）和店家老闆
# 頭、身體、左右手、左右腳分開（原點在關節），遊戲裡用程式擺動做走路、釣魚、騎車的動作。顏色直接用材質（不烘焙），面數很少
# 用法：MOYU_OUT=輸出資料夾 python3 character.py [preview] [角色 ...]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from items import rbox, ell, cyl2, M
from blib import *
import blib
DEC = .3

def join_part(objs, name, pivot):
    """把一組零件合成一個物件，原點設在關節"""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    ob = bpy.context.object; ob.name = name
    md = ob.modifiers.new('dc', 'DECIMATE'); md.ratio = DEC; bpy.ops.object.modifier_apply(modifier='dc')   # 減面：手機上 5 個人一起畫
    bpy.context.scene.cursor.location = pivot
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    return ob

def build(o):
    reset(); blib._MATS.clear()
    skin = M('skin', o.get('skin', '#f1c9a5'), .6); hair = M('hair', o.get('hair', '#2e231d'), .7)
    top = M('top', o['top'], .85); top2 = M('top2', o.get('top2', o['top']), .8); bottom = M('bottom', o['bottom'], .8)
    navy = M('navy', '#1f3a5f', .6); white = M('white', '#f4f3ee', .6); dark = M('dark', '#1a1a1a', .3); shoeM = M('shoe', o.get('shoe', '#f2f2ee'), .5)
    parts = {}
    def grab(fn):
        n0 = len(PARTS); fn(); return PARTS[n0:]
    # ---- 腳（原點在髖關節）----
    for side, sx in (('legL', .09), ('legR', -.09)):
        def leg(sx=sx):
            if o.get('boots'):
                cyl2(.06, .34, sx, 0, .17, M('boot', o['boots'], .4), 16)
                rbox(.12, .2, .07, sx, -.03, .035, M('boot', o['boots'], .4), r=.03)
            else:
                rbox(.11, .2, .08, sx, -.03, .04, shoeM, r=.035, seg=3)
                rbox(.112, .08, .03, sx, -.1, .055, navy, r=.01)
                cyl2(.045, .07, sx, 0, .115, white, 12)
            cyl2(.043, .28, sx, 0, .28, skin, 12)
            cyl2(.07, .24, sx, 0, .52, bottom, 14)
        parts[side] = join_part(grab(leg), side, (sx, 0, .62))
    # ---- 身體（原點在腰）----
    def body():
        rbox(.31, .18, .14, 0, 0, .66, bottom, r=.05, seg=3)
        rbox(.34, .2, .4, 0, 0, .86, top, r=.08, seg=4, sub=1)
        cyl2(.05, .08, 0, 0, 1.08, skin, 12)
        if o.get('hood', True): ell(.15, .07, .07, 0, .1, 1.03, top2)
        rbox(.012, .01, .34, 0, -.1, .86, M('zip', '#8a8070', .4), r=.003)
        if o.get('bag'):   # 斜背包：帶子從左肩斜到右腰
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -.105, .88)); s = bpy.context.object; s.scale = (.045, .01, .5); s.rotation_euler = (0, -.75, 0)
            bpy.ops.object.transform_apply(scale=True, rotation=True); blib._assign(s, navy)
            rbox(.17, .07, .11, .1, -.13, .7, navy, r=.025, seg=3)
            ell(.035, .006, .016, .1, -.168, .71, white)   # 包包上的白色魚標
        if o.get('apron'):
            rbox(.2, .016, .2, 0, -.104, .93, M('apron', o['apron'], .7), r=.02)   # 胸前
            rbox(.33, .016, .3, 0, -.112, .66, M('apron', o['apron'], .7), r=.02, rx=-.06)   # 下襬
            rbox(.03, .01, .2, -.1, -.105, 1.0, M('apron', o['apron'], .7), r=.005); rbox(.03, .01, .2, .1, -.105, 1.0, M('apron', o['apron'], .7), r=.005)
        if o.get('vest'):
            for sx in (-.1, .1): rbox(.13, .21, .3, sx, -.005, .88, M('vest', o['vest'], .8), r=.03); rbox(.08, .02, .06, sx, -.11, .9, M('pocket', '#4b5d3a', .8), r=.01)
    parts['body'] = join_part(grab(body), 'body', (0, 0, .62))
    # ---- 手（原點在肩膀）----
    for side, sx in (('armL', .21), ('armR', -.21)):
        def arm(sx=sx):
            cyl2(.052, .2, sx, 0, .9, top, 12)
            torus(.05, .014, sx, 0, .8, navy if o.get('cuff', True) else top)
            cyl2(.04, .18, sx, 0, .71, skin, 12)
            ell(.045, .04, .05, sx, 0, .6, skin)
        parts[side] = join_part(grab(arm), side, (sx, 0, 1.0))
    # ---- 頭（原點在脖子）----
    def head():
        ell(.16, .15, .17, 0, 0, 1.25, skin, seg=28)
        for sx in (-.158, .158): ell(.025, .02, .035, sx, .0, 1.24, skin)
        ell(.168, .158, .15, 0, .015, 1.29, hair, seg=24)
        if o.get('cap') in (None, 'chef'): ell(.13, .05, .05, 0, -.12, 1.34, hair)   # 瀏海（戴帽子的被帽子蓋住）
        # 臉：大眼睛＋亮點、眉毛、小嘴、腮紅
        for sx in (-.06, .06):
            ell(.03, .012, .038, sx, -.142, 1.235, dark, rx=.15); ell(.011, .006, .011, sx + .01, -.152, 1.25, white)
            if not o.get('cap'): rbox(.045, .006, .01, sx, -.145, 1.3, hair, rz=(-.15 if sx > 0 else .15), r=.003)   # 戴帽子的眉毛被帽簷蓋住
            ell(.025, .004, .014, sx * 1.5, -.13, 1.185, M('blush', '#f0a6a0', .6))
        ell(.03, .006, .008, 0, -.152, 1.165, M('mouth', '#8a3a30', .5))
        ell(.012, .01, .01, 0, -.158, 1.205, skin)
        cap = o.get('cap')
        if cap == 'fish':   # 深藍帽身、白色前片、魚的圖案
            ell(.172, .165, .125, 0, .01, 1.33, navy, seg=24); ell(.17, .16, .122, 0, -.012, 1.335, white, seg=24)
            ell(.17, .15, .016, 0, -.16, 1.29, navy, rx=.18)
            ell(.045, .006, .02, 0, -.168, 1.39, navy); ell(.016, .005, .016, .05, -.166, 1.39, navy, rz=.6)
        elif cap == 'sun':   # 遮陽斗笠
            cyl2(.3, .02, 0, 0, 1.36, M('straw', '#d8c48a', .8), 24); cyl2(.13, .12, 0, 0, 1.36, M('straw', '#d8c48a', .8), 20, r2=.08)
        elif cap == 'chef':
            cyl2(.15, .2, 0, 0, 1.34, white, 20); ell(.18, .18, .1, 0, 0, 1.55, white)
        elif cap == 'towel':
            ell(.175, .165, .1, 0, .01, 1.36, M('towel', '#e9e4d8', .9)); rbox(.34, .03, .04, 0, -.13, 1.33, M('towel', '#e9e4d8', .9), r=.01)
        elif cap == 'cap':
            ell(.172, .165, .12, 0, .01, 1.34, M('capc', o.get('capCol', '#3a5f3a'), .7), seg=24); ell(.17, .15, .016, 0, -.16, 1.3, M('capc', o.get('capCol', '#3a5f3a'), .7), rx=.18)
        if o.get('glasses'):
            for sx in (-.06, .06): torus(.034, .005, sx, -.15, 1.235, dark, rx=1.5708)
    parts['head'] = join_part(grab(head), 'head', (0, 0, 1.1))
    return parts

CHARS = {
    'hero': dict(top='#e6d6bb', top2='#dccbad', bottom='#253652', cap='fish', bag=True),
    'npc_market': dict(top='#e9a8a8', bottom='#3c4a5c', cap='towel', apron='#2f6fb8', boots='#2f6fb8', skin='#e6b48f', hood=False, cuff=False),
    'npc_restaurant': dict(top='#f4f3ee', bottom='#2b2b2b', cap='chef', apron='#f4f3ee', hood=False, cuff=False, skin='#e8bb95'),
    'npc_tackle': dict(top='#d9d2c0', bottom='#4a4a3a', cap='cap', capCol='#3f5f3a', vest='#6b7d4a', glasses=True, hood=False, hair='#8a8a86', skin='#dcaa82'),
    'npc_slot': dict(top='#c0392b', bottom='#2b2b33', cap=None, hood=False, hair='#3a2618', cuff=False),
}
if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != 'preview']
    for k in (args or list(CHARS)):
        parts = build(CHARS[k])
        if 'preview' in sys.argv:
            sc = bpy.context.scene
            sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
            sc.render.resolution_x, sc.render.resolution_y = 900, 600; sc.render.film_transparent = False
            w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
            w.node_tree.nodes['Background'].inputs['Color'].default_value = (.78, .84, .92, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = .9
            # 三個角度：正面、45 度、側面（複製兩份轉過去）
            import mathutils
            objs = list(parts.values())
            for dx, rot in ((0, .8), (1.0, 1.5708)):
                for ob in objs:
                    c = ob.copy(); c.data = ob.data; sc.collection.objects.link(c)
                    c.matrix_world = mathutils.Matrix.Translation((dx, 0, 0)) @ mathutils.Matrix.Rotation(rot, 4, 'Z') @ ob.matrix_world
            for ob in objs: ob.location.x -= 1.0
            cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
            cam.data.type = 'ORTHO'; cam.data.ortho_scale = 3.4; cam.location = (0, -6, .85); cam.rotation_euler = (math.radians(90), 0, 0)
            for loc, en in (((2, -4, 4), 600), ((-3, -2, 2), 200), ((0, 3, 3), 250)):
                L = bpy.data.objects.new('L', bpy.data.lights.new('L', 'AREA')); sc.collection.objects.link(L); L.data.energy = en; L.data.size = 3
                L.location = loc; L.rotation_euler = (Vector((0, 0, .8)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = OUT + f'char_{k}.png'; bpy.ops.render.render(write_still=True); print('rendered', k)
        else:
            bpy.ops.object.select_all(action='DESELECT')
            for ob in parts.values(): ob.select_set(True)
            bpy.ops.export_scene.gltf(filepath=OUT + f'{k}.glb', export_format='GLB', use_selection=True, export_apply=True, export_texcoords=False)
            print('exported', k, sum(len(ob.data.polygons) for ob in parts.values()), 'faces')
