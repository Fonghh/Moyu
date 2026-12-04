# 港口貓咪：跟主角同一套黏土做法（shape.py），大頭圓臉、大眼睛、白色口鼻和胸口、虎斑條紋
# 身體、頭、尾巴、四隻腳分開（原點在關節），遊戲裡用程式擺動作；顏色依材質名字在遊戲裡換（fur 主色、fur2 白色部分、stripe 條紋）
# 用法：MOYU_OUT=輸出資料夾 python3 cat.py [preview]   → cat.glb（preview：三種花色的渲染圖）
from shape import *

def Mc(name, hexs, rough=.7, **k):
    m = M(name, hexs, rough, **k); m['hex'] = hexs; return m

def pivot(objs, name, p):
    o = join([x for x in objs if x], name)
    bpy.context.scene.cursor.location = p
    bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    return o

def build(col=('#e8a050', '#f7efe4', '#c7783a')):
    reset(); blib._MATS.clear()
    fur, fur2, stripe = Mc('fur', col[0], .85), Mc('fur2', col[1], .85), Mc('stripe', col[2], .85)
    eye, shine, nose, pink = Mc('eye', '#2a2018', .2), Mc('shine', '#ffffff', .2), Mc('nose', '#e88a8a', .5), Mc('pink', '#f2b0b0', .6)
    # ---- 身體：圓圓的身體＋白色胸口、背上條紋 ----
    body = clay([ell(.115, .2, .105, 0, .02, .2, fur), ell(.1, .09, .1, 0, -.12, .23, fur), ell(.1, .09, .095, 0, .14, .2, fur)], 'body', voxel=.006, smooth=6)
    chest = clay([ell(.07, .06, .075, 0, -.175, .22, fur2), ell(.08, .16, .05, 0, -.02, .135, fur2)], 'chest', voxel=.005, smooth=4)
    st = [ell(.112, .02, .035, 0, y, .272, stripe, rx=.1) for y in (-.06, .03, .12)]
    Body = pivot([body, chest] + st, 'Body', (0, 0, .2))
    # ---- 頭：大頭、圓臉頰、尖耳朵（粉紅耳朵內側）、白色口鼻、大眼睛 ----
    hd = clay([ell(.122, .108, .104, 0, -.24, .345, fur), ell(.06, .05, .05, -.055, -.28, .31, fur), ell(.06, .05, .05, .055, -.28, .31, fur)], 'head', voxel=.005, smooth=6)
    parts = [hd]
    for s in (-1, 1):
        parts.append(clay([cyl2(.045, .07, s * .065, -.235, .43, fur, 12, r2=.006, ry=s * .3)], 'ear', voxel=.004, smooth=2))
        parts.append(cyl2(.028, .05, s * .062, -.255, .425, pink, 10, r2=.004, ry=s * .3))
    muz = clay([ell(.035, .03, .028, -.022, -.325, .305, fur2), ell(.035, .03, .028, .022, -.325, .305, fur2), ell(.03, .02, .02, 0, -.32, .285, fur2)], 'muzzle', voxel=.003, smooth=3)
    parts.append(muz)
    p, n = front_pt(hd, 0, .325, .002); parts.append(ell(.012, .008, .008, p.x, p.y - .006, .325, nose))
    for s in (-1, 1):
        p, n = front_pt(hd, s * .045, .355); n = (n + V(0, -1, 0)).normalized()
        parts.append(face_to(ell(.02, .009, .026, 0, 0, 0, eye, seg=16), p - n * .002, n))
        parts.append(face_to(ell(.007, .003, .009, 0, 0, 0, shine, seg=10), p + n * .006 + V(-s * .005, 0, .01), n))
    parts += [ell(.05, .018, .012, s * .0, -.245, .425 + 0 * s, stripe) for s in (0,)]   # 額頭條紋
    Head = pivot(parts, 'Head', (0, -.17, .3))
    # ---- 尾巴：從屁股往上翹、尾端捲一點 ----
    tl = sweep([V(0, .19, .23), V(0, .27, .28), V(0, .3, .38), V(0, .27, .46)], [.028, .026, .024, .02], fur, R=10, name='tail')
    Tail = pivot([tl, ell(.024, .024, .03, 0, .27, .465, stripe)], 'Tail', (0, .19, .23))
    # ---- 腳：短短的、白色腳掌 ----
    legs = []
    for nm, x, y in (('Leg_FL', .055, -.12), ('Leg_FR', -.055, -.12), ('Leg_BL', .055, .14), ('Leg_BR', -.055, .14)):
        lg = clay([sweep([V(x, y, .17), V(x, y, .045)], [.032, .03], fur, R=10, name='leg'), ell(.033, .04, .026, x, y - .008, .03, fur2)], 'leg', voxel=.004, smooth=3)
        legs.append(pivot([lg], nm, (x, y, .17)))
    for o in [Body, Head, Tail] + legs: o.data.materials[0]   # 確認都有材質
    return [Body, Head, Tail] + legs

VARS = [('#e8a050', '#f7efe4', '#c7783a'), ('#9a9aa0', '#f4f2ee', '#6a6a72'), ('#2a2a2e', '#f4f2ee', '#2a2a2e')]

if __name__ == '__main__':
    if 'preview' in sys.argv:
        import hero
        for k, c in enumerate(VARS):
            objs = build(c)
            root = bpy.data.objects.new('Hero_Root', None); bpy.context.scene.collection.objects.link(root)
            for o in objs: o.parent = root
            cam = hero.setup_render(500, 420)
            root.rotation_euler = (0, 0, -.7); cam.data.lens = 85; cam.location = (0, -3.2, .3); cam.rotation_euler = (math.radians(88), 0, 0)
            bpy.context.scene.render.filepath = OUT + f'cat_{k}.png'; bpy.ops.render.render(write_still=True)
    else:
        objs = build()
        for mt in bpy.data.materials:
            if 'hex' not in mt: continue
            bs = mt.node_tree.nodes['Principled BSDF']; inp = bs.inputs['Base Color']
            for lk in list(inp.links): mt.node_tree.links.remove(lk)
            inp.default_value = (*blib.lin(mt['hex']), 1)
        CAP = {"Head": 1500, "Body": 800}   # 頭（眼睛）留多一點，腳和尾巴少（ratio 算三角面，四邊形算兩個）
        for o in objs:   # 減面（小東西不用太細）
            if len(o.data.polygons) > CAP.get(o.name, 260):
                bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
                md = o.modifiers.new('dc', 'DECIMATE'); md.ratio = CAP.get(o.name, 260) / len(o.data.polygons); bpy.ops.object.modifier_apply(modifier='dc')
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=OUT + 'cat.glb', export_format='GLB', use_selection=True, export_texcoords=False)
        print('exported cat', os.path.getsize(OUT + 'cat.glb'), sum(len(o.data.polygons) for o in objs))
