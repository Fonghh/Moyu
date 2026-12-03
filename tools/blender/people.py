# 路人和老釣客：用主角同一套做法（hero.py 的 VARIANT 換衣服顏色、髮型、帽子），做成低面數「一個蒙皮網格」的版本
# 每個零件的材質顏色烤成頂點顏色、整塊綁在骨頭上（權重 1），全部合成一個網格 → 遊戲裡一個人只要一次繪製
# 用法：MOYU_OUT=輸出資料夾 python3 people.py   → people_0.glb … people_5.glb
from shape import *
import hero, hero_rig

VARS = [
    dict(hoodie='#f2b5c4', hoodie_dark='#e3a0b1', navy='#5b6b8a', navy_light='#6b7b9a', hair='#2a1f1a', shoe_blue='#e9e4dc', _long=1, _cap=None, _bag=False, _rod=False),   # 年輕女生
    dict(hoodie='#7a9bb8', hoodie_dark='#6a89a5', navy='#4a4a48', navy_light='#5a5a58', hair='#3a3a38', shoe_blue='#5a5048', _cap=None, _bag=False, _rod=False),   # 大叔
    dict(hoodie='#f4f2ec', hoodie_dark='#e4e0d6', navy='#8a2f2f', navy_light='#9a3f3f', hair='#1e1a18', shoe_blue='#2f2f33', _bag=False, _rod=False),   # 學生（紅帽）
    dict(hoodie='#c58bd1', hoodie_dark='#b47ac0', navy='#5a4a6a', navy_light='#6a5a7a', hair='#5a4535', shoe_blue='#d9d2c8', _long=1, _cap=None, _bag=True, _rod=False),   # 阿姨
    dict(hoodie='#d9cfa8', hoodie_dark='#c9bf98', navy='#6b6458', navy_light='#7b7468', hair='#bdbab4', skin='#e8bf9c', shoe_blue='#4a4038', _cap='straw', _bag=False, _rod=False),   # 阿公（斗笠）
    dict(hoodie='#9fb58a', hoodie_dark='#8fa57a', navy='#4a5a3a', navy_light='#5a6a4a', hair='#5a5a58', skin='#e2b48f', shoe_blue='#3a3a30', _cap='straw', _bag=False, _rod=False),   # 老釣客
]

def to_skinned(arm):
    objs = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm]
    for o in objs:
        bone = o.parent_bone; mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; apply_tf(o)
        me = o.data; ca = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
        cols = [(*blib.lin(mt['hex']), 1) if mt and 'hex' in mt else (1, 1, 1, 1) for mt in me.materials] or [(1, 1, 1, 1)]
        for poly in me.polygons:
            c = cols[min(poly.material_index, len(cols) - 1)]
            for li in poly.loop_indices: ca.data[li].color = c
        vg = o.vertex_groups.new(name=bone); vg.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
        me.materials.clear()
    p = join(objs, 'Person')
    mt = bpy.data.materials.new('person'); mt.use_nodes = True; nt = mt.node_tree
    bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = .75
    an = nt.nodes.new('ShaderNodeVertexColor'); an.layer_name = 'Col'; nt.links.new(an.outputs['Color'], bs.inputs['Base Color'])
    p.data.materials.append(mt)
    p.parent = arm; md = p.modifiers.new('arm', 'ARMATURE'); md.object = arm
    return p

if __name__ == '__main__':
    only = [int(a) for a in sys.argv[1:] if a.isdigit()]
    for k, v in enumerate(VARS):
        if only and k not in only: continue
        hero.VARIANT = v
        hero.build()
        hero_rig.decimate(target=800, floor=30, keep=())
        arm = hero_rig.rig(); hero_rig.anims(arm)
        p = to_skinned(arm)
        for a in list(bpy.data.actions):   # 路人只要走路、待機、坐著釣魚（檔案小一點）
            if a.name not in ('Idle', 'Walk', 'SitFish'): bpy.data.actions.remove(a)
        bpy.ops.object.select_all(action='DESELECT'); p.select_set(True); arm.select_set(True)
        bpy.ops.export_scene.gltf(filepath=OUT + f'people_{k}.glb', export_format='GLB', use_selection=True, export_texcoords=False, export_animations=True, export_animation_mode='ACTIONS')
        print('exported', k, len(p.data.polygons), os.path.getsize(OUT + f'people_{k}.glb'))
