"""学院路校区 · Blender 4.5 只读落位核验。仅需 Blender 内置 Python 和 NumPy。

在交付目录执行
    blender -b -t 8 --disable-autoexec CUGB-Campus.blend --python-exit-code 1 \
        -P src/survey/footprints.py -- docs/footprints.tsv

表中数字键对应 data/site.json，另列施工用地、六个门点和若干无独立
建筑轮廓的实物。按 surface.json 的 inside、outside 划分底图统计口径。
模型分区另列南邻、小学和社区。状态只反映工程处理，不能从底图日期
推断建筑年代或施工进度。数据署名及许可见 docs/DATA.md。
© OpenStreetMap contributors · https://www.openstreetmap.org/copyright
ODbL 1.0 · https://opendatacommons.org/licenses/odbl/1-0/

通过 OSM way 属性联系父对象，以可渲染基础网格的世界坐标做平面投影。
保留投影至少 2 平方米的朝上面和斜面，取最低点高于门槛的部分。门槛
取候选面最高点的四分之一，限于 1.5 至 6 米，用于减少台阶与矮台基
干扰。保留挑檐、外廊、平台，开放内院可能留空。绿地和工地只取占地
最大的近地面。两类结果分开记录。

网格边长 0.10 米，按格心奇偶规则取并集。两侧均以格心算质心、面积、
交并比。偏距为工程与地图的平面质心距，正向沿工程 X、Y 轴。门点
另按表中门轴或外端柱中点核对。模型参考了同一底图，偏距仅指相对底图
的一致程度，不能作为独立实测误差。投影面积不代表建筑面积。

相邻组检查仅列平面交集至少 1 平方米的项。另检查 2、5、10、20、40 米
切面，限相邻面中上下形状相同的直棱柱。记下至少一层同时被占的格子
并集，单位平方米。屋檐、共享墙、玻璃封廊都可能交叠。网格采样与
未应用的修改器可能漏掉小构件，结果不能证明场景完全无碰撞。对偏距
大于 4 米、交并比低于 0.65 或组间交集占较小面积至少 25% 的建筑
标出提示以供复核。这些筛查值不代表合格线。
"""
from collections import Counter, defaultdict
from math import ceil, floor, hypot
from pathlib import Path
import csv
import json
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
STEP = .10
LEVELS = (2., 5., 10., 20., 40.)
PLOTS = (1279, 1815)
# urban.py 中广义校界南端的相邻社区，按与校外相同的简模处理。
ADJOINING = {134, 135, 142, 143, 684, 685, 695, *range(713, 720),
             *range(810, 814), *range(883, 888), *range(996, 1000),
             *range(1003, 1016), 1033, 1034}
# 宿主单独核验，不能把同址商户、地下用途当成独立地上楼房。
HOSTS = {334: 333, 532: 526, 1156: 1155, 1414: 830, 1415: 830, 1416: 1139, 1426: 1139}
CATEGORIES = [
    ('教学科研与办公', 'mainhall', [229]),
    ('教学科研与办公', 'school', [231, 232, 233, 412]),
    ('教学科研与办公', 'researchhall', [293]),
    ('教学科研与办公', 'academy', [294, 376, 377, 1280]),
    ('教学科研与办公', 'yifu', [301]),
    ('教学科研与办公', 'south', [392, 447]),
    ('教学科研与办公', 'civic', [375]),
    ('教学科研与办公', 'northeast', [444]),
    ('图书文化', 'library', [300]),
    ('图书文化', 'civic', [877]),
    ('体育场馆', 'gym', [228]),
    ('体育看台', 'stand', [1035]),
    ('公寓', 'residence19', [295]),
    ('公寓', 'residence18', [296]),
    ('公寓', 'residence17', [378]),
    ('公寓', 'residence12', [759, 876]),
    ('公寓', 'pink', [298, 393, 395]),
    ('公寓', 'brickhalls', [299, 385]),
    ('食堂', 'dining', [688]),
    ('食堂', 'lowhall', [379, 394]),
    ('医疗与工会', 'lowhall', [442]),
    ('医疗与工会', 'clinic', [443]),
    ('会议接待', 'conference', [380]),
    ('后勤与校友', 'services', [878]),
    ('内院用房', 'northeast', [1068, 1069, 1070, 1071, 1074]),
    ('内院采光棚', 'northeast', [1072, 1073]),
    ('用房待考', 'northeast', [1075]),
    ('眷楼', 'homes', range(698, 702)),
    ('眷楼', 'families', [*range(706, 712), *range(720, 724), 1000, 1001, 1002,
                          1663, 1664, 1665, 1668, 1669]),
    ('车棚', 'families', [1670]),
    ('小学教学楼与附房', 'primary', [995, 1698]),
    ('玉兰绿地', 'eastborder', [1279]),
    ('施工用地', 'renewal', [1815]),
]
CAMPUS = {j: (kind, module) for kind, module, keys in CATEGORIES for j in keys}
NOTES = {
    228: '弧顶馆与游泳馆合测，外梯与挑檐影响边缘。',
    229: '教五楼带凹口和门廊，主轴及屋面参照航片调整。',
    232: '底图用学院名称，工程用教三楼。',
    293: '科研楼按立面分层，底图层数仅供对照。',
    295: '双翼与中部合测，南侧为凹口。',
    300: '测图书馆主体，低矮的秋时广场台阶不代表楼体。',
    301: '逸夫实验楼与馆舍合测。',
    337: '校外主楼主体，另有学院路对侧门区模型中的上部增高造型。',
    376: '底图标地调楼。按 P045b 门牌和校图采用教十二探工楼。',
    377: '阶一和阶二合建在一条轮廓下。',
    378: '内庭留空。底图仅列外边界。',
    380: '同一底图轮廓。主楼用 way 标记，南附楼按独立对象组补入。',
    394: '含东侧服务间，邻近教工食堂。',
    442: '底图与 443 同名，此处为公共卫生部与工会。',
    443: '与 442 分开，按社区卫生服务中心处理。',
    447: '南翼楼参照斜视图调整南端与进深。',
    759: '底图东2楼。学二楼按改造资料处理凹口及屋檐。',
    876: '底图东1楼。学一楼沿用旧楼位置。',
    878: '底图锅炉房对应后勤沿街楼和后院楼。跨路管道单列。',
    995: '第三实验小学南校区，保留为相邻地块。',
    1035: '看台屋盖的投影与台阶基底有差异。',
    1046: '背景红楼分成两段，包含另加的南端低翼。',
    1075: '教一楼北院，校图折角与底图矩形不同，形式推定。R938 第 4 页的北五楼对应学十楼。',
    1279: '按 R315、R467 和 R302_001 采用玉兰绿地。只对比地块。',
    1280: '按 P044、P114 门牌及校图使用教十四地调楼。',
    1670: '按 families.parking 的院内车棚与停车线网格识别。',
    1698: '小学操场南侧平房。',
    1815: '按施工地块核对地面。建设进度据校方通报，未按规划高楼计数。',
}
GATES = {
    '弧形东门': ('5920349971', 'east'),
    '中北门 · 成府路': ('1827417333', 'zhongbei'),
    '东北门 · 成府路公交站东': ('5920349970', 'limits'),
    '西北门': ('5920349973', 'limits'),
    '西门': ('8093518683', 'limits'),
    '南门': ('9070331846', 'limits'),
}
# 这些独立对象组没有相应的单体建筑 way。点位列不能用作精度统计。
EXTRA = {
    '小白楼 · 地质超深钻探技术国家专业实验室': ('实验室', 'lab'),
    '现代钻探实践中心 · L 形实习室': ('实习室', 'fieldlab'),
    '露天钻塔 · 教学演示院': ('实习构筑', 'fieldlab'),
    '南翼楼南侧 · 临街低楼 1': ('沿街用房', 'fieldlab'),
    '南翼楼南侧 · 临街低楼 2': ('沿街用房', 'fieldlab'),
    '地大南路 · 深色平顶小屋': ('沿街用房', 'fieldlab'),
    '中北路东侧平房与宣传栏': ('平房与宣传栏', 'civic'),
    '教二楼东侧 · 灰瓦墙后低层院落': ('内院用房', 'northeast'),
    '磊园东沿 · 陡红顶小屋': ('园旁小屋', 'pink'),
    '近邻宝 · 东北门东侧小院': ('取件棚', 'limits'),
    '跨求真路 · 烟囱管道与架空钢构': ('后勤构筑', 'services'),
    '攀岩场 · 折面墙': ('体育构筑', 'cliff'),
    '眷27楼西侧 · 图载菜站位置示意': ('旧图定位，低房推估', 'homes'),
}
# 对象按自己的几何位置计入，未用 OSM 轮廓代替缺失的工程几何。
LINKS = {'国际会议中心 · 南附楼': 380, '院内车棚与停车线': 1670}


def visible(layer):
    if layer.exclude or layer.collection.hide_render:
        return
    for o in layer.collection.objects:
        if not o.hide_render:
            yield o
    for child in layer.children:
        yield from visible(child)


def groups(layer, ids):
    """Index once. Objects may be linked in more than one collection."""
    scene = dict.fromkeys(visible(layer))
    labels, meshes, tagged = {}, defaultdict(lambda: defaultdict(list)), Counter()
    for o in scene:
        way = ids.get(str(o.get('OSM way', '')))
        if way is not None:
            labels[o] = way
            tagged[way] += 1
        elif o.name in LINKS:
            labels[o] = LINKS[o.name]
        elif o.name in GATES or o.name in EXTRA:
            labels[o] = o.name
    for o in scene:
        if o.type != 'MESH' or not o.visible_camera or len(o.data.polygons) == 0:
            continue
        p = o
        while p and p not in labels:
            p = p.parent
        if p:
            meshes[labels[p]][p].append(o)
    return meshes, tagged


def world_box(o):
    m = np.asarray(o.matrix_world)
    return np.asarray(o.bound_box) @ m[:3, :3].T + m[:3, 3]


def patches(o, plot=False, pier=False):
    """Projected polygons and, for matched caps of vertical prisms, base Z."""
    threshold = .8 if pier else 2.
    minimum = .03 if plot else 1.5
    bounds = world_box(o)
    if bounds[:, 2].max() < minimum or np.prod(np.ptp(bounds[:, :2], axis=0)) < threshold:
        return
    me = o.data
    mat = np.asarray(o.matrix_world)
    xyz = np.empty((len(me.vertices), 3), np.float32)
    me.vertices.foreach_get('co', xyz.ravel())
    xyz = xyz @ mat[:3, :3].T + mat[:3, 3]
    ids = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get('vertex_index', ids)
    starts = np.empty(len(me.polygons) + 1, np.int32)
    me.polygons.foreach_get('loop_start', starts[:-1])
    starts[-1] = ids.size
    v = xyz[ids]
    x, y, z = v.T
    nxt = np.arange(1, len(ids) + 1, dtype=np.int32)
    nxt[starts[1:] - 1] = starts[:-1]
    a = np.add.reduceat(x * y[nxt] - x[nxt] * y, starts[:-1]) / 2
    lo = np.minimum.reduceat(z, starts[:-1])
    hi = np.maximum.reduceat(z, starts[:-1])
    chosen = ((a >= threshold) | ((a <= -threshold) & (hi - lo > .04))) & (lo >= minimum)
    if plot:
        chosen &= hi <= .45
    for i in np.flatnonzero(chosen):
        start, end = starts[i:i+2]
        xy = v[start:end, :2]
        base = None
        if (i and hi[i-1] < lo[i] and lo[i] - hi[i-1] >= .75
                and start - starts[i-1] == end - start
                and abs(hi[i-1] - lo[i-1]) < .005 and hi[i] - lo[i] < .005
                and abs(a[i] + a[i-1]) < .005):
            # core.box and core.extrude use different starting corners.
            previous = v[starts[i-1]:start, :2][::-1]
            if (np.abs(previous - xy).max() < .002
                    or np.abs(np.roll(previous, 1, axis=0) - xy).max() < .002):
                base = hi[i-1]
        yield a[i], lo[i], hi[i], base, xy.tolist()


def line_index(v):
    return ceil(v / STEP - .5)


def paint(img, x0, y0, p, flag):
    """Even-odd fill at global cell centres, with a half-open edge rule."""
    yl = line_index(min(y for x, y in p))
    yh = line_index(max(y for x, y in p))
    if yl >= yh:
        return
    edges = [[] for _ in range(yh - yl)]
    for (x, y), (u, v) in zip(p, p[1:] + p[:1]):
        if v < y:
            x, y, u, v = u, v, x, y
        a, b = line_index(y), line_index(v)
        if a == b:
            continue
        slope = (u - x) / (v - y)
        for r in range(a, b):
            xcut = x + ((r + .5) * STEP - y) * slope
            edges[r-yl].append(line_index(xcut) - x0)
    for r, xs in enumerate(edges, yl - y0):
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            if a < b:
                img[r, a:b] |= flag


class Plan:
    """Bit 0 gives the projected outline. Higher bits give sampled solids."""
    def __init__(self, faces):
        xy = np.array([pt for _, _, _, _, p in faces for pt in p])
        self.left, self.bottom = np.floor(xy.min(axis=0) / STEP).astype(int)
        self.right, self.top = np.ceil(xy.max(axis=0) / STEP).astype(int)
        self.mask = img = np.zeros((self.top - self.bottom, self.right - self.left), np.uint8)
        for a, z, high, base, p in faces:
            flag = 1
            if base is not None:
                for bit, h in enumerate(LEVELS, 1):
                    if base + .05 < h < z - .05:
                        flag |= 1 << bit
            paint(img, self.left, self.bottom, p, flag)
        occ = (img & 1)
        self.cells = int(occ.sum())
        self.area = self.cells * STEP ** 2
        if self.cells:
            xs = np.arange(self.left, self.right) + .5
            ys = np.arange(self.bottom, self.top) + .5
            self.xy = (float(occ.sum(axis=0) @ xs) * STEP / self.cells,
                       float(occ.sum(axis=1) @ ys) * STEP / self.cells)
        else:
            self.xy = None

    def clipped(self, l, b, r, t):
        return self.mask[b-self.bottom:t-self.bottom, l-self.left:r-self.left]

    def overlap(self, other):
        l, b = max(self.left, other.left), max(self.bottom, other.bottom)
        r, t = min(self.right, other.right), min(self.top, other.top)
        if l >= r or b >= t:
            return 0., 0.
        common = self.clipped(l, b, r, t) & other.clipped(l, b, r, t)
        return (int((common & 1).sum()) * STEP ** 2,
                int(np.count_nonzero(common & 254)) * STEP ** 2)

    def iou(self, other):
        area = self.overlap(other)[0]
        return area / max(self.area + other.area - area, 1.e-9)


def outline(p):
    return Plan([(0., 0., 0., None, p)])


def substantial(faces, plot):
    if not faces:
        return []
    if plot:
        return [max(faces, key=lambda f: f[0])]
    cutoff = min(6., max(1.5, max(f[2] for f in faces) / 4))
    return [f for f in faces if f[1] >= cutoff]


def gateway(name, buckets):
    # East uses the two outermost stone piers. Its parent only stores
    # a correction along X, so its translation would be a false position.
    if name != '弧形东门':
        obj = next(iter(buckets))
        return tuple(obj.matrix_world.translation[:2]), '门轴原点'
    posts = [np.mean(p, axis=0) for objects in buckets.values() for o in objects
             for a, low, high, base, p in patches(o, pier=True)
             if base is not None and 7.8 < low-base < 8.2 and .9 < a < 1.25]
    if len(posts) < 2:
        return None, '未检出外柱'
    outside = np.array(sorted(posts, key=lambda p: -p[0])[:2])
    if abs(outside[0, 1] - outside[1, 1]) < 15.:
        return None, '需复核外柱'
    return tuple(outside.mean(axis=0)), '两弧外端柱中点'


def audit_geometry(key, buckets):
    meshes = [o for objects in buckets.values() for o in objects]
    if not meshes:
        return None, None, '', []
    if key in GATES:
        pt, method = gateway(key, buckets)
        return None, pt, method, []
    ground = key in PLOTS
    parts = {root.name: [f for o in group for f in patches(o, ground)]
             for root, group in buckets.items()}
    faces = substantial([f for fs in parts.values() for f in fs], ground)
    if not faces:
        # Small technical structures such as the open derrick have no
        # continuous roof. Keep this check separate from polygon results.
        bb = np.concatenate([world_box(o) for o in meshes])
        xy = ((bb[:, :2].min(axis=0) + bb[:, :2].max(axis=0)) / 2).tolist()
        return None, xy, '组包围盒中心', []
    plan = Plan(faces)
    separate = []
    if len(parts) > 1 and not ground:
        for name, group in parts.items():
            main = substantial(group, ground)
            if main:
                separate.append((name, Plan(main)))
    method = '地块投影' if ground else '补充组投影' if key in EXTRA else '楼体投影'
    return plan, plan.xy, method, separate


def describe(key, inside, outside, nodes, site):
    if key in GATES:
        node, module = GATES[key]
        tag, x, y = nodes[node]
        return ('校门', '门点', module, 'node', node, tag.get('name', ''), (x, y), None,
                '门点与实体门轴有退距，点差不与楼体质心偏距合并。')
    if key in EXTRA:
        kind, module = EXTRA[key]
        return ('校内补充', kind, module, '', '', '', None, None,
                '按对象名核查，无独立建筑轮廓。位置仅为工程内记录。')
    way, tag, polygon = site[key]
    kind, module = CAMPUS.get(key, ('街区体量', 'urban'))
    if key == 1815:
        scope = '西北施工区'
    elif key in ADJOINING:
        scope = '南邻背景'
    elif key in inside:
        if kind in ('眷楼', '车棚'):
            scope = '眷楼社区'
        elif module == 'primary':
            scope = '小学地块'
        else:
            scope = '校内'
    else:
        scope = '校外背景'
    note = NOTES.get(key, '')
    if key in HOSTS:
        module = 'urban'
        src = HOSTS[key]
        note = (f'底图轮廓与 {src} 重合或近乎重合，合并表示。'
                if key in (334, 532) else f'位于 {src} 的底图轮廓内，共用地上体量。')
    elif key not in inside and key not in outside and key != 1815:
        module = 'layout'
        note = '校外小件，未入 layout.py 的大于 28 平方米清单。'
    elif 1068 <= key <= 1074:
        note = '内院位置随底图，功能与立面推定。'
    elif 1663 <= key <= 1669:
        note = '西院连体楼，共墙附近外饰投影可能相交。'
    elif not note and module == 'urban':
        note = '校外近景，未逐栋核实高度及立面。'
    elif not note and kind == '眷楼':
        note = '社区住宅，楼号及局部尺寸有推估。'
    shape = outline(polygon)
    return scope, kind, module, 'way', way, tag.get('name', ''), shape.xy, shape, note


def compare(plans, names):
    neighbours = defaultdict(list)
    alerts = defaultdict(list)
    ordered = sorted(plans, key=lambda k: plans[k].left)
    for i, a in enumerate(ordered):
        left = plans[a]
        for b in ordered[i+1:]:
            right = plans[b]
            if right.left >= left.right:
                break
            whole, solid = left.overlap(right)
            if whole < 1.:
                continue
            ratio = whole / min(left.area, right.area)
            for m, n in ((a, b), (b, a)):
                neighbours[m].append(f'{names[n]}({whole:.2f}/{solid:.2f})')
                if ratio >= .25:
                    alerts[m].append('高重叠 ' + names[n])
    return neighbours, alerts


HEADER = ('序号', '底图分组', '模型范围', '类别', '模块', 'OSM图元', 'OSM_ID',
          'OSM名', '状态', 'way标记数', '对象组或定位网格', '网格对象数',
          '量取方式', '图X_m', '图Y_m', '模型X_m', '模型Y_m', '模型减图X_m',
          '模型减图Y_m', '平面偏距_m', '图投影_m²', '模型投影_m²', '交并比',
          '邻项序号(投影交集/同层交集)_m²', '同项各组交集_m²', '复核提示', '说明')


def number(q, n=2):
    if q is None:
        return ''
    return f'{round(float(q), n) + 0.:.{n}f}'


def read_data(filename):
    return json.loads((ROOT / 'data' / filename).read_text(encoding='utf-8'))


def run(destination):
    import bpy
    if not bpy.data.filepath:
        raise RuntimeError('需要打开已保存的校园工程。')
    site = {int(i): r for i, r in read_data('site.json').items()}
    surface = read_data('surface.json')
    nodes = read_data('street_nodes.json')
    inside, outside = set(surface['inside']), set(surface['outside'])
    buildings = {j for j, (uid, tags, polygon) in site.items() if 'building' in tags}
    if not inside.isdisjoint(outside) or not (inside | outside) <= buildings:
        raise ValueError('site.json 与 surface.json 的建筑索引不一致。')
    keys = (sorted(inside - ADJOINING) + sorted(inside & ADJOINING)
            + sorted(buildings - inside) + [1815] + list(GATES) + list(EXTRA))
    labels = {j: str(j) for j in buildings | {1815}}
    labels.update({n: f'门{i:02d}' for i, n in enumerate(GATES, 1)})
    labels.update({n: f'补{i:02d}' for i, n in enumerate(EXTRA, 1)})
    lookup = {str(site[j][0]): j for j in buildings | {1815}}
    if len(lookup) != len(buildings) + 1:
        raise ValueError('重复的 way ID。')
    meshes, tagged = groups(bpy.context.view_layer.layer_collection, lookup)
    print('FOOTPRINT registered', len(meshes), 'inside', len(inside), 'outside', len(outside), flush=True)
    results, plans, spans = {}, {}, {}
    for key in keys:
        results[key] = audit_geometry(key, meshes[key])
        plan, _, _, parts = results[key]
        if plan and plan.cells and key not in PLOTS:
            plans[key] = plan
        for i, (first, a) in enumerate(parts):
            for second, b in parts[i+1:]:
                spans.setdefault(key, []).append(a.overlap(b)[0])
    neighbours, alerts = compare(plans, labels)
    rows = []
    summary = defaultdict(list)
    for key in keys:
        scope, kind, module, typ, uid, osmname, pos, osm, note = describe(
            key, inside, outside, nodes, site)
        geometry, pt, method, parts = results[key]
        groups_used = meshes[key]
        mesh_count = sum(len(o) for o in groups_used.values())
        roots = ' + '.join(sorted(o.name for o in groups_used))
        if not roots and isinstance(key, str):
            roots = key
        if key in inside:
            group = 'inside'
        elif key in outside:
            group = 'outside'
        elif key in buildings:
            group = '排除'
        elif key in GATES:
            group = '节点'
        elif key == 1815:
            group = '用地'
        else:
            group = '补充'
        warnings = alerts[key]
        if not mesh_count:
            if key in HOSTS and HOSTS[key] in plans:
                host = outline(site[HOSTS[key]][2])
                inside_ratio = osm.overlap(host)[0] / osm.area
                state = '合入 ' + str(HOSTS[key])
                if inside_ratio < .98:
                    warnings.append('超出宿主')
            elif key in buildings and group == '排除' and osm.area <= 28:
                state = '校外小件未建'
            else:
                state = '未定位'
                warnings.append('缺少可见网格')
        elif key in GATES:
            state = '门区建模'
            if pt is None:
                warnings.append('无门轴')
        elif key in EXTRA:
            state = '独立建模'
        elif key == 1815:
            state = '按工地建模'
        elif key == 1279:
            state = '按绿地建模'
        elif key == 1670:
            state = '车棚入组'
        elif module == 'urban':
            state = '背景简模'
        elif len(groups_used) > 1:
            state = '多组合测'
        else:
            state = '已建模'
        if mesh_count and osm and (not geometry or not geometry.cells):
            warnings.append('未提取投影')
        if key in HOSTS and mesh_count:
            warnings.append('另建同址体量')
        if tagged[key] > 1 and key != 878:
            warnings.append('多重标记')
        if key in (878, 380) and len(parts) < 2:
            warnings.append('组合缺项')
        if key in spans and geometry and max(spans[key]) > .2 * geometry.area:
            warnings.append('组内重叠')
        if key in inside and key not in ADJOINING and key not in CAMPUS:
            warnings.append('待分类')
        delta = (None, None)
        dist, iou = None, None
        if osm and geometry and geometry.cells:
            iou = osm.iou(geometry)
        if pt is not None and pos is not None:
            delta = (pt[0] - pos[0], pt[1] - pos[1])
            dist = hypot(*delta)
            if iou is not None and key not in PLOTS:
                summary[scope].append((dist, iou, key))
                if dist > 4 or iou < .65:
                    warnings.append('位置或轮廓差异')
        coords = (*(pos or (None, None)), *(pt or (None, None)), *delta, dist,
                  osm.area if osm else None, geometry.area if geometry else None)
        rows.append((labels[key], group, scope, kind, module + '.py', typ, uid, osmname, state,
                     tagged[key], roots, mesh_count, method, *map(number, coords), number(iou, 3),
                     '、'.join(neighbours[key]), '、'.join(map(number, spans.get(key, []))),
                     '、'.join(warnings), note))
        if warnings:
            print('FOOTPRINT check', labels[key], roots, warnings)
    if not all(len(row) == len(HEADER) for row in rows):
        raise ValueError('表格字段不齐。')
    with destination.open('w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, delimiter='\t', lineterminator='\n')
        writer.writerow(HEADER)
        writer.writerows(rows)
    print('FOOTPRINT rows', len(rows), dict(Counter(r[8] for r in rows)))
    for scope, values in summary.items():
        d, iou, keys = zip(*values)
        print('FOOTPRINT', scope, len(d), 'median_m %.2f max_m %.2f median_IoU %.3f' %
              (np.median(d), max(d), np.median(iou)))
    print('FOOTPRINT wrote', destination)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    run(Path(args[0]) if args else ROOT / 'docs' / 'footprints.tsv')
