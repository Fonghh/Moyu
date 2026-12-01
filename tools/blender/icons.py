# 畫面按鈕的圖示（取代 emoji）：回城、背包、釣具箱、機車、浮標、鉛錘、路亞；跟物品圖同一套打光，256×256 透明背景
# 用法：MOYU_OUT=輸出資料夾 python3 icons.py [id ...]
import sys, os, importlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items
from items import rbox, ell, cyl2, loft, M, render_item, ITEMS, VIEW
from blib import *

def home():   # 回城：兩層樓的透天厝，紅色鐵捲門、遮雨棚、招牌
    wall = M('hw', '#efe3cc', .7); roof = M('hr', '#a8432f', .6); navy = M('hn', '#1f5a74', .5); win = M('hwin', '#9fc3d6', .2)
    rbox(1.0, .8, 1.3, 0, 0, .65, wall, r=.03)
    rbox(1.12, .9, .1, 0, 0, 1.33, roof, r=.03)
    rbox(.5, .03, .7, 0, -.41, .35, M('shut', '#b9bec2', .5, .3), r=.01)
    for k in range(9): rbox(.5, .035, .012, 0, -.42, .06 + k * .075, M('shl', '#8f9498', .5), r=.003)
    rbox(1.08, .3, .04, 0, -.52, .78, navy, rx=.35, r=.01)                 # 雨遮
    for sx in (-.25, .25): rbox(.3, .03, .26, sx, -.41, 1.05, win, r=.01); rbox(.34, .035, .03, sx, -.42, .9, M('sill', '#ffffff', .5), r=.005)
    rbox(.6, .04, .16, 0, -.43, .72 + .2, M('sign', '#b5452e', .4), r=.01) if False else None
    ell(.06, .06, .08, .42, -.45, .78, M('lan', '#d42a1e', .4, emit='#ff5533'))   # 紅燈籠
def bag():   # 背包：紅色帆布、前袋、肩帶、提把
    red = M('br', '#c0392b', .7); dk = M('bd', '#8e2a20', .7); zip_ = M('bz', '#2b2b2b', .4)
    rbox(.8, .45, 1.0, 0, 0, .5, red, r=.18, seg=5, sub=1)
    rbox(.6, .14, .42, 0, -.26, .3, dk, r=.1, seg=4, sub=1)
    rbox(.5, .02, .02, 0, -.34, .5, zip_, r=.005)
    torus(.16, .035, 0, 0, 1.0, dk, rx=1.5708)
    for sx in (-.22, .22): rbox(.1, .05, .9, sx, .25, .5, dk, r=.02)
def box():   # 釣具箱：紅色鐵盒、蓋子、提把、扣環
    red = M('tr', '#c8402f', .35, .3); st = M('ts', '#c9ccd0', .25, 1.)
    rbox(1.2, .6, .55, 0, 0, .28, red, r=.04)
    rbox(1.22, .62, .14, 0, 0, .62, M('tl', '#b23426', .35, .3), r=.04)
    for sx in (-.38, .38): rbox(.1, .04, .14, sx, -.32, .55, st, r=.01)
    for sx in (-.3, .3): cyl2(.03, .14, sx, 0, .75, st, 12)
    cyl2(.03, .62, 0, 0, .82, st, 12, ry=1.5708)
def scooter():   # 我的機車（用 scooter.py 的模型）
    import blib
    if 'scooter' in sys.modules: blib._MATS.clear(); importlib.reload(sys.modules['scooter'])   # 第二次以後重建（材質快取要先清）
    else: import scooter
def float_():   # 浮標：紅白兩色、天線
    ell(.22, .22, .3, 0, 0, .55, M('fr', '#e23b2e', .35, coat=.5)); ell(.22, .22, .18, 0, 0, .4, M('fw', '#f4f2ea', .35, coat=.5))
    cyl2(.025, .5, 0, 0, .95, M('fa', '#ffcf3a', .4), 10); cyl2(.02, .28, 0, 0, .1, M('fs', '#2b2b2b', .4), 8)
def sinker():   # 鉛錘：灰色淚滴形、上面的環
    lead = M('ld', '#6d7177', .45, .6)
    loft([(0, 0, .04, .04, 2), (.15, 0, .15, .15, 2), (.32, 0, .2, .2, 2), (.52, 0, .18, .18, 2), (.7, 0, .08, .08, 2), (.78, 0, .03, .03, 2)], 'z', lead)
    torus(.07, .015, 0, 0, .86, M('lr', '#b9bec3', .3, 1.), rx=1.5708)
def lure():   # 路亞：銀藍色小魚形、透明舌板、兩組三本鉤
    body = M('lb', '#5d8fc4', .25, .3, coat=.6); belly = M('lbe', '#e8eef2', .25, coat=.6); st = M('lh', '#c9ccd0', .25, 1.)
    loft([(-.6, .25, .03, .02, 2.2), (-.45, .25, .1, .07, 2.2), (-.1, .25, .14, .09, 2.2), (.25, .25, .12, .08, 2.2), (.45, .25, .07, .06, 2.2), (.55, .25, .03, .03, 2.2)], 'x', body)
    ell(.5, .07, .07, 0, 0, .19, belly)
    rbox(.14, .02, .1, .64, 0, .18, M('lip', '#dff3ff', .05, alpha=.5), ry=.6, r=.01)
    ell(.035, .02, .035, .44, -.07, .29, M('le', '#111111', .1)); ell(.035, .02, .035, .44, .07, .29, M('le', '#111111', .1))
    for x in (-.15, .25):
        cyl2(.008, .14, x, 0, .02, st, 6)
        for a in (0, 2.09, 4.19): cyl2(.006, .08, x + math.cos(a) * .03, math.sin(a) * .03, -.08, st, 6)

ICONS = {'home': home, 'bag': bag, 'box': box, 'scooter': scooter, 'float': float_, 'bottom': sinker, 'lure': lure}
ITEMS.update(ICONS)
VIEW.update({'scooter': (18, -50), 'lure': (25, -20), 'float': (12, -25), 'bottom': (12, -25)})
if __name__ == '__main__':
    for k in (sys.argv[1:] or list(ICONS)):
        render_item(k, 256, 256, 'icon_')
