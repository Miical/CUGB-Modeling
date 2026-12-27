"""Exercise normal user-level mesh, shader, placement and flight edits in a disposable copy only."""
from pathlib import Path as P
import bpy,sys,os,json,shutil,math
folder=P(sys.argv[sys.argv.index('--')+2]).resolve()
if not bpy.app.background or not __debug__:
    raise RuntimeError('Use Blender in background mode with assertions enabled')
folder.mkdir(exist_ok=True,parents=True)
copy=folder/'试改.blend'
log=folder/'changes.json'
mode=sys.argv[sys.argv.index('--')+1]
db=bpy.data
assert __debug__ and bpy.app.background
s=next(o for o in db.scenes if o.name.startswith('01 · '))
bpy.context.window.scene=s
s.frame_set(4542)
cam=s.camera
assert cam==next(m.camera for m in s.timeline_markers if m.frame==4383)
parent=db.objects['教五楼 · 主教学楼']
fc=next(c for c in cam.animation_data.action.fcurves if c.data_path=='location'and c.array_index==2)
def value(o,mat,node):
    return dict(root=parent.name,displacement=parent.location.x,object=o.name,mesh=o.data.name,
               vertex=o.data.vertices[0].co.x,material=mat.name,node=node.name,
               rough=node.inputs['Roughness'].default_value,camera=cam.name,keys=len(fc.keyframe_points),
               altitude=cam.location.z,spline=fc.evaluate(4542),resources=sum(bool(x.packed_file)
               for t in [db.images,db.fonts]for x in t),frame=s.frame_current)
def choose():
    for o in sorted(parent.children_recursive,key=lambda x:x.name):
        if o.type!='MESH' or not len(o.data.vertices):continue
        for mat in o.data.materials:
            if not mat or not mat.use_nodes:continue
            for node in mat.node_tree.nodes:
                if node.type=='BSDF_PRINCIPLED'and not node.inputs['Roughness'].is_linked:
                    return o,mat,node
    raise ValueError('No teaching facade')
if mode=='save':
    assert P(db.filepath).name=='CUGB-Campus.blend'
    assert not any(folder.iterdir()),'Select an empty test folder'
    assert not copy.exists() and shutil.disk_usage(folder).free>2*P(db.filepath).stat().st_size
    o,m,n=choose()
    old=value(o,m,n)
    # Isolate the data for these test edits, including the slot.
    o.data=o.data.copy()
    idx=list(o.data.materials).index(m)
    nodename=n.name
    m=m.copy();o.data.materials[idx]=m
    n=m.node_tree.nodes[nodename]
    parent.location.x+=.25
    o.data.vertices[0].co.x+=.0125
    o.data.update()
    n.inputs['Roughness'].default_value=.86 if old['rough']<.65 else .46
    for key in fc.keyframe_points:
        key.co.y+=1.5
        key.handle_left.y+=1.5;key.handle_right.y+=1.5
    fc.update()
    cam.animation_data.action.update_tag()
    s.frame_set(4541);s.frame_set(4542);bpy.context.view_layer.update()
    after=value(o,m,n)
    assert abs(after['altitude']-old['altitude']-1.5)<.0005 and after['camera']==old['camera']
    assert abs(after['vertex']-old['vertex']-.0125)<.0005 and abs(after['rough']-old['rough'])>.1
    assert abs(after['displacement']-old['displacement']-.25)<.0005
    log.write_text(json.dumps(dict(original=old,changed=after),indent=2,ensure_ascii=False))
    print('CHANGED',after,flush=True)
    bpy.context.preferences.filepaths.save_version=0
    assert bpy.ops.wm.save_as_mainfile(filepath=str(copy),relative_remap=False,compress=True,copy=True,check_existing=True)=={'FINISHED'}
    assert P(db.filepath).resolve()!=copy
    print('COPY WRITTEN',copy.stat().st_size,shutil.disk_usage(folder).free,flush=True)
else:
    assert mode=='check' and P(db.filepath).resolve()==copy
    record=json.loads(log.read_text());after=record['changed']
    o=db.objects[after['object']];m=db.materials[after['material']]
    assert m in list(o.data.materials)
    n=m.node_tree.nodes[after['node']]
    real=value(o,m,n)
    assert all((abs(v-real[k])<.00005 if type(v)==float else v==real[k])for k,v in after.items()),(real,after)
    assert not db.libraries and s['author']=='Miical'
    record.update(reopened=real,bytes=copy.stat().st_size,free=shutil.disk_usage(folder).free)
    (folder/'reopened.json').write_text(json.dumps(record,indent=2,ensure_ascii=False))
    print('PASS REOPEN EDITED COPY',real,flush=True)
