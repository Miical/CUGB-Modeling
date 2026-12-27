"""中国地质图书馆二层借阅大厅 · 圆形书架上的长尾骨架。

R908_006 俯视，R909_007 从南面平视。位置依 R815_002 及书台的边缘
和层距。沿展品背脊指向吻部为局部 +X，背向观众的左侧为 +Y，
Z 从白色顶板上表面量起。以米为单位，全部为摄影估值。

手工重建所见的陈列姿态。未查明物种、标本真伪及展期。骨片的区分、
内侧、背面、缺失段和支承方式均含推定。脊椎、指趾、肋骨和扁片
的排布服务于展品外观，不据此认定实际骨数或作为古生物学复原。
"""
from math import pi, tau, cos, sin, copysign, exp
from random import Random
import numpy as np
from mathutils import Vector as V
from mathutils.geometry import delaunay_2d_cdt
from core import collection, place, mesh, flush, rod, circle, bridge, rgb, check, inside, mats
from materials import mat, new


ORIGIN = (136.410, 32.793, 6.392)
YAW = -.450
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
rng = Random()
BONE = '展骨 · 赭褐'
WORN = '展骨 · 浅褐'
JOINT = '展骨 · 凹部'
PLATE = '展骨 · 灰褐骨片'
BEAK = '展骨 · 浅赭颅骨'
ENAMEL = '展骨 · 齿列'
BRACE = '展骨 · 深色托架'
SAND = '展台 · 黄褐砂砾与黛灰岩层'


def palette():
    # The two photographs have different white balance. The high surfaces
    # reflect the overhead lights and the shadowed underside is redder.
    for k, colour, size, depth in (
            (BONE, '795a4a', 62., .008), (WORN, '94725d', 54., .009),
            (JOINT, '503a31', 51., .005), (PLATE, '9f8876', 47., .011),
            (BEAK, 'a38b79', 63., .007), (SAND, '9f8974', 38., .023)):
        stone = (k == SAND)
        body = mat(k, colour, .681, spec=.351, grain=(size, .431, depth))
        nt = body.node_tree
        wire = nt.links.new
        bsdf = nt.nodes.get('Principled BSDF')
        original = bsdf.inputs['Base Color'].links[0].from_socket
        grain = next(n for n in nt.nodes if n.type == 'TEX_NOISE')
        bump = next(n for n in nt.nodes if n.type == 'BUMP')
        # Keep all the detail attached to each object when edited.
        nt.nodes.remove(next(n for n in nt.nodes if n.type == 'NEW_GEOMETRY'))
        coord = new(nt, 'TexCoord', -1320, 280, '物体坐标 · 米')
        position = coord.outputs['Object']
        grain.label = '细粒'
        grain.inputs['Detail'].default_value = 3.3
        grain.inputs['Distortion'].default_value = .251
        grain.location = (-721, 182)
        wire(position, grain.inputs['Vector'])
        # Vary roughness and the relief of the shallow pitted surface.
        scratches = new(nt, 'TexNoise', -995, -160, '蚀痕')
        scratches.inputs['Scale'].default_value = size*.41
        scratches.inputs['Detail'].default_value = 3.65
        scratches.inputs['Distortion'].default_value = .997
        scratches.inputs['Roughness'].default_value = .621
        wire(position, scratches.inputs['Vector'])
        ridges = new(nt, 'ValToRGB', -724, -293, '浅槽与棱角')
        a, b = ridges.color_ramp.elements
        a.position, a.color = .367, (.19, .19, .19, 1.)
        b.position, b.color = .547, (.698, .698, .698, 1.)
        wire(scratches.outputs['Fac'], ridges.inputs[0])
        coarse = new(nt, 'Bump', -414, -234, '起伏')
        coarse.inputs['Distance'].default_value = .023 if stone else .009
        coarse.inputs['Strength'].default_value = .77 if stone else .631
        wire(ridges.outputs[0], coarse.inputs['Height'])
        bump.inputs['Strength'].default_value = .716 if stone else .558
        wire(coarse.outputs['Normal'], bump.inputs['Normal'])
        # Wide, subtly different-coloured patches across each cast.
        noise = new(nt, 'TexNoise', -704, 652, '色泽差异')
        noise.inputs['Scale'].default_value = size*.186
        noise.inputs['Detail'].default_value = 3.7
        noise.inputs['Roughness'].default_value = .681
        wire(position, noise.inputs['Vector'])
        ramp = new(nt, 'ValToRGB', -476, 632, '暗褐与浅褐')
        a, b = ramp.color_ramp.elements
        a.position, a.color = .302, (.438, .402, .38, 1.)
        b.position, b.color = .675, (1.263, 1.367, 1.441, 1.)
        wire(noise.outputs['Fac'], ramp.inputs[0])
        mix = new(nt, 'MixRGB', -148, 527)
        mix.blend_type = 'MULTIPLY'
        mix.inputs[0].default_value = .818
        wire(original, mix.inputs[1])
        wire(ramp.outputs[0], mix.inputs[2])
        layer = mix.outputs[0]
        if stone:
            geom = new(nt, 'Attribute', -697, 944, '两层的过渡带')
            geom.attribute_name = '墨灰层'
            grey = new(nt, 'MixRGB', -208, 886, '深灰凸台')
            grey.blend_type = 'MULTIPLY'
            wire(geom.outputs['Fac'], grey.inputs[0])
            wire(layer, grey.inputs[1])
            grey.inputs[2].default_value = tuple(
                d/s for d, s in zip(rgb('434744'), rgb(colour)))
            layer = grey.outputs[0]
        wire(layer, bsdf.inputs['Base Color'])
        polish = new(nt, 'MapRange', -200, -532, '凸面光泽')
        polish.inputs[3].default_value = .859
        polish.inputs[4].default_value = .479 if stone else .327
        wire(scratches.outputs['Fac'], polish.inputs[0])
        wire(polish.outputs[0], bsdf.inputs['Roughness'])
    mat(ENAMEL, '9c8471', .602, spec=.307, grain=(109., .21, .0006))
    mat(BRACE, '3d342d', .498, .474, spec=.361)


def signed(x, power):
    return copysign(abs(x)**power, x)


def unit(v):
    check(v.length > .0000001)
    return v.normalized()


def bend(p, q, t, offset=V((0, 0, 0))):
    return p.lerp(q, t) + offset*(4*t*(1-t))


def rings(rows, material=BONE, n=10, ref=Y, rough=.036, squareness=.88,
          twist=0., lobe=0.):
    """Sweep closed bone sections, following the bend with a moving frame.

    The two profile radii may change independently. Parallel transport keeps
    thin flat sections from turning over near the vertical.
    """
    centres = [V(row[0]) for row in rows]
    axes = [unit(b-a) for a, b in zip(centres, centres[1:])]
    tangents = [axes[0]] + [unit(a+b) for a, b in zip(axes, axes[1:])] + [axes[-1]]
    wave = rng.random()*tau
    sm = circle(n)
    e = V(ref)
    if abs(e.normalized().dot(axes[0])) > .967:
        e = axes[0].orthogonal()
    vs = []
    fs = []
    for i, (centre, (_, w, h), t) in enumerate(zip(centres, rows, tangents)):
        check(min(w, h) > 0.)
        e = unit(e - t*t.dot(e))
        f = t.cross(e)
        phi = twist*(i/(len(rows)-1)-.45)
        a, b = e*cos(phi)+f*sin(phi), f*cos(phi)-e*sin(phi)
        # Low-amplitude ridges run lengthwise. These affect the silhouette,
        # unlike the fine-grained normal perturbations in the material.
        for j, (c, s) in enumerate(sm):
            theta = j*tau/n
            d = 1.+rough*(.54*cos(3*theta+wave+.28*i)
                           + .41*sin(5*theta+1.41*wave-.24*i)
                           + rng.uniform(-.85, .85)) - lobe*cos(4*theta)
            # Shallow irregular fluting along the larger exposed surfaces.
            if rough > .063 and n >= 10:
                channel = (.5+.5*sin(3.*theta+wave+.129*i))**9
                d -= .147*channel*(.72+.28*cos(.63*i+wave))
            vs.append(centre + a*(w*signed(c, squareness)*d)
                      + b*(h*signed(s, squareness)*d))
        if i:
            fs.extend(bridge(n, off=(i-1)*n))
    # Triangle fans make flared and slightly lobed articulations editable.
    count = len(vs)
    vs.extend((centres[0], centres[-1]))
    k = count-n
    for j in range(n):
        q = (j+1) % n
        fs.extend(((count, q, j), (count+1, j+k, q+k)))
    mesh(vs, fs, material, True)


def lump(p, w, d, h, material=BONE, n=10, axis=Z, ref=X, rough=.061,
         squareness=.89, twist=.0):
    """Rounded or compressed, somewhat angular heads of separate elements."""
    if min(w, d, h) < .0002:
        return
    m = max(5, n//2+1)
    levels = [1.384*(2*i/(m-1)-1.) for i in range(m)]
    v = V(p)
    t = unit(V(axis))
    rows = [(v+t*h*signed(sin(a), squareness), w*cos(a)**squareness,
             d*cos(a)**squareness) for a in levels]
    rings(rows, material, n, ref, rough, squareness, twist)


def shaft(start, end, profile, material=BONE, n=10, offset=(0., 0., 0.),
          ref=Y, rough=.05, squareness=.86, twist=.0, lobe=.0):
    a, b, v = V(start), V(end), V(offset)
    rows = [(bend(a, b, x, v), w, h) for x, w, h in profile]
    rings(rows, material, n, ref, rough, squareness, twist, lobe)


def taper(p, q, w, h, material=BONE, n=8, ref=Y, point=.15,
          offset=(0., 0., 0.), twist=0.):
    shaft(p, q, ((0., .63*w, .7*h), (.135, w, h), (.46, .8*w, .83*h),
                 (.84, .43*w, .47*h), (1., w*point, h*point)),
          material, n, offset, ref, .056, .83, twist)


def pin(p, q, radius=.005, n=8):
    rod(p, q, radius, BRACE, n)


def smooth(points, x):
    """Cubic Hermite interpolation along the longitudinal coordinate."""
    if x <= points[0][0]:
        return points[0][1:]
    if x >= points[-1][0]:
        return points[-1][1:]
    j = next(i for i in range(len(points)-1) if x <= points[i+1][0])
    a, b = points[max(0, j-1)], points[j]
    c, d = points[j+1], points[min(len(points)-1, j+2)]
    width = c[0]-b[0]
    t = (x-b[0])/width
    res = []
    for k in range(1, len(a)):
        tv = (c[k]-a[k])*width/(c[0]-a[0])
        tw = (d[k]-b[k])*width/(d[0]-b[0])
        dy = c[k]-b[k]
        res.append(b[k]+t*(tv+t*(3*dy-2*tv-tw+t*(tv+tw-2*dy))))
    return res


# Trace the midline of the impression in R908_006 from (142,945) to the
# sacrum about (676,815). R909_007 shows the ventral chevrons and much of
# the bony tail. The small upward turn at its tip only appears in the former.
MIDLINE = (
    (-3.345, .189, .553), (-2.86, .243, .374), (-2.60, .236, .356),
    (-2.37, .213, .380), (-1.93, .146, .476), (-1.56, .084, .628),
    (-1.24, .040, .824), (-1.03, .015, .945), (-.83, -.010, 1.031),
    (-.68, -.030, 1.072), (-.46, -.049, 1.103), (-.19, -.062, 1.128),
    (.04, -.074, 1.142), (.27, -.083, 1.129), (.54, -.093, 1.094),
    (.77, -.098, 1.067), (.932, -.094, 1.061), (1.117, -.086, 1.09),
    (1.266, -.085, 1.137))


def spine(x):
    y, z = smooth(MIDLINE, x)
    return V((x, y, z))


def frame(x):
    e = unit(spine(x+.008)-spine(x-.008))
    f = unit(Z.cross(e))
    return e, f, e.cross(f)


def vertebra(x0, x1, radius, region):
    """A waisted centrum with spreading end plates and a neural arch."""
    tail = region == 'tail'
    neck = region == 'neck'
    x = .5*(x0+x1)
    a = spine(x0)
    b = spine(x1)
    e, f, g = frame(x)
    p = spine(x)
    w = (b-a).length
    r = radius
    tone = rng.choice((BONE, BONE, BONE, WORN))
    # Separate outlines on the outside, joined along a dark steel core.
    shaft(a.lerp(b, .031), a.lerp(b, .972),
          ((0., .617*r, .68*r), (.064, r, .95*r), (.225, .89*r, .85*r),
           (.51, .74*r, .742*r), (.743, .832*r, .82*r),
           (.925, 1.018*r, .966*r), (1., .632*r, .671*r)),
          tone, 9 if tail else 12, (0., 0., -.0012), f, .074, .819, .159)
    if tail and x < -2.08:
        h = (1.12+.37*min(1., (x+3.345)*1.82))*rng.uniform(.917, 1.196)
        taper(p+g*(r*.41)+e*(.19*w), p+g*(r*h)-e*(rng.uniform(.34,.66)*w),
              r*.647, r*.425, tone, 7, f, .577, (0., 0., r*.176))
        return
    # Short paired pedicles and a continuous arch above the centrum.
    rng_side = rng.uniform(.992, 1.153)
    arc = [(p + f*(r*yy) + g*(r*zz) + e*(w*.014*yy), w*width,
            r*height*rng_side) for yy, zz, width, height in (
                (-.441, .592, .342, .253), (-.583, .896, .342, .249),
                (-.525, 1.313, .303, .246), (-.281, 1.544, .324, .289),
                (.219, 1.543, .36, .294), (.574, 1.32, .317, .267),
                (.575, .912, .344, .286), (.458, .566, .334, .235))]
    rings(arc, tone, 6 if tail else 8, e, .063, .815)
    # A visible neural spine tipped toward the tail. Posterior joints
    # overlap between adjacent arches in the high-angle view.
    h = (1.776 if tail else 1.77 if neck else 1.987)*rng.uniform(.936, 1.117)
    taper(p+g*(1.45*r)+e*(w*.134), p+g*(h*r)-e*(rng.uniform(.512, .705)*w),
          r*.439, r*.489, tone, 7 if tail else 9, f, .427, (0., 0., r*.123))
    if not tail:
        for sign in (-1, 1):
            q = p+f*(.38*r*sign)+g*(1.26*r)
            taper(q, q+f*(r*1.268*sign)+g*r*.38-e*w*.214,
                  r*.391, r*.283, tone, 7, e, .43)
            taper(q, q+f*(r*.313*sign)-g*r*.112+e*w*.705,
                  r*.284, r*.266, tone, 7, g, .354)
    elif x > -1.68:
        for sign in (-1, 1):
            q = p + f*r*.365*sign + g*r*.45
            taper(q, q+f*sign*(r*.95)-e*w*.542, r*.42, r*.33, tone, 6, g, .371)


def tail_keels():
    # Three small silhouettes on hairline mounts. In R909_007 their
    # centres are near (169,323), (334,232), (525,46) in a 2159-pixel frame.
    for i, (x, dx, dz, w, h) in enumerate((
            (-2.270, -.071, .068, .046, .034),
            (-1.742, -.078, .094, .048, .058),
            (-1.185, -.084, .108, .056, .071))):
        p = spine(x)
        q = p+V((dx, -.008*i, dz))
        pin(p+Z*.016, q, .00343+.00043*i)
        if not i:
            start = q+V((.041, .003, -.008))
            end = q+V((-.045, -.005, .008))
            shaft(start, end, ((0., .01, .004), (.25, w*.81, .008),
                               (.724, w, .015), (.883, w*.82, .011),
                               (1., w*.62, .006)), WORN, 10, (0., 0., .009))
        else:
            v = V((-.517, -.073, .853)).normalized()
            shaft(q-v*h*.693, q+v*h,
                  ((0., w*.29, .011), (.169, w*.78, .017),
                   (.288, w, .021), (.49, w*.714, .018),
                   (.866, w*.366, .011), (1., w*.125, .006)),
                  WORN, 10, (0., 0., .006), X, .078, .744, -.198)


def caudals():
    # Only the proximal two-thirds have conspicuous ventral chevrons.
    x0 = MIDLINE[0][0]
    xa = -.718
    xs = [x0+(xa-x0)*(.861*t+.139*t*t) for t in (i/53 for i in range(54))]
    radii = [.010+.0129*min(1., i/13)**.55+.012*(i/53)**1.581 for i in range(54)]
    rodline = []
    for x, r in zip(xs, radii):
        e, f, g = frame(x)
        rodline.append((spine(x)-g*r*.81, r*.49, r*.43))
    rings(rodline, BRACE, 9, Y, 0., 1.)
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        r = radii[i]*rng.uniform(.897, 1.046)
        vertebra(a, b, r, 'tail')
        if not (-2.084 < b < -.996):
            continue
        # Pointed haemal arches beneath the caudal chain.
        u = (b+2.084)/1.088
        h = (.056+.088*u)*rng.uniform(.901, 1.103)
        w = r*rng.uniform(.433,.536)
        p = spine(b)-Z*(r*1.025)
        q = p+V((-rng.uniform(.029,.049)-.012*u, rng.uniform(-.006, .006), -h))
        shaft(p, q, ((0., w*.527, w*.89), (.144, 1.157*w, 1.51*w),
                     (.291, .912*w, w), (.595, w*.81, w*.911),
                     (.784, w*.788, w*.689), (1., .246*w, .358*w)),
              BONE, 7, (.004, 0., -.004))
        if u > .27:
            for side in (-1, 1):
                taper(p+V((.002, 0., -.02)), p+V((.011, side*r*.408, r*.581)),
                      .006, .007, WORN, 6, Y, .512)
    tail_keels()
    return flush('展骨 · 尾椎、腹侧尖骨和三枚背片')


def vertebral_column():
    xs = [-.718+i*.0695 for i in range(5)]
    xs += [-.44+i*.077 for i in range(1, 15)]
    xs += [.638+i*.068 for i in range(1, 10)]
    profile = ((-.718, .036), (-.48, .047), (.116, .044),
               (.527, .038), (.83, .029), (1.262, .023))
    for a, b in zip(xs, xs[1:]):
        r = smooth(profile, (a+b)*.5)[0]*rng.uniform(.926, 1.048)
        vertebra(a, b, r, 'neck' if a >= .637 else 'thorax')
    flush('展骨 · 荐椎、躯干与颈椎')
    # Bolted supporting spine below the bone, concealed inside the girdles.
    xs = [-.775] + xs + [1.291]
    rings([(spine(x)-Z*(.027 if x < .56 else .018), .014, .013)
           for x in xs], BRACE, 9, Y, 0., 1.)
    flush('展骨 · 脊柱内托杆')


def rib_cage(side):
    # Horizontal length, lateral reach and free end height were adjusted
    # together against both views. The far ribs project between the near ones.
    centres = []
    values = (
        (-.427, .226, -.416, .811), (-.352, .278, -.308, .715),
        (-.272, .324, -.208, .646), (-.195, .357, -.129, .620),
        (-.117, .379, -.043, .596), (-.045, .385, .019, .565),
        (.034, .381, .078, .552), (.117, .373, .145, .533),
        (.196, .358, .208, .554), (.269, .339, .277, .574),
        (.347, .323, .349, .614), (.423, .303, .405, .651),
        (.502, .268, .471, .695), (.571, .23, .557, .766),
        (.644, .196, .62, .829))
    for i, (x, span, dx, z) in enumerate(values):
        centre = spine(x)
        span *= rng.uniform(.972, 1.027)
        # Slightly narrower anterior ribs leave the raised arms clear.
        span *= 1.-.174*min(1., max(0., (x-.17)/.272))
        dx -= sin(pi*i/(len(values)-1))*.044
        z += sin(pi*i/(len(values)-1))*.026
        dx += rng.uniform(-.009, .006)
        z += rng.uniform(-.013, .011)
        drop = centre.z-z
        scale = rng.uniform(.919, 1.075) * (.822 if i in (0, 13, 14) else 1.)
        pts = []
        end_angle = .896+.137*sin(2.711*i+.33*side)
        for u, outward, h, b, r in (
                (0., .064, -.003, .020, .017),
                (.093, .15, .021, .027, .021),
                (.16, .224, .035, .021, .019),
                (.216, .347, .034, .017, .016),
                (.286, .567, .004, .0155, .014),
                (.334, .737, -.063, .016, .014),
                (.389, .852, -.159, .0167, .013),
                (.438, .932, -.281, .0166, .012),
                (.516, .982, -.447, .016, .0128),
                (.60, .994, -.611, .016, .013),
                (.711, .968, -.762, .0165, .0136),
                (.814, .896, -.894, .0172, .0142),
                (.933, .802, -.973, .0182, .014),
                (.992, .748, -1., .018, .013),
                (1., .738, -1.006, .013, .0095)):
            # Shorter and more upright near the girdles.
            sweep = .022*sin(2*pi*u-.16) * min(1., span*3.)
            outward *= 1.+(end_angle-1.)*max(.0, (u-.558)/.442)**1.5
            point = V((x+(dx-x)*u-sweep, centre.y+side*span*outward,
                       centre.z+(h*drop if h < -.01 else h)))
            pts.append((point, scale*b, scale*r))
        centres.extend(row[0] for row in pts[6:12])
        rings(pts, rng.choice((BONE, BONE, WORN)), 9, X, .057, .731, .341*side)
        # Small second articulation at each transverse vertebral process.
        taper(pts[3][0], centre+V((.018, side*.052, .063)),
              .0136, .0119, WORN, 7, X, .692)
    # The cervical elements are shorter, slope back toward the shoulder,
    # and remain distinct below the small pointed shields.
    for j in range(8):
        x = .698 + .068*j
        p = spine(x)
        f = 1.-.544*j/7
        q = p+V((-.062, side*.133, -.158))*f
        shaft(p+V((0., side*.017, .008)), q,
              ((0., .013, .01), (.116, .014, .015), (.319, .013, .011),
               (.50, .0118, .0098), (.741, .011, .0094),
               (.933, .009, .007), (1., .004, .0045)),
              BONE, 8, (.014, side*.044*f, .024*f), X, .061, .75)
    flush('展骨 · '+('左' if side > 0 else '右')+'侧肋弓与颈肋')
    return centres


def girdles(side):
    def v(x, y, z):
        return V((x, spine(x).y+y*side, z))
    # Iliac blade draped over the sacral ribs. There is a large open space
    # beneath it between the rearward ischium and the acetabular bridge.
    blade = [(-.996, .109, 1.017, .016, .014),
             (-.954, .149, 1.048, .037, .037),
             (-.812, .201, 1.066, .048, .051),
             (-.683, .226, 1.041, .052, .062),
             (-.582, .224, 1.031, .042, .068),
             (-.483, .194, 1.049, .036, .044),
             (-.333, .184, 1.064, .028, .031),
             (-.256, .171, 1.066, .013, .012)]
    rings([(v(x, y, z), w, h) for x, y, z, w, h in blade],
          WORN, 13, Y, .065, .71, -.102*side)
    for x in (-.748, -.664, -.594, -.498):
        a = spine(x)
        b = v(x, .218, 1.037)
        shaft(a, b, ((0., .021, .019), (.146, .027, .023),
                     (.55, .023, .018), (.928, .035, .032),
                     (1., .023, .022)), BONE, 8, (.006, 0., -.016), X)
    joint = v(-.66, .184, .973)
    lump(joint, .087, .046, .058, WORN, 12, rough=.071)
    shaft(v(-.627, .158, .998), v(-.92, .071, .617),
          ((0., .037, .046), (.187, .027, .042), (.346, .019, .03),
           (.693, .016, .027), (.901, .019, .031), (1., .014, .025)),
          BONE, 10, (-.012, -.022*side, -.004))
    shaft(v(-.552, .17, .981), v(-.911, .066, .621),
          ((0., .027, .027), (.136, .03, .028), (.34, .014, .019),
           (.638, .012, .011), (.942, .013, .014), (1., .012, .012)),
          BONE, 9, (.053, -.033*side, -.048))
    shaft(v(-.568, .188, .983), v(-.381, .166, .895),
          ((0., .02, .04), (.298, .024, .022), (.589, .023, .028),
           (.966, .021, .029), (1., .011, .015)), WORN, 9, (.013, 0., .001))
    # Scapular blade, ventrally turned glenoid and short coracoid.
    points = [(v(x, y, z), w, h) for x, y, z, w, h in (
        (.184, .320, 1.108, .022, .014), (.211, .33, 1.112, .057, .021),
        (.269, .333, 1.104, .056, .019), (.384, .319, 1.067, .035, .017),
        (.482, .283, 1.034, .034, .021), (.553, .265, 1.007, .048, .025),
        (.603, .241, .973, .057, .034), (.632, .238, .957, .025, .027))]
    rings(points, WORN, 12, Z, .051, .776, .17*side)
    # Side of the shoulder socket slightly overhangs the arm.
    lump(v(.575, .239, .95), .061, .038, .054, BONE, 13, rough=.062)
    lump(v(.649, .197, .929), .068, .025, .053, WORN, 12,
         (0., side*.351, .936), (.981, -.16*side, .142), .067, .78, -.22)
    pin(v(.545, .197, .962), spine(.518), .0091)
    flush('展骨 · '+('左' if side > 0 else '右')+'侧肩带与骨盆')


def scute(centre, axis, normal, length, width, thickness, side, tone=PLATE):
    """Irregular thin-edged shield. Its high ridge is part of the surface."""
    e = unit(V(axis))
    lateral = unit(V(normal).cross(e))
    up = e.cross(lateral)
    p = V(centre)
    n = 15
    vs, fs = [], []
    shift = rng.uniform(-.235, .201)
    phase = rng.uniform(.0, tau)
    # Re-use each outline corner through the rounded rim of the plate.
    outline = []
    broad = abs(up.z) < .832
    for j in range(n):
        a = (j+rng.uniform(-.166, .178))*tau/n
        factor = 1.+(.103 if broad else .136)*cos(3.*a+phase)
        factor += .07*sin(5.*a+phase*.5)+rng.uniform(-.056,.047)
        u = factor*signed(cos(a), .586 if broad else .817)
        v = factor*signed(sin(a), .679 if broad else .872)*(1.+shift*u)
        outline.append((u, v, rng.uniform(-.126, .144)))
    for i, (r, a) in enumerate(((.37, -.803), (.767, -.689), (.934, -.391),
                                (1., -.057), (.934, .292), (.688, .591),
                                (.403, .766), (.172, .892))):
        for x, y, j in outline:
            u = r*x + (.832-a)*.034
            v = r*y + .116*side*(.83-a)
            ridge = max(0., 1.-abs(v)*2.6)*max(.0, .847-u*u)
            z = a+.124*u-.13*v+.48*ridge*max(.0, a)+r*j+rng.uniform(-.059,.065)
            vs.append(p + e*(u*length) + lateral*(v*width) + up*(z*thickness))
        if i:
            fs.extend(bridge(n, off=(i-1)*n))
    k, b = len(vs), len(vs)-n
    vs.extend((p+e*(length*.062)+lateral*(side*width*.155)-up*(.867*thickness),
               p+up*(1.459*thickness)))
    for j in range(n):
        nxt = (j+1) % n
        fs.extend(((k, nxt, j), (k+1, b+j, b+nxt)))
    mesh(vs, fs, tone, True)


def armour(side, centres):
    # The two broad lateral rows run over the highest ribs. The low third
    # row is easiest to see along the top margin in R909_007.
    for x, offset, z, length, width in (
            (-.878, .148, 1.11, .083, .05), (-.681, .226, 1.143, .094, .062),
            (-.456, .246, 1.176, .099, .076), (-.202, .287, 1.233, .112, .107),
            (.113, .287, 1.244, .122, .102)):
        p = V((x, spine(x).y+offset*side, z))
        scute(p, (1., side*.077, .074), (0., side*.281, .957),
              length, width, .021, side)
        pin(spine(x), p, .0054)
    for x, offset, z, length, width in (
            (-.883, .244, 1.036, .078, .04), (-.637, .292, 1.054, .104, .058),
            (-.439, .358, 1.042, .089, .069), (-.217, .425, 1.035, .092, .078),
            (.064, .439, 1.011, .092, .084), (.343, .387, .982, .083, .06),
            (.635, .384, .955, .061, .05)):
        p = V((x, spine(x).y+offset*side, z))
        scute(p, (.98, -.188*side, -.12), (.038, side*.782, .612),
              length, width, .038, side, rng.choice((WORN, WORN, PLATE)))
        pin(spine(x), p, .0049)
    for x, offset, z, length in (
            (-.421, .412, .822, .058), (-.211, .462, .833, .079),
            (.091, .434, .819, .087)):
        p = V((x, spine(x).y+offset*side, z))
        scute(p, (.98, .12*side, .019), (.01, side*.979, .146),
              length, .0445, .033, side, WORN)
        # Short, bent wires to the nearest ribs.
        q = min(centres, key=lambda c: (c-p-Z*.066).length_squared)
        a = p.lerp(q, .56)+V((-.014, side*.012, -.011))
        pin(p, a, .0039)
        pin(a, q, .0039)
    # Fit the four pairs of tapered shields against the visible tips in
    # R908_006. Rearward to forward, the far row begins near (856, 733),
    # the near row near (889, 758). The bases are harder to distinguish.
    for x, spread, z, dx, wide, high, w in (
            (.394, .144, 1.171, .411, .215, 1.386, .061),
            (.652, .123, 1.118, .68, .15, 1.304, .056),
            (.83, .117, 1.099, .872, .159, 1.231, .041),
            (1.079, .102, 1.096, 1.106, .111, 1.228, .038)):
        p = V((x, spine(x).y+spread*side, z))
        q = V((dx+side*.012, spine(x).y+wide*side, high+.007*side))
        shaft(p, q,
              ((0., w*.31, w*.327), (.121, w*.723, w*.631),
               (.229, w, w*.728), (.417, w*.862, w*.677),
               (.668, w*.583, w*.418), (.87, w*.339, w*.301),
               (1., w*.135, w*.126)), PLATE, 11,
              (.007, -.006*side, .003), X, .093, .694, -.32*side)
        pin(spine(x), p.lerp(q, .235), .0048)
    flush('展骨 · '+('左' if side > 0 else '右')+'侧扁片、颈侧尖片与细撑')


# Four mounting pins seen near x=788,905,1288,1465 in R909_007.
# Depth is inferred. The staggered legs and the high rock on the right
# determine the conspicuously different heights of the four feet.
STANCES = {
    'hind_r': ((-.679, -.237, .979), (-.722, -.249, .548),
               (-.729, -.252, .521), (-.608, -.247, .316),
               (-.636, -.251, .294), (-.571, -.249, .221), (-.439, -.258, .174),
               (-.565, -.244, .159)),
    'hind_l': ((-.633, .193, .974), (-.501, .231, .563),
               (-.515, .238, .535), (-.517, .237, .328),
               (-.514, .24, .296), (-.464, .242, .241), (-.398, .262, .199),
               (-.553, .235, .158)),
    'fore_r': ((.591, -.39, .947), (.363, -.471, .758),
               (.316, -.476, .711), (.431, -.399, .554),
               (.446, -.391, .518), (.487, -.362, .446), (.608, -.347, .421),
               (.426, -.354, .333)),
    'fore_l': ((.607, .187, .954), (.654, .181, .74),
               (.661, .174, .707), (.665, .178, .547),
               (.697, .183, .511), (.722, .162, .438), (.821, .162, .417),
               (.617, .151, .344)),
}


def armature(key, points):
    # A slim steel cradle is visible between the articulations, with
    # shadows under the toes. Do not lower the feet to hide those gaps.
    a, b, c, d, h, m, toe, anchor = points
    side = -1 if key.endswith('r') else 1
    shaft_r = .014 if key.startswith('hind') else .0128
    k = V((anchor.x, anchor.y, h.z+.011))
    joint = b.lerp(c, .51)
    if key == 'hind_r':
        wrist = d+V((.018, .016, -.002))
        elbow = joint + V((.011, .027, .0))
    elif key == 'fore_l':
        wrist = V((anchor.x, anchor.y, d.z))
        elbow = joint+V((-.065, -.024, .0))
    else:
        wrist = d+V((-.025, -.018*side, .0))
        elbow = joint+V((-.021, -.03*side, .0))
    parts = [anchor-Z*.104, k, wrist, elbow, a + V((.01, -.029*side, .0))]
    path = [parts[0]]
    for u, v in zip(parts, parts[1:]):
        if (v-u).length > .077:
            path.extend((u.lerp(v, .147), u.lerp(v, .863)))
        path.append(v)
    rings([(x, shaft_r, shaft_r) for x in path], BRACE, 10, Y, .0, 1.)
    # Cross bolts meet the lower leg, the ankle block and the first
    # metapodials. The large shaft is behind the bone in frontal view.
    h1 = h.lerp(m, .59)
    pin(h1, V((anchor.x, anchor.y, h1.z)), .0062)
    pin(wrist, d, .0064)
    pin(elbow, b, .0076)
    pin(elbow, c, .007)
    pin(k, h, .006)
    pin(a, b, .0052)
    pin(c, d, .0054)
    pin(d, h, .0044)
    pin(a, spine(a.x), .0107)


def upper_leg(a, b, side):
    e = unit(b-a)
    # Broad upper articular cap and a descending fourth trochanter.
    shaft(a, b,
          ((.0, .031, .029), (.024, .053, .044), (.082, .059, .046),
           (.166, .049, .039), (.24, .038, .033), (.368, .032, .028),
           (.473, .033, .029), (.621, .029, .027), (.746, .034, .031),
           (.814, .039, .034), (.908, .054, .041), (.967, .05, .046),
           (1., .036, .034)), BONE, 15,
          (.008, side*.005, .0), Y, .077, .838, -.32*side, .045)
    # Offset femoral head and raised lateral crest.
    lump(a+V((.002, -.029*side, -.014)), .047, .044, .043,
         WORN, 13, e, X, .051, .872)
    taper(a+V((-.012, side*.044, -.018)),
          a.lerp(b, .289)+V((-.018, side*.024, .0)),
          .024, .02, BONE, 10, X, .244, (.002, side*.007, .0))
    shaft(a.lerp(b, .201)-X*.026, a.lerp(b, .596)-X*.024,
          ((.0, .01, .008), (.321, .017, .013), (.597, .015, .02),
           (.814, .011, .014), (1., .004, .006)), BONE, 9, (-.012, 0., 0.))
    # Distal lobes are distinct along the transverse axis.
    for k in (-1, 1):
        lump(b+V((.003*k, .027*k, .016)), .025, .046, .024,
             BONE if k == side else WORN, 11, e, Y, .113, .75)


def lower_leg(a, b, side):
    # Tibia and a separate, slender fibula. Keep the open slot between
    # their shafts large enough to read at normal playback size.
    shaft(a, b,
          ((0., .043, .039), (.042, .056, .053), (.112, .053, .052),
           (.181, .042, .039), (.271, .034, .031), (.453, .029, .024),
           (.589, .03, .026), (.713, .032, .028), (.842, .039, .032),
           (.935, .047, .036), (1., .036, .028)), BONE, 14,
          (-.014, -side*.008, .0), Y, .075, .831, side*.245, .041)
    s = a+V((-.024, .04*side, -.007))
    e = b+V((-.017, .022*side, .008))
    shaft(s, e, ((0., .011, .014), (.057, .023, .021),
                 (.16, .018, .017), (.284, .013, .012), (.581, .011, .01),
                 (.765, .013, .012), (.924, .016, .017), (1., .011, .013)),
          WORN, 10, (-.02, .014*side, -.007), Y, .074, .768, .17)
    taper(a+V((.043, 0., .0)), a.lerp(b, .577)+V((.012, .003, .0)),
          .022, .019, BONE, 10, Y, .281)
    lump(b+V((.007, -.012*side, .012)), .039, .033, .018,
         BONE, 11, b-a, Y, .087, .715)


def upper_arm(a, b, side):
    # Humerus with projecting deltopectoral crest, rounded proximal
    # expansion and a double distal condyle.
    flex = -.016 if side < 0 else -.031
    shaft(a, b,
          ((.0, .031, .03), (.053, .048, .051), (.144, .043, .054),
           (.279, .039, .044), (.397, .035, .036), (.54, .026, .028),
           (.654, .025, .025), (.772, .031, .023), (.861, .04, .037),
           (.945, .044, .044), (1., .033, .03)), BONE, 14,
          (flex, .022*side, .0), Y, .069, .839, .37*side, .057)
    lump(a+V((.003, -.012*side, -.01)), .044, .047, .032,
         WORN, 12, b-a, X, .078, .809)
    blade = a.lerp(b, .049)+V((.011, side*.037, .0))
    tip = a.lerp(b, .593)+V((-.004, .042*side, .0))
    shaft(blade, tip, ((.0, .009, .01), (.165, .021, .025),
                       (.418, .031, .026), (.745, .014, .02),
                       (1., .006, .011)), BONE, 10, (flex+.018, side*.018, .0),
          Y, .072, .728, -.17*side)
    for k in (-1, 1):
        lump(b+V((.004, .021*k, .009)), .023, .032, .019,
             BONE, 11, b-a, Y, .074, .814)


def lower_arm(a, b, side):
    # Ulna with a tall, irregular olecranon and a distinct radius.
    u = unit(b-a)
    shaft(a, b,
          ((0., .03, .038), (.067, .046, .054), (.196, .041, .052),
           (.337, .034, .039), (.498, .029, .026), (.617, .021, .02),
           (.779, .024, .022), (.909, .028, .023), (1., .022, .021)),
          BONE, 12, (-.012, .003*side, .0), Y, .069, .819, -.34*side, .048)
    q = a-u*.028+V((-.023, .0, .003))
    taper(a.lerp(b,.25)-X*.021, q, .031, .028, BONE, 10, Y, .529,
          (-.019, .002*side, .0))
    p = a+V((.032, -.016*side, -.005))
    q = b+V((.023, -.017*side, .007))
    shaft(p, q,
          ((0., .019, .017), (.079, .022, .019), (.31, .014, .014),
           (.649, .012, .011), (.832, .016, .014), (.948, .022, .02),
           (1., .018, .015)), WORN, 10, (.012, -.016*side, .0),
          Y, .069, .844, -.157*side)
    lump(b+V((.008, -.004*side, .004)), .028, .025, .016,
         BONE, 11, u, Y, .083, .757)


def toe_segment(a, b, w, material=BONE):
    w = min(w, (b-a).length*.761)
    shaft(a, b, ((.0, .72*w, .79*w), (.095, w, w), (.258, .823*w, .79*w),
                 (.517, .693*w, .733*w), (.756, .752*w, .81*w),
                 (.913, 1.018*w, .926*w), (1., .8*w, .78*w)),
          material, 8, (0., .0, min(.0021, (b-a).length*.036)), Y, .091, .701, .093)


def foot(heel, knuckle, tip, side, rear):
    # A compact spread of metapodials. The foreshortened toes partly
    # overlap in R909_007. Their hidden joints and lengths are estimates.
    front = unit(V((tip.x-knuckle.x, tip.y-knuckle.y, .0)))
    across = Z.cross(front)*side
    width = .0325 if rear else .028
    for i in (-1, 0, 1):
        lump(heel+across*width*i+Z*.002, .021, .019, .016,
             BONE if i else WORN, 9, Z, front, .081, .749)
    for i, (spread, length) in enumerate(((-1.474, .729), (-.495, .983),
                                          (.513, 1.), (1.472, .751))):
        a = heel+across*(spread*width*.883) - Z*rng.uniform(.0,.004)
        b = knuckle+across*(spread*width*1.056) + Z*(abs(spread)*.004)
        c = tip+across*(spread*width*1.436)-front*((1.-length)*.127)
        c.z += (abs(spread)-.47)*.009
        w = width*(.607 if rear else .65)*(1.085-abs(spread)*.082)
        # Terminal bones have flatter, slightly flared ends, short of
        # the thin blade-shaped tips. No modelled flesh or keratin sheath.
        toe_segment(a, b, w, BONE if i in (1, 2) else WORN)
        mid = b.lerp(c, .347)+Z*.004
        dist = b.lerp(c, .64)+Z*.005
        toe_segment(b, mid, w*.879)
        toe_segment(mid, dist, w*.86)
        shaft(dist, c,
              ((0., .968*w, .852*w), (.21, 1.12*w, .67*w),
               (.536, 1.06*w, .457*w), (.833, .695*w, .246*w),
               (1., .322*w, .099*w)), WORN, 10, (0., 0., .003),
              across, .081, .787)
    # The lateral edge has a shorter, receding ray.
    q = heel+across*(1.87*width)
    toe_segment(q, heel.lerp(knuckle, .569)+across*(1.947*width), width*.439)


def limbs():
    for key, row in STANCES.items():
        points = [V(p) for p in row]
        a, b, c, d, h, m, tip, anchor = points
        side = -1 if key.endswith('r') else 1
        rear = key.startswith('hind')
        name = ('左' if side > 0 else '右')+('后' if rear else '前')
        (upper_leg if rear else upper_arm)(a, b, side)
        (lower_leg if rear else lower_arm)(c, d, side)
        flush('展骨 · '+name+'肢与关节')
        foot(h, m, tip, side, rear)
        flush('展骨 · '+name+'足与趾节')
    for key, row in STANCES.items():
        armature(key, [V(p) for p in row])
    flush('展骨 · 足下四根托杆及关节暗撑')


# R908_006: the head is small. A shallow roof, one broad orbit, an
# elongated nasal opening and a narrow tapering gape are discernible.
# The reverse view, palate and the inset tooth rows are interpretations.
HEAD_X, HEAD_Y = 1.209, -.085
HEAD_LIFT = .014  # Raises the projected orbital centre by 2–3 pixels in R908_006.
# Distance from occiput, lower edge of upper jaw, skull roof, half-width
PROFILE = (
    (-.004, 1.116, 1.146, .029), (.006, 1.1068, 1.155, .053),
    (.021, 1.096, 1.166, .074), (.037, 1.088, 1.18, .088),
    (.058, 1.083, 1.192, .098), (.078, 1.088, 1.201, .102),
    (.088, 1.093, 1.207, .103), (.107, 1.096, 1.211, .107),
    (.125, 1.095, 1.217, .106), (.147, 1.100, 1.219, .10),
    (.166, 1.106, 1.224, .098), (.186, 1.11, 1.226, .094),
    (.204, 1.116, 1.227, .087), (.224, 1.128, 1.231, .078),
    (.241, 1.14, 1.232, .073), (.258, 1.148, 1.236, .068),
    (.274, 1.154, 1.237, .064), (.293, 1.160, 1.238, .06),
    (.308, 1.165, 1.236, .059), (.324, 1.169, 1.232, .059),
    (.34, 1.173, 1.229, .058), (.357, 1.177, 1.224, .057),
    (.369, 1.181, 1.217, .054), (.383, 1.182, 1.214, .047),
    (.4, 1.185, 1.209, .041), (.412, 1.187, 1.202, .032),
    (.419, 1.189, 1.196, .019))
ORBIT = ((.142, 1.151), (.147, 1.137), (.155, 1.131), (.168, 1.128),
         (.182, 1.131), (.191, 1.138), (.201, 1.147), (.21, 1.16),
         (.215, 1.173), (.216, 1.187), (.21, 1.199), (.198, 1.205),
         (.185, 1.207), (.17, 1.204), (.158, 1.195), (.149, 1.183),
         (.144, 1.168))
NARIS = ((.290, 1.182), (.299, 1.178), (.307, 1.18), (.316, 1.184),
         (.329, 1.192), (.341, 1.201), (.347, 1.211), (.34, 1.218),
         (.329, 1.218), (.317, 1.216), (.307, 1.211), (.296, 1.201),
         (.289, 1.19))


def skull_side(x, z, side):
    lo, hi, half = smooth(PROFILE, x)
    t = max(-1., min(1., (z-(lo+hi)*.5)/(.5*(hi-lo))))
    # A deep temporal depression, angular jugal, high brow and rounded
    # tip. Work in real units to preserve the small openings.
    def feature(cx, cz, sx, sz):
        return exp(-((x-cx)/sx)**2-((z-cz)/sz)**2)
    width = half*(.979-.117*t-.315*t*t-.039*t*t*t)
    width -= .026*feature(.087, 1.148, .039, .018)
    width -= .013*feature(.063, 1.169, .024, .018)
    width += .011*feature(.142, 1.115, .071, .009)
    width += .013*feature(.176, 1.204, .047, .012)
    width -= .016*feature(.248, 1.176, .022, .022)
    width += .008*feature(.225, 1.215, .052, .008)
    width += .007*feature(.384, 1.189, .029, .005)
    width += .0022*sin(103*x+side)*cos(158*z-.75*side)
    return V((HEAD_X+x, HEAD_Y+side*width+.008*x, z))


def cranium():
    """A manually profiled shell with two genuine through-openings.

    Triangulate the paired sides around the eye and nostril. Separate ring
    strips connect them along the dome, palate and inside both foramina.
    No Boolean modifiers or image-driven geometry are required.
    """
    outer = ([(x, low) for x, low, high, w in PROFILE]
             + [(x, high) for x, low, high, w in reversed(PROFILE)])
    contours = [outer, list(ORBIT), list(NARIS)]
    polygons = [a+[a[0]] for a in contours]
    def valid(x, z):
        return inside(x, z, polygons[0]) and not any(
            inside(x, z, h) for h in polygons[1:])
    points, segments, edge_data = [], [], {}
    for group, contour in enumerate(contours):
        first = len(points)
        centre = sum((V(row) for row in contour), V((0., 0.)))/len(contour)
        for i, (x, z) in enumerate(contour):
            j = len(points)
            pt = V((x, z))
            points.append(pt)
            segments.append((j, first+(i+1) % len(contour)))
            before = V(contour[i-1])
            after = V(contour[(i+1) % len(contour)])
            tangent = unit(unit(pt-before)+unit(after-pt))
            normal = V((tangent[1], -tangent[0]))
            edge_data[j] = group, centre, normal
    # Extra vertices fill the broad cheeks, avoiding long planar fans.
    for i in range(60):
        x0 = .002 + .00694*i
        for j in range(24):
            x = x0+rng.uniform(-.0017, .0017)
            z = 1.089+.0062*j+rng.uniform(-.0015, .0015)
            if not valid(x, z):
                continue
            p = V((x, z))
            ok = True
            for a, b in segments:
                v = points[b]-points[a]
                u = min(1., max(.0, v.dot(p-points[a])/v.length_squared))
                if (p-points[a]-u*v).length_squared < .00348**2:
                    ok = False
                    break
            if ok:
                points.append(p)
    coords, _, tri, source, _, _ = delaunay_2d_cdt(points, segments, [], 0, 1e-7)
    check(len(coords) == len(points) and all(len(s) == 1 for s in source))
    vs, fs = [], []
    for side in (-1, 1):
        for p, origins in zip(coords, source):
            v = skull_side(p[0], p[1], side)
            if origins[0] not in edge_data:
                v.y += rng.uniform(-.0018, .0018)
            vs.append(v)
    count = len(coords)
    surface_edges = set()
    for a, b, c in tri:
        p, q, r = coords[a], coords[b], coords[c]
        if not valid(*((p+q+r)/3)):
            continue
        if (q-p).cross(r-p) < 0.:
            b, c = c, b
        fs.extend(((a, b, c), (c+count, b+count, a+count)))
        for i, j in ((a, b), (b, c), (c, a)):
            if (j, i) in surface_edges:
                surface_edges.remove((j, i))
            else:
                surface_edges.add((i, j))
    actual={tuple(sorted((source[a][0],source[b][0]))) for a,b in surface_edges}
    expect={tuple(sorted((a,b))) for a,b in segments}
    check(actual == expect)
    joins = {}
    for k, item in enumerate(source):
        if item[0] not in edge_data:
            continue
        group, centre, normal = edge_data[item[0]]
        v = coords[k]
        joins[k] = [k]
        for j in range(1, 14):
            t = j/14
            h = sin(pi*t)
            if not group:
                lo, hi, hw = smooth(PROFILE, v.x)
                bulge = min(hw*.227, (hi-lo)*.20,
                            .014 if normal[1] > 0. else .0078)
                p = v + normal*(h*bulge*(.93+rng.uniform(-.075, .09)))
            else:
                p = centre+(v-centre)*(1.-.128*sin(2*pi*t)**2-.062*h)
            q = vs[k].lerp(vs[k+count], .5-.5*cos(pi*t))
            q.x, q.z = HEAD_X+p.x, p.y
            joins[k].append(len(vs))
            vs.append(q)
        joins[k].append(k+count)
    dark = []
    for i, j in sorted(surface_edges):
        a, b = joins[i], joins[j]
        group = edge_data[source[i][0]][0]
        for h in range(len(a)-1):
            if group and 2 <= h <= 11:
                dark.append(len(fs))
            fs.append((b[h], a[h], a[h+1], b[h+1]))
    mesh(vs, fs, BEAK, True)
    shell = flush('展骨 · 颅盖、眶孔及鼻孔')
    shell.location.z += HEAD_LIFT
    shell.data.materials.append(mats[JOINT])
    for j in dark:
        shell.data.polygons[j].material_index = 1


def face_bones(side):
    # Low ridges around the orbit, a curved cheek arch and a temporal
    # shelf. The ridges follow the surface and stop short of the apertures.
    ridges = [
        [(.106, 1.169, .006), (.127, 1.185, .008), (.143, 1.198, .009),
         (.161, 1.21, .011), (.184, 1.215, .01), (.207, 1.213, .009),
         (.222, 1.2, .007), (.233, 1.183, .004)],
        [(.041, 1.114, .005), (.062, 1.117, .008), (.109, 1.12, .0085),
         (.147, 1.12, .0098), (.176, 1.12, .007), (.194, 1.129, .007),
         (.214, 1.145, .006), (.229, 1.17, .0055), (.234, 1.18, .003)],
        [(.075, 1.169, .004), (.092, 1.182, .007), (.126, 1.189, .006),
         (.147, 1.189, .005), (.154, 1.198, .002)],
        [(.279, 1.173, .003), (.298, 1.171, .004), (.319, 1.179, .0043),
         (.337, 1.188, .004), (.354, 1.198, .002)]]
    for i, profile in enumerate(ridges):
        ring = [(skull_side(x, z, side)-Y*side*.001, w*.855, w*.811)
                for x, z, w in profile]
        rings(ring, BEAK if i != 1 else PLATE, 9, Z, .109, .724)
    # Posterolateral flange and articular block beside the hinge.
    p = skull_side(.053, 1.176, side)
    q = p+V((-.038, side*.016, -.015))
    taper(p+X*.015, q, .017, .014, BEAK, 11, Y, .322,
          (.0, .006*side, .006))
    lump(skull_side(.079, 1.098, side)-Y*side*.008,
         .03, .017, .017, WORN, 11, Z, X, .094)
    # Concealed occipital condyles meet the last cervical arch.
    lump((1.229, HEAD_Y+.026*side, 1.119), .035, .021, .023,
         WORN, 10, Z, X, .087)


def mandible(side):
    pts = [(V((HEAD_X+x, HEAD_Y+side*y, z)), w, h) for x, y, z, w, h in (
          (.038, .062, 1.095, .011, .01), (.056, .071, 1.089, .016, .017),
          (.089, .073, 1.083, .017, .021), (.136, .072, 1.088, .016, .022),
          (.159, .071, 1.086, .016, .021), (.187, .067, 1.084, .014, .021),
          (.222, .059, 1.088, .011, .018), (.255, .051, 1.095, .010, .018),
          (.292, .042, 1.106, .01, .017), (.32, .035, 1.113, .012, .018),
          (.355, .027, 1.123, .015, .016), (.383, .019, 1.134, .014, .014),
          (.398, .012, 1.142, .01, .011), (.408, .008, 1.149, .006, .007))]
    rings(pts, PLATE, 13, Y, .082, .721, -.241*side)
    # Coronoid flange rises just inside the cheek, leaving the angled
    # gap visible under the upper tooth row.
    a = pts[4][0]-Y*side*.007
    b = V((HEAD_X+.121, HEAD_Y+.057*side, 1.123))
    shaft(a, b, ((0., .029, .012), (.177, .035, .012), (.449, .023, .01),
                 (.914, .011, .007), (1., .006, .005)), PLATE, 10, (0., 0., 0.), X)
    # Restrained, closely set edges. Small posterior teeth are hidden.
    for i in range(12):
        x = .201+i*.0109
        lo = smooth(PROFILE, x)[0]
        top = V((HEAD_X+x, HEAD_Y+side*(.051-(x-.201)*.112), lo-.001))
        size = .0076*sin(pi*(i+1)/14)+.0044
        taper(top, top+V((-.002, -.002*side, -size)), .0051, .0035,
              ENAMEL, 7, X, .546)
        if i >= 9:
            continue
        x += .025
        h = 1.102+.285*(x-.222)
        base = V((HEAD_X+x, HEAD_Y+side*(.059-.239*(x-.222)), h-.004))
        taper(base, base+V((.001, -.001*side, size*.781)), .0046, .0035,
              ENAMEL, 7, X, .441)


def head():
    cranium()
    for side in (-1, 1):
        face_bones(side)
    flush('展骨 · 颧弓与眉脊').location.z += HEAD_LIFT
    for side in (-1, 1):
        mandible(side)
    shaft((1.552, HEAD_Y, 1.117), (1.625, HEAD_Y, 1.15),
          ((0., .008, .008), (.354, .027, .013), (.686, .03, .016),
           (.896, .022, .012), (1., .009, .006)), PLATE, 13,
          (.001, .0, -.004), Y, .076, .823)
    flush('展骨 · 下颌与齿缘').location.z += HEAD_LIFT


# Stone plinth on the white shelf. The two front supports rise out of
# nearly black, deeply weathered ledges. To the rear, the same relief
# flattens into a low, paler incline with rows of rounded projections.
def union(a, b, width):
    """Round off a contact between two surfaces described by isovalues."""
    return np.minimum(a, b)-(.25/width)*np.maximum(0., width-np.abs(a-b))**2


def noise_at(points, scale, offset):
    from mathutils.noise import noise
    xyz = points * np.array(scale) + np.array(offset)
    return np.fromiter((noise(tuple(p), noise_basis='PERLIN_NEW') for p in xyz),
                       float, len(points))


def slope(x, y, r):
    # Smoothly connected pebbles just visible in the upper view. Preserve
    # the shadow line below each suspended hind foot in R909_007.
    h = .015+.011*np.sin(9*x+7*y)
    h += .155*np.maximum(0., 1.-(r/.861)**2.15)**1.427
    h += .022*np.exp(-((x+.515)/.263)**2-(y/.484)**2)
    stones = [
        (-.58, -.234, .11, .174, .128, .045, .09),
        (-.47, -.209, .103, .13, .087, .042, .214),
        (-.437, .153, .137, .139, .157, .035, .4),
        (-.328, .212, .142, .121, .102, .032, -.06),
        (-.121, .126, .169, .107, .079, .048, 1.04),
        (-.276, -.418, .11, .122, .095, .049, .21),
        (-.164, -.588, .073, .144, .106, .05, -.31),
        (-.607, .268, .089, .105, .116, .044, -.14),
        (-.057, .481, .104, .176, .116, .076, -.23),
        (.252, .47, .082, .166, .144, .047, .66),
        (.093, -.518, .079, .112, .089, .061, 1.43)]
    for j in range(92):
        u = rng.uniform(.046, .783)
        a = rng.uniform(1.26, 4.996)
        xx, yy = u*cos(a), u*sin(a)
        if ((xx+.54)**2+(yy+.224)**2 < .206**2
                or (xx+.446)**2+(yy-.16)**2 < .162**2):
            continue
        w = rng.uniform(.032, .105)
        k = min(rng.uniform(.34, .572)*w, .044)
        z = .016+.16*(1.-(u/.861)**2.15)**1.427-.346*k
        stones.append((xx, yy, z, w, w*rng.uniform(.56, .916), k, a+.74))
    for xx, yy, z, w, d, height, angle in stones:
        a, b = x-xx, y-yy
        u = (a*cos(angle)+b*sin(angle))/w
        v = (b*cos(angle)-a*sin(angle))/d
        # Extension beyond the visible surface quickly falls away, so the
        # profile forms a rounded slope with a shallow crease at its foot.
        sq = 1.-u*u-v*v
        cap = z + height*np.sqrt(np.maximum(0., sq))+.073*np.minimum(0., sq)
        h = -union(-h, -cap, .027)
    pos = np.column_stack((x.ravel(), y.ravel(), h.ravel()))
    for size, relief in ((6.4, .038), (12.51, .022), (25.93, .014), (42.16, .008)):
        h += relief*noise_at(pos, size, size*.153).reshape(h.shape)
    for x0, y0, height in ((-.549, -.24, .151), (-.46, .24, .179)):
        distance = ((x-x0)/.189)**4+((y-y0)/.145)**4
        h = np.minimum(h, height+.029*distance+.004*np.sin(47*y+16*x))
    edge = np.clip((.864-r)/.084, .0, 1.)**.73
    return .019+np.maximum(0., h-.019)*edge


def rocks(x, y, z):
    # The overhanging front, its saddle, the lower outcrop to the right
    # of the animal and the two small top shelves. All points are model
    # coordinates, referenced to the feet and the four support rods.
    field = .8
    for xx, yy, zz, w, d, h, angle, incline, roundness, blend in (
        (.453, -.057, .121, .284, .394, .135, .105, .029, 2.4, .08),
        (.532, -.302, .139, .141, .108, .115, .293, .057, 2.8, .068),
        (.471, -.131, .207, .259, .238, .101, .317, .052, 2.7, .054),
        (.351, -.404, .171, .121, .143, .128, .194, .132, 2.5, .023),
        (.334, -.464, .267, .117, .128, .054, .017, .091, 2.9, .047),
        (.469, -.334, .281, .135, .124, .068, .028, .145, 2.6, .067),
        (.509, -.337, .355, .125, .104, .037, -.08, .066, 3.3, .024),
        (.619, -.145, .223, .175, .229, .109, .063, .105, 2.5, .038),
        (.645, .107, .221, .167, .193, .128, -.281, .113, 2.4, .049),
        (.721, .152, .259, .115, .151, .087, .023, .105, 2.67, .083),
        (.693, .142, .331, .115, .114, .044, .246, .106, 2.8, .027),
        (.727, .166, .374, .083, .092, .021, .138, .052, 3.4, .022),
        (.292, .204, .181, .168, .16, .112, -.782, .027, 2.5, .093),
        (.314, .384, .139, .159, .129, .095, -.662, .083, 2.5, .063),
        (.122, -.238, .152, .111, .157, .07, -.438, .179, 2.4, .042),
        (.174, -.36, .101, .203, .081, .048, -.281, .043, 2.65, .034),
        (.175, -.405, .092, .139, .101, .051, -.113, .102, 2.61, .058),
        (.493, -.498, .072, .144, .096, .064, .0, .137, 2.64, .091),
        (.625, -.317, .067, .095, .126, .056, .445, .062, 2.5, .044)):
        a, b = x-xx, y-yy
        u = (a*cos(angle)+b*sin(angle))/w
        v = (b*cos(angle)-a*sin(angle))/d
        t = (z-zz)/h-incline*(u+.72*v)
        f = (np.abs(u)**roundness+np.abs(v)**roundness+np.abs(t)**roundness)
        level = (f**(1./roundness)-1.)*min(w, d, h)
        field = union(field, level, blend)
    # Vary the strata laterally. Add real cuts and indentations to the
    # outline in addition to the grain in the shader.
    where = np.nonzero(np.abs(field) < .056)
    pos = np.column_stack((x[:, :, 0][where[:2]], y[:, :, 0][where[:2]], z.ravel()[where[2]]))
    u, v, w = pos.T
    displaced = .014*noise_at(pos, (7.5, 7.9, 17.3), .219)
    displaced += .009*noise_at(pos, (18.3, 16.5, 32.), 3.418)
    displaced += .006*noise_at(pos, (34.1, 31.5, 35.3), .871)
    displaced += .012*np.cos(2.4*u+v-14.*w)*np.exp(-((v+.36)/.294)**2)
    layer = w+.019*u+.05*v+.015*np.cos(21.*u+3.4*v)
    for cut in (.099, .128, .219, .291, .341):
        displaced += .014*np.exp(-((layer-cut)/.0097)**2)
    # The visible deep vertical crevice is off centre, between the lower
    # outcrop and the higher of the two platforms, beneath the right arm.
    b = u-.437-.048*np.sin(14*w)
    displaced += .043*np.exp(-(b/.037)**2-((v+.49)/.108)**2-((w-.222)/.14)**4)
    displaced += .023*np.exp(-((u-.457)/.132)**2-((v+.235)/.069)**2)
    displaced += .028*np.exp(-((u-.71)/.037)**2-((v+.017)/.192)**2-((w-.292)/.055)**2)
    field[where] += displaced*np.clip((.405-w)/.074, .24, 1.)
    return field


def surface(field, size):
    """Extract a quad surface net. One point per intersected cell, one
    quadrilateral per sign change, with an inset fan under the rim.
    """
    eye = np.eye(3, dtype=int)
    # Avoid a non-manifold saddle when a narrow groove exactly straddles
    # opposite corners of a sampled face. Remove its weakest inside corner.
    for attempt in range(8):
        changed = False
        for axis in range(3):
            neg = (field < 0.).transpose(axis, (axis+1) % 3, (axis+2) % 3)
            a, b = neg[:, :-1, :-1], neg[:, 1:, :-1]
            c, d = neg[:, 1:, 1:], neg[:, :-1, 1:]
            bad = np.argwhere((a == c) & (b == d) & (a != b))
            if not len(bad):
                continue
            patch = field.transpose(axis, (axis+1) % 3, (axis+2) % 3)
            for i, j, k in bad:
                vals = patch[i, j:j+2, k:k+2]
                idx = np.argmax(np.where(vals < 0., vals, -np.inf))
                vals.flat[idx] = .0001
                changed = True
        if not changed:
            break
    check(not changed)
    inside_field = field < 0.
    face_list, point_list = [], []
    for axis, step in enumerate(eye):
        p = np.argwhere(np.diff(inside_field, axis=axis))
        # Surface is open on the underside of layer zero.
        p = p[p[:, 2] > 0]
        a = field[tuple(p.T)]
        b = field[tuple((p+step).T)]
        at = p+(a/(a-b))[:, None]*step
        e, f = eye[(axis+1) % 3], eye[(axis+2) % 3]
        cells = p[:, None, :]+np.array([-e-f, -f, 0*step, -e])
        cells[a >= 0.] = cells[a >= 0., ::-1, :]
        face_list.append(cells)
        point_list.append(at)
    cells = np.concatenate(face_list).reshape(-1, 3)
    pts = np.repeat(np.concatenate(point_list), 4, axis=0)
    active, index = np.unique(np.ravel_multi_index(cells.T, field.shape),
                              return_inverse=True)
    coords = np.column_stack([np.bincount(index, a) for a in pts.T])
    coords /= np.bincount(index)[:, None]
    coords = (coords-np.array([field.shape[0]//2, field.shape[1]//2, .5]))*size
    faces = index.reshape(-1, 4)
    layers = np.unravel_index(active, field.shape)
    on_rim = layers[2] == 0
    coords[on_rim, 2] = 0.
    quads = on_rim[faces]
    i, j = np.nonzero(quads & np.roll(quads, -1, axis=1))
    a, b = faces[i, j], faces[i, (j+1) % 4]
    k = len(coords)
    check(len(a) == np.sum(on_rim) and np.array_equal(np.sort(a), np.sort(b)))
    bottom = np.column_stack([b, a, np.full(len(b), k)])
    return np.vstack((coords, (0., 0., .0032))), faces, bottom, layers


def pedestal():
    rng.seed(72148)
    size = .011
    n = int(.92/size)
    x, y = np.mgrid[-n:n+1, -n:n+1]*size
    z = (np.arange(0, int(.49/size))-.5)[None, None, :]*size
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    rim = (.861 + .008*np.cos(12*a) + .006*np.sin(19*a+.26)
           + .003*np.cos(41*a-.45) + .001*np.sin(67*a))
    sand = z-slope(x, y, r)[:, :, None]
    slate = rocks(x[:, :, None], y[:, :, None], z)
    # Suppress cavities smaller than the sampling interval while keeping
    # the visible overhanging lip of the high rock.
    for axis in (0, 1, 2):
        slate = .576*slate+.212*(np.roll(slate, 1, axis)+np.roll(slate, -1, axis))
    raw = union(sand, slate, .053)
    # Close isolated sub-centimetre voids where adjacent ledges merge.
    slit = np.maximum(raw[:, :, :-2], raw[:, :, 2:])
    raw[:, :, 1:-1] = np.minimum(raw[:, :, 1:-1], slit)
    field = np.maximum(raw, (r-rim)[:, :, None])
    field[:, :, 0] = field[:, :, 1]
    vs, quads, bottom, at = surface(field, size)
    # Flake scars are irregular and shallow. The base stays exactly on
    # the shelf. Preserve the visible clearances just below the toes.
    h = vs[:, 2]
    rough = noise_at(vs, (33.17, 34.88, 33.63), 8.068)
    h += .009*rough*np.clip((h-.023)/.055, .0, 1.)
    mesh(vs.tolist(), quads.tolist()+bottom.tolist(), SAND, True)
    stone = flush('展台 · 砂色缓坡与前足下的两级墨灰岩台')
    # Paint the transition as a named scalar point attribute, editable
    # without remeshing. Both colours share the same continuous surface.
    weights = np.clip(.5+(sand[at]-slate[at])*14., .0, 1.)
    attribute = stone.data.attributes.new('墨灰层', 'FLOAT', 'POINT')
    attribute.data.foreach_set('value', np.append(weights, .0).astype(np.float32))


def build():
    rng.seed(908909)
    palette()
    collection('03 · 图书与文化/图书馆/圆架上的展品')
    with place('图书馆 · 长尾骨架与石座', ORIGIN[0], ORIGIN[1], YAW, ORIGIN[2]) as root:
        root['依据'] = 'R908_006 上方斜视，R909_007 南侧平视。取点与估计见 C132。'
        root['说明'] = '按照片重建陈列姿态。展品物种、年代和真伪未核。局部形状、骨数、支架及尺寸有推定。'
        root['基准'] = '局部 Z=0 为同心书架顶板上表面。局部 X 朝吻端。'
        caudals()
        vertebral_column()
        for side in (-1, 1):
            rng.seed(907750+side)
            centres = rib_cage(side)
            girdles(side)
            armour(side, centres)
        rng.seed(908749)
        limbs()
        rng.seed(908757)
        head()
        pedestal()
