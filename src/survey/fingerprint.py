"""Check two builds by their Blender data, independent of compression and memory addresses.

blender -b --factory-startup --disable-autoexec file.blend --python-exit-code 1 \
    -P src/survey/fingerprint.py -- snapshot.json [--detail full.json]
python3 src/survey/fingerprint.py original.json rebuild.json [--output comparison.json]

This is a set of content checks, not a serialization of the full RNA schema.
Reads all animation layer strips and slots, including shared actions. No scene changes.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'), sort_keys=True,
                      allow_nan=False).encode('utf-8')


def save(path, obj):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False)+'\n', encoding='utf-8')


def add(h, *parts):
    h.update(encode(parts))
    h.update(b'\n')


def name(o):
    return o.name if o is not None else None


def names(items):
    return sorted(name(o) for o in items)


def scalar(x):
    if isinstance(x, (int, float, str, bool)) or x is None:
        return x
    if hasattr(x, 'name'):
        return x.name
    if isinstance(x, set):
        return sorted(x)
    return [scalar(v) for v in x]


def properties(x):
    # Only settings, not editor state, arbitrary pointers or calculated fields.
    if x.bl_rna.identifier=='CompositorNodeGlare':
        # Blender 4.5 stores the numeric parameters on the actual sockets.
        # The older RNA accessors refer to sockets that may not exist.
        return {k:getattr(x,k)for k in ('name','mute','glare_type','quality')}
    return {k.identifier:scalar(getattr(x, k.identifier)) for k in x.bl_rna.properties
            if not k.is_readonly
            and not (x.bl_rna.identifier=='CompositorNodeImage' and k.identifier in {'view','layer'})
            and k.type in {'STRING','INT','FLOAT','BOOLEAN','ENUM'}
            and k.identifier not in {'select','show_options','show_preview','show_texture','location',
                                     'show_expanded','show_group_boxes','width','height','color','hide'}}


def samples(h, items, attr, d=1, kind='f4'):
    size=len(items)*d
    add(h, attr, d, kind, len(items))
    if size:
        import numpy as np
        vals=np.empty(size, np.dtype('<'+kind))
        items.foreach_get(attr, vals)
        h.update(vals)


def motion(o):
    if not o.animation_data:
        return None
    ad=o.animation_data
    return [name(ad.action),ad.action_slot_handle,ad.action_blend_type,ad.action_extrapolation,ad.action_influence,ad.use_nla,
            [[t.name,t.mute,[[name(s.action),s.action_slot_handle,s.frame_start,s.frame_end,s.action_frame_start,
                               s.action_frame_end,s.blend_type,s.repeat,s.scale,s.influence,s.mute]
                              for s in t.strips]] for t in ad.nla_tracks]]


def mesh(h, m):
    add(h, [name(ma) for ma in m.materials],name(m.shape_keys))
    samples(h,m.vertices,'co',3)
    samples(h,m.edges,'vertices',2,'i4')
    samples(h,m.loops,'vertex_index',1,'i4')
    samples(h,m.polygons,'loop_start',1,'i4')
    samples(h,m.polygons,'material_index',1,'i4')
    samples(h,m.polygons,'use_smooth',1,'?')
    for a in sorted(m.attributes, key=name):
        if a.name.startswith('.') or a.name in {'position','material_index','sharp_face'}:
            continue
        add(h,a.name,a.data_type,a.domain,len(a.data))
        fields={'FLOAT_VECTOR':('vector',3),'FLOAT_COLOR':('color',4),'FLOAT':('value',1),
                'BOOLEAN':('value',1,'?'),'INT':('value',1,'i4'),'FLOAT2':('vector',2)}
        if a.data_type in fields:
            samples(h, a.data, *fields[a.data_type])


def keys(h, key):
    add(h, motion(key), key.use_relative, key.eval_time)
    for k in key.key_blocks:
        add(h, k.name,k.value,k.interpolation,k.vertex_group,name(k.relative_key),k.mute)
        samples(h,k.data,'co',3)


def action(h, a):
    add(h, [(s.handle,s.identifier)for s in a.slots])
    for layer in a.layers:
        add(h, layer.name)
        for strip in layer.strips:
            add(h,strip.type)
            assert strip.type=='KEYFRAME'
            for bag in strip.channelbags:
                add(h,bag.slot_handle)
                fcurves(h,bag.fcurves)


def fcurves(h, channels):
    for fc in sorted(channels,key=lambda f:(f.data_path,f.array_index)):
        pts=fc.keyframe_points
        add(h,fc.data_path,fc.array_index,fc.extrapolation,fc.mute,
            [properties(m) for m in fc.modifiers])
        for attr in ('co','handle_left','handle_right'):
            samples(h,pts,attr,2)
        for attr in ('interpolation','handle_left_type','handle_right_type','easing'):
            samples(h,pts,attr,1,'i4')
        samples(h,fc.sampled_points,'co',2)


def tree(h, t):
    if not t:
        return
    add(h,motion(t))
    for node in sorted(t.nodes,key=name):
        add(h,node.name,node.bl_idname,properties(node),name(getattr(node,'image',None)),
            name(getattr(node,'object',None)))
        for attr in ('inputs','outputs'):
            # Calculated outputs (e.g. compositor image passes) do not
            # store a valid RNA default. Value and RGB sources do.
            values=attr=='inputs' or node.type in {'VALUE','RGB'}
            add(h,attr,[(s.identifier,scalar(getattr(s,'default_value',None)) if values else None)
                        for s in getattr(node,attr)])
        if hasattr(node,'color_ramp'):
            r=node.color_ramp
            add(h,r.color_mode,r.interpolation,r.hue_interpolation,[(e.position,tuple(e.color))for e in r.elements])
        if hasattr(node,'mapping') and hasattr(node.mapping,'curves'):
            add(h,[[(tuple(p.location),p.handle_type)for p in c.points]for c in node.mapping.curves])
    add(h,sorted((e.from_node.name,e.from_socket.identifier,e.to_node.name,e.to_socket.identifier)
                 for e in t.links))


def shading(h, m):
    add(h,motion(m),tuple(m.diffuse_color),m.metallic,m.roughness,m.use_nodes)
    tree(h,m.node_tree)


def object_info(h, o):
    # Membership is recorded once per collection, avoiding O(objects²)
    # users_collection searches.
    add(h,o.type,name(o.data),name(o.parent),
        scalar(o.matrix_local),scalar(o.matrix_parent_inverse),o.hide_render,
        o.visible_camera,o.visible_shadow,tuple(o.color),motion(o),
        [(slot.link,name(slot.material))for slot in o.material_slots],
        [(properties(m),name(getattr(m,'object',None)))for m in o.modifiers])


def curve(h, c):
    add(h,c.dimensions,c.fill_mode,c.bevel_depth,c.extrude,c.resolution_u,c.resolution_v,
        [name(m)for m in c.materials],motion(c))
    if hasattr(c,'body'):
        add(h,c.body,c.size,name(c.font),c.space_character,c.align_x,c.align_y)
    else:
        for s in c.splines:
            add(h,s.type,s.use_cyclic_u,s.order_u,s.use_endpoint_u,s.resolution_u)
            samples(h,s.points,'co',4)
            for k in ('co','handle_left','handle_right'):
                samples(h,s.bezier_points,k,3)


def light(h, l):
    add(h,l.type,l.energy,tuple(l.color),getattr(l,'angle',None),getattr(l,'size',None),motion(l))
    tree(h,l.node_tree)


def camera(h, c):
    add(h,c.type,c.lens,c.shift_x,c.shift_y,c.sensor_width,c.sensor_height,c.ortho_scale,c.clip_start,
        c.clip_end,c.dof.use_dof,name(c.dof.focus_object),c.dof.focus_distance,c.dof.aperture_fstop,motion(c))


def scene(h, s):
    add(h,names(s.collection.children),names(s.collection.objects),s.frame_start,s.frame_end,s.frame_current,name(s.camera),name(s.world),s.render.engine,
        s.render.resolution_x,s.render.resolution_y,s.render.fps,s.render.motion_blur_shutter,
        s.cycles.samples,s.cycles.adaptive_threshold,s.view_settings.view_transform,s.view_settings.look,
        s.view_settings.exposure,motion(s),sorted((m.frame,m.name,name(m.camera))for m in s.timeline_markers))
    tree(h,s.node_tree)


def snapshot(args):
    import bpy
    p=argparse.ArgumentParser()
    p.add_argument('summary',type=Path)
    p.add_argument('--detail',type=Path)
    opts=p.parse_args(args)
    db=bpy.data
    all_data={}
    result={'blender':bpy.app.version_string,'format':3,'groups':{}}
    for group,inspect in [
        ('actions',action),('curves',curve),
        ('objects',object_info),('materials',shading),('lights',light),('cameras',camera),
        ('worlds',lambda h,x: tree(h,x.node_tree)),('scenes',scene),
        ('meshes',mesh),('shape_keys',keys),
        ('collections',lambda h,x: add(h,names(x.children),names(x.objects),x.hide_render)),
        ('texts',lambda h,x: add(h,x.as_string()))]:
        hashes=all_data[group]={}
        for block in sorted(getattr(db,group),key=name):
            h=hashlib.sha256()
            add(h,group,name(block))
            inspect(h,block)
            hashes[block.name]=h.hexdigest()
        digest=hashlib.sha256(encode(hashes)).hexdigest()
        print('DATA',group,len(hashes),digest,flush=True)
        result['groups'][group]={'count':len(hashes),'sha256':digest}
    result['sha256']=hashlib.sha256(encode(result['groups'])).hexdigest()
    if opts.detail:
        save(opts.detail,all_data)
    save(opts.summary,result)


def compare():
    p=argparse.ArgumentParser()
    p.add_argument('snapshots',type=Path,nargs=2)
    p.add_argument('--output',type=Path)
    opts=p.parse_args()
    a,b=[json.loads(path.read_text(encoding='utf-8'))for path in opts.snapshots]
    delta={k:[a.get(k),b.get(k)] for k in a.keys()|b.keys() if a.get(k)!=b.get(k) and k!='groups'}
    delta.update({k:[a['groups'].get(k),b['groups'].get(k)]for k in a['groups'].keys()|b['groups'].keys()
                  if a['groups'].get(k)!=b['groups'].get(k)})
    if opts.output:
        save(opts.output,{'equal':not delta,'differences':delta,'original':a,'rebuild':b})
    if delta:
        sys.exit('Different fields: '+', '.join(sorted(delta)))
    print('MATCH',a['sha256'])


if __name__=='__main__':
    if '--' in sys.argv:snapshot(sys.argv[sys.argv.index('--')+1:])
    else:compare()
