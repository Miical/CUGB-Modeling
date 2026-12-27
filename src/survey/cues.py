"""Read back visible light, fixture and overlay states on the Blender timeline.

Run from Blender after opening a saved project, with -- <report.json>.
The report samples at shot boundaries inside the shutter and across the
two long transitions. It is a controller check, separate from pixel QC.
"""
import bpy,json,sys
from pathlib import Path
from collections import Counter
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from itinerary import takes
from stadiumlight import label,levels
from math import floor
from dawn import MORNING
from intervals import GAPS,WIND,EXPOSURE,AIR
import firstlight,sunbreak
s=bpy.context.scene
db=bpy.data
cloud=db.objects['云影 · 光隙']
sun=db.objects['晨光 · 东南']
assert cloud.visible_shadow and not any(getattr(cloud,'visible_'+x)for x in ('camera','diffuse','glossy','transmission'))
cell=db.objects['晨霭 · 雨后']
drizzle=[m.node_tree.nodes['雨水余量'].inputs[1] for m in db.materials
    if m.use_nodes and '雨水余量' in m.node_tree.nodes]
assert len(drizzle)==6,len(drizzle)
water=cell.data.materials[0].node_tree.nodes['水气浓度'].inputs[1]
breaks=s.world.node_tree.nodes['破晓 · 初霁'].inputs[0]
fac=db.materials[cloud.name].node_tree.nodes['云影深度'].inputs[0]
plates=[db.materials[label(i)].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'] for i in range(3)]
banks=[[l for l in db.lights if l.get('操场分路')==i]for i in range(3)]
instances=Counter(o.data.get('操场分路') for o in s.objects if o.type=='LIGHT' and '操场分路' in o.data)
panels=sorted([n for n in s.node_tree.nodes if n.get('字幕')],key=lambda x:x.name)
assert len(panels)==2
gaps=dict(sky=(.969,19,13),crest=(.94,33,47),overview=(.768,-158,60),
          steps=(.91,65,-11))
gaps.update({k:(depth,*xy) for k,(depth,xy) in GAPS.items()})
for code in firstlight.CODES:
    gaps[code]=(sunbreak.VEIL,*sunbreak.CENTRE)
assert all(banks)
def step(x):
    s.frame_set(floor(x),subframe=x-floor(x))
def rounded(vals):return [round(float(v),5)for v in vals]
tmap={t.code:t for t in takes}
step(tmap['fields'].end)
peak={l:l.energy for b in banks for l in b}
report=dict(fixture_count=[instances[i] for i in range(3)],overlays=[p.name for p in panels],shots={},transitions={})
for t in takes:
    name=t.code
    marks=[t.start-.21,(t.start+t.end)//2,t.end+.21]
    if name in ('fields','whole','reading','letter'):
        marks+=list(range(t.start,t.end+1))
    ranges=[]
    for x in sorted(set(marks)):
        step(x)
        # Marker binding around fractional times differs across Blender
        # versions. The camera itself is verified by project.py on frames.
        assert cloud.hide_render==(name not in gaps),(name,x)
        row=dict(frame=x,exposure=round(s.view_settings.exposure,5))
        if name in EXPOSURE:
            assert abs(s.view_settings.exposure-EXPOSURE[name])<.0001,(name,x,row)
        if name in AIR:
            air=(s.world.mist_settings.start,s.world.mist_settings.depth)
            assert max(abs(u-v) for u,v in zip(air,AIR[name]))<.001,(name,x,air)
            row['air']=rounded(air)
        light=db.lights['桌面 · 读书灯'].energy
        if name=='letter':
            row['lamp']=round(light,6)
            if ranges:assert light+1e-5>=ranges[-1]['lamp'],(name,x,light)
        else:
            assert light==0,(name,x,light)
        rho,w,m=0.,{'fourth':.256,'first':.174,'facade':.12,'lab':.092}.get(name,0.),0.
        if name in firstlight.CODES:
            rho,w,m=sunbreak.MIST,MORNING['sky'][7],1.
            assert abs(sun.data.energy-sunbreak.BEAM)<.0001,(x,name,sun.data.energy)
            assert abs(s.view_settings.exposure-sunbreak.EXPOSURE)<.0001,(x,name)
        elif name in MORNING:
            az,h,rho,phase,top,bg,beam,w,m=MORNING[name]
            assert abs(sun.data.energy-beam)<.0001,(x,name,sun.data.energy)
        assert cell.hide_render==(rho<=0.),(x,name,cell.hide_render)
        assert abs(water.default_value-rho*.001)<.000001
        assert all(abs(s.default_value-w)<.00001 for s in drizzle),(x,name,w)
        assert abs(breaks.default_value-m)<.00001
        row['moisture']=rounded([water.default_value,drizzle[0].default_value,breaks.default_value])
        if name in gaps:
            amount,a,b=gaps[name]
            if name in firstlight.CODES:
                t0=(x-.5)/(332.-.035)-.5
                a+=WIND['sky'][0]*t0
                b+=WIND['sky'][1]*t0
            elif name in WIND:
                t0=(x-(t.start-.5))/(t.length-.035)-.5
                a+=WIND[name][0]*t0
                b+=WIND[name][1]*t0
            key=db.objects['夕光 · 西南'] if name in ('family','vault','gates') else sun
            d=cloud.location-key.location*(cloud.location.z/key.location.z)
            row['key']=key.name
            assert abs(d.x-a)+abs(d.y-b)<.001 and abs(fac.default_value-amount)<.0001,(name,x,d)
            row['shadow']=rounded([fac.default_value,d.x,d.y])
        for k,source in [('fourth','教四楼 · 侧面反光'),('reading','图书馆 · 广场反射'),
                         ('source','摇篮石 · 路面回光'),
                         ('gates reach cliff','顶绳训练 · 西照'),('gates reach cliff','顶绳训练 · 天顶')]:
            assert (db.lights[source].energy>.01)==(name in k.split()),(x,name,source)
        state=[]
        for i,b in enumerate(banks):
            gain=(plates[i].default_value-.013)/(9.817 if i==0 else 7.188)
            assert all(peak[l]>0 and abs(l.energy/peak[l]-gain)<.00002 for l in b),(x,i,gain)
            state.append(gain)
        if name=='fields':
            if ranges:assert all(v+1e-5>=q for v,q in zip(state,ranges[-1]['floods']))
        else:
            assert all(abs(v-q)<.00002 for v,q in zip(state,levels(t.sun,name))),(x,name,state)
        row['floods']=rounded(state)
        row['overlay']=rounded([p.inputs[0].default_value for p in panels])
        if name=='reading':
            row['rotor']=round(db.objects['图书馆 · 旋转门三翼'].rotation_euler.z,6)
        if name=='whole':
            row['dusk']=round(s.world.node_tree.nodes['暮蓝'].inputs[0].default_value,6)
        ranges.append(row)
    if name not in ('sky','whole'):
        assert not any(any(r['overlay'])for r in ranges),name
    if name=='letter':
        assert .05<ranges[0]['lamp']<.07
        assert .91<ranges[26]['lamp']<.93
        assert ranges[26]['lamp']==ranges[-1]['lamp']
    if name in ('reading','whole'):
        key='rotor' if name=='reading' else 'dusk'
        v=[r[key] for r in ranges]
        assert max(v)-min(v)>.2 and all(a<=b+.00001 for a,b in zip(v,v[1:])),(key,v)
    report['shots'][name]=[r for r in ranges if r['frame'] in (marks[0],marks[1],marks[2])]
    if len(ranges)>3:report['transitions'][name]=ranges
dest=Path(sys.argv[sys.argv.index('--')+1])
dest.write_text(json.dumps(report,indent=1,ensure_ascii=False)+'\n',encoding='utf8')
print('CUES PASS',len(takes),'shots,',report['fixture_count'],'stadium sources')
