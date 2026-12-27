"""Material palette, entirely procedural. Values supplied in display sRGB."""
import bpy
from core import *

def new(nt,kind,x,y,label=''):
    t=nt.nodes.new('ShaderNode'+kind)
    t.location=(x,y)
    t.label=label
    return t

def mat(key,hex,rough=.64,metal=.0,glow=0,grain=None,spec=.36,coat=0):
    if key in mats:raise ValueError(key)
    ob=mats[key]=DB.materials.new(key)
    ob.use_nodes=True
    col=rgb(hex);ob.diffuse_color=col;ob.roughness=rough;ob.metallic=metal
    nt=ob.node_tree;wire=nt.links.new
    node=nt.nodes.get('Principled BSDF');node.location=(100,230)
    nt.nodes.get('Material Output').location=(450,220)
    b=node.inputs
    for k,v in [('Base Color',col),('Roughness',rough),('Metallic',metal),('Specular IOR Level',spec),('Coat Weight',coat)]:
        b[k].default_value=v
    if glow:
        b['Emission Color'].default_value=col
        b['Emission Strength'].default_value=glow
        ob.cycles.emission_sampling='NONE'
    if grain:
        scale,contrast,relief=grain
        p=new(nt,'NewGeometry',-930,200);n=new(nt,'TexNoise',-702,190)
        n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=4.4
        n.inputs['Roughness'].default_value=.65
        wire(p.outputs['Position'],n.inputs[0])
        ramp=new(nt,'ValToRGB',-422,210)
        for e,t,f in zip(ramp.color_ramp.elements,(.27,.73),(1-contrast,1+.78*contrast)):
            e.position=t;e.color=tuple(x*f for x in col[:3])+(1,)
        wire(n.outputs['Fac'],ramp.inputs[0]);wire(ramp.outputs[0],b['Base Color'])
        if relief:
            bump=new(nt,'Bump',-220,-120);bump.inputs['Strength'].default_value=.39;bump.inputs['Distance'].default_value=relief
            wire(n.outputs[0],bump.inputs['Height']);wire(bump.outputs[0],b['Normal'])
    return ob

def grid(name,base,alt,mortar,height,length,width,rough,shift=0,vertical=False,angle=0):
    o=mat(name,base,rough)
    nt=o.node_tree;links=nt.links.new;b=nt.nodes.get('Principled BSDF').inputs
    geom=new(nt,'NewGeometry',-1360,280)
    if vertical:
        sep=new(nt,'SeparateXYZ',-1150,310)
        links(geom.outputs['Position'],sep.inputs[0])
        add=new(nt,'Math',-940,380);add.operation='ADD'
        for j in (0,1):links(sep.outputs[j],add.inputs[j])
        xyz=new(nt,'CombineXYZ',-735,380)
        links(add.outputs[0],xyz.inputs[0]);links(sep.outputs[2],xyz.inputs[1])
        feed=xyz.outputs[0]
    elif angle:
        rot=new(nt,'VectorRotate',-930,340)
        links(geom.outputs['Position'],rot.inputs[0]);rot.inputs['Angle'].default_value=angle
        feed=rot.outputs[0]
    else:feed=geom.outputs['Position']
    tile=new(nt,'TexBrick',-500,370)
    links(feed,tile.inputs[0]);tile.offset=shift;tile.offset_frequency=2
    for k,v in [('Color1',rgb(base)),('Color2',rgb(alt)),('Mortar',rgb(mortar)),('Scale',1.),('Mortar Size',width*.5),('Mortar Smooth',.36),('Brick Width',length),('Row Height',height)]:tile.inputs[k].default_value=v
    noise=new(nt,'TexNoise',-500,-67)
    links(geom.outputs['Position'],noise.inputs[0]);noise.inputs['Scale'].default_value=21;noise.inputs['Detail'].default_value=4
    blend=new(nt,'MixRGB',-223,295);blend.blend_type='MULTIPLY';blend.inputs[0].default_value=.35
    links(tile.outputs['Color'],blend.inputs[1]);links(noise.outputs[0],blend.inputs[2]);links(blend.outputs[0],b['Base Color'])
    bump=new(nt,'Bump',-206,-10);bump.invert=True;bump.inputs['Strength'].default_value=.39;bump.inputs['Distance'].default_value=.006
    links(tile.outputs['Fac'],bump.inputs['Height']);links(bump.outputs[0],b['Normal'])
    return o

def palette():
    for k,h in {
     '象牙':'f0ebdd','玉白':'f6f3e9','灰白':'d4d4cb','浅米':'e8dac2','黄砂':'c6ac85','杏':'e6b88e',
     '赤陶':'b16149','赭红':'994b39','陶土':'a05d43','粉砖':'cf8d78','中灰':'888985','银灰':'acb3b6','烟':'656569',
     '石灰':'b6b0a4','女儿墙':'bdbbb5','玄':'29333a','碳黑':'141f25','死黑':'0e1319','防水':'636166','沥青瓦':'414247',
     '屋瓦':'7f4d42','金黄':'f7be53','地大蓝':'12487d','藏青':'173a64','白线':'f1eedd','蓝线':'82a8bf','国槐':'3c5732',
     '缎红':'ba2927','绛红':'862627','橙红':'e45039','绿松':'2c8980','草场':'558354','草场深':'44754b',
     '亚麻':'b39978','厚纸':'dfd7be','伞红':'d44441','蓝灰':'53616c','远楼':'b0aba6','远窗':'75808a','远台':'948e87',
     '棕':'724633','灰蓝':'93acb8','紫灰':'685e65','深蓝':'203c60','青':'548773','海蓝':'427494','橙':'ef8729','橘':'cd4e29',
     '白桦':'c8c6b7','楼道':'585152','灰影':'74746c','停车线':'b0ac9e','墙脚':'926450','浅红':'b27261','院砖':'b19a80',
     '白铝':'e5e3dc','淡黄':'e4d4ae','宿舍':'b85f3e','室内':'3c3128','金石':'c59866','银杏叶':'db993a','暗黄':'b7792a',
     '松针':'2e492e','嫩叶':'85a043','杉叶':'45663a','花枝':'597428','绣球':'fae4b7','花黄':'ffc63b','花红':'d42e26','月季':'d04f61',
     '紫花':'b78cb7','粉花':'ffd1c8','叶尖':'a2af66','深草':'355738','红枫':'a03b2e','茎':'516730'
    }.items():mat(k,h)
    for k,h,r,m in [('拉丝钢','b4b9b9',.34,.78),('亮钢','c7cccc',.22,.9),('不锈钢','9da3a4',.31,.77),
        ('铝窗','c1c4be',.31,.56),('铝边','e0e0d9',.34,.35),('深铝','39444c',.32,.48),
        ('铁艺','283135',.39,.64),('黑钢','1c262b',.39,.53),('黑漆','202525',.25,.38),
        ('门铜','9e7c53',.28,.66),('鎏金','e6b472',.28,.68),('红漆','b62a20',.35,.21),('天蓝漆','276e94',.34,.38),
        ('深蓝漆','174985',.29,.25),('锈钢','664234',.57,.46),('铅灰','737f82',.35,.48),
        ('檐口','928b81',.51,.3),('柚木','ab6b3a',.42,0),('瓷白','e2e1da',.3,.11)]:
        mat(k,h,r,m,coat=.08)
    for k,h,r,f in [('校名红','d4261c',.32,.24),('金字','f6c16a',.3,.28),('白字','f8f7e9',.33,.19),
        ('灯箱','ffc379',.3,2.1),('暖灯','ffca86',.24,7),('冷灯','ffe6c8',.23,4.8),('彩灯','ffbe4b',.3,4.5)]:
        mat(k,h,r,.33,f)
    for k,h,r,g in [
        ('石板','aaa69f',.63,(7,.3,.006)),('深石','555253',.48,(7,.45,.008)),
        ('门石','dad6c9',.42,(24,.37,.005)),('大理石','e9e6d9',.38,(2,.18,.002)),
        ('裸砼','a8a29b',.75,(2,.39,.004)),('白涂层','e0ded4',.66,(3.1,.18,.004)),
        ('灰粉刷','aba9a7',.73,(3.3,.24,.003)),('米粉刷','dfc7a0',.68,(5,.17,.005)),
        ('红粉刷','b66048',.73,(4.8,.24,.005)),('屋面','858380',.79,(1.3,.37,.008)),
        ('白钢顶','c5cac9',.54,(.96,.12,0)),('建筑顶','9a9b97',.74,(.48,.22,.008)),
        ('花岗红','854236',.33,(19,.77,.003)),('花岗灰','989695',.54,(24,.59,.004)),
        ('红座','6d3731',.26,(23,.68,.003)),('白石','e2dac9',.61,(6,.27,.004)),
        ('杨皮','5c5145',.8,(5,.81,.041)),('刷白','dad7c5',.77,(6,.65,.029)),('树皮','453629',.87,(6,.74,.027)),
        ('木板','885339',.52,(2,.6,.008)),('河石','9e9b8e',.68,(5,.66,.013)),
        ('旧道','676665',.8,(5,.25,.016)),('道路','515258',.69,(23,.39,.008)),('橡胶','1e2328',.73,(24,.28,0)),
        ('跑道','b45643',.67,(9,.21,.003)),('塑胶绿','43827b',.67,(7,.23,.003)),('漆橘','cb8062',.66,(9,.22,.004)),
        ('苔','737944',.84,(3,.74,.012)),('地被','6d803e',.84,(1.8,.78,.013)),('短草','839045',.84,(2.8,.67,.01)),
        ('种植土','564333',.92,(4,.72,.017)),('斑岩','8e7f70',.65,(3,.79,.014)),('片麻岩','696263',.59,(9,.82,.021)),
        ('草坪','557435',.82,(6,.54,.009)),('林阴','45512a',.89,(3.3,.78,.015)),('灰面','98958f',.67,(6,.32,.017)),('水泥','b9b3a7',.74,(12,.31,.01)),
        ('水波','194048',.12,(3,.5,.009))]:
        mat(k,h,r,.34 if k=='水波' else 0,grain=g)
    for k,h in enumerate(['2e424d','394d56','28383f','455860','29414b','405863','6e787a','555a57']):
        mat('玻'+str(k),h,.145+.019*(k%4),.46,spec=.51,coat=.14)
    for k,h in enumerate(['bf8654','f8c482','edaf61','efdbb6']):
        win=mat('亮'+str(k),h,.213,.461,.8+(.26*k),coat=.176)
        daylight=rgb(['38505b','445765','696661','839199'][k])
        win.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=daylight
        win.diffuse_color=daylight
    for name,col,width,length in [
        ('红机砖','af604b',.083,.25),('旧红砖','9b4836',.083,.25),('柱砖','b8624e',.066,.23),
        ('浅陶砖','c67958',.092,.264),('学生楼砖','bb6042',.084,.26)]:
        grid(name,col,'8d4637','bfab94',width,length,.006,.8,.5,True)
    grid('干挂','ded5c9','ebe4d5','948f85',.68,1.12,.013,.56,vertical=True)
    grid('灰挂板','a8adb1','b1b3af','63686b',.9,1.44,.016,.51,vertical=True)
    grid('瓷砖','f1f0e9','dcdcd3','aea89f',.15,.15,.005,.49,vertical=True)
    grid('门柱','e1ddd3','e6e1d6','8c8278',1.23,1.55,.012,.46,vertical=True)
    grid('广场石','d6c6b5','c7bbae','887f76',.79,1.11,.008,.58)
    grid('院铺','cac7bf','b9b6ad','7c7973',.6,.6,.009,.64)
    grid('通砖','c3beb2','9e9a93','6e6862',.197,.341,.008,.72,.5)
    grid('防滑砖','b4b0a7','a3a09d','756e6b',.32,.32,.012,.76)
    grid('天台砖','acaaa4','96948c','706d65',.47,.47,.014,.72)
    grid('赭路','c27d5c','b87257','897763',.21,.28,.007,.74,.5)
    grid('石径','bcb8a9','adaca1','676459',.59,.85,.018,.73,.5)
    grid('水磨石','ddd6cc','cfc3b5','87827c',1.24,1.24,.011,.44,angle=.7854)
    for k,h in [('墨叶','314335'),('国槐叶','617343'),('嫩梢','84a44f'),('杨叶','7c8f46'),
                ('梧桐','ae9b54'),('秋槐','ada548'),('秋杏','e7ad32'),('金杏','ffc748'),
                ('蜜橙','df7c27'),('枫叶','bb4020'),('榆叶','4a6041'),('深槐','3c5136'),
                ('早秋','829847'),('松绿','25402d'),('松梢','496b39'),('黄栌','a7391a')]:
        leaf=mat(k,h,.61,0,spec=.16)
        nt=leaf.node_tree;pr=nt.nodes.get('Principled BSDF');pr.location=(-340,180)
        tr=new(nt,'BsdfTranslucent',-340,460);tr.inputs[0].default_value=tuple(min(1,c*1.23) for c in rgb(h))
        mux=new(nt,'MixShader',20,290)
        mux.inputs[0].default_value=.438 if k in ('金杏','秋杏') else .28;nt.links.new(pr.outputs[0],mux.inputs[1]);nt.links.new(tr.outputs[0],mux.inputs[2])
        nt.links.new(mux.outputs[0],nt.nodes.get('Material Output').inputs[0])
        if k in ('墨叶','国槐叶','嫩梢','杨叶','榆叶','深槐','早秋','秋槐','梧桐','松绿','松梢'):
            # Keep broad hue variations registered to individual trees.
            # Object Info.Random is constant per object, never per camera ray.
            v=new(nt,'ObjectInfo',-1198,390,'单株差异')
            tint=new(nt,'ValToRGB',-910,417,'叶色 · 株间')
            a,b=tint.color_ramp.elements
            a.color=tuple(x*y for x,y in zip(rgb(h),(.648,.802,.959,1)))
            b.color=tuple(x*y for x,y in zip(rgb(h),(1.23,1.067,.892,1)))
            wire=nt.links.new
            wire(v.outputs['Random'],tint.inputs[0]);wire(tint.outputs[0],pr.inputs[0])
            brighten=new(nt,'MixRGB',-626,661,'透光')
            brighten.blend_type='MULTIPLY'
            brighten.inputs[0].default_value=1
            brighten.inputs[2].default_value=(1.338,1.288,1.191,1)
            wire(tint.outputs[0],brighten.inputs[1]);wire(brighten.outputs[0],tr.inputs[0])
