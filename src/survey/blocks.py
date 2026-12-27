"""Make and verify appendable Blender collections in original campus coordinates.

The keys are the same 90 groups as in the coverage table. This is the set
of objects under each surveyed root plus named interior and construction
collections, without a spatial selection by bounding box. It
includes grouped facilities, a construction site, gates and two uncertain
or non-building plots. Hidden historical alternatives stay in the full file.
Run with Blender in background. No changes are saved to the source campus.
"""
from pathlib import Path
from collections import defaultdict,Counter
import bpy,numpy as np
import argparse,csv,sys,hashlib,json
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'src'))
from survey import footprints as fp, fingerprint as sig
from post.indexdata import public_name
from cugb_meta import AUTHOR,credit

def getrows(path):
    with path.open(encoding='utf8',newline='')as f:return list(csv.reader(f,delimiter='\t'))[1:]

def gather():
    layer=bpy.context.view_layer.layer_collection
    site={int(i):r for i,r in fp.read_data('site.json').items()}
    codes={i:str(i)for i in fp.CAMPUS}
    codes.update({n:f'门{i:02}'for i,n in enumerate(fp.GATES,1)})
    codes.update({n:f'补{i:02}'for i,n in enumerate(fp.EXTRA,1)})
    ms,_=fp.groups(layer,{str(site[j][0]):j for j in fp.CAMPUS})
    roots={p:codes[j]for j in ms for p in ms[j]if j in codes}
    groups=defaultdict(list)
    for o in dict.fromkeys(fp.visible(layer)):
        p=o
        while p and p not in roots:p=p.parent
        if p:groups[roots[p]].append(o)
    # These have their own parents in the main scene. Do not include the
    # teaching cast, microphotography stage or unrelated traffic.
    related={'293':['九层 · 偏光显微镜实验室'],
             '300':['圆架上的展品'],
             '1815':['西北区 · '+s for s in ('地库顶板','围挡与场地','塔吊','现场材料','钢材与模板场','周转料与作业')]}
    active=set(fp.visible(layer))
    owners={m:k for k,v in groups.items()for m in v}
    for code,labels in related.items():
        for label in labels:
            for member in bpy.data.collections[label].objects:
                if member not in active:continue
                if member in owners:
                    assert owners[member]==code
                    continue
                groups[code].append(member)
                owners[member]=code
    assert len(codes)==90 and set(groups)==set(codes.values())
    return groups

def short(code,title):
    label={'补13':'旧图菜站位置 · 待核','1279':'南翼楼北 · 绿地','补01':'小白楼',
        '380':'地大国际会议中心','878':'后勤集团楼','1075':'教一楼北院 · 推定',
        '300':'中国地质图书馆','补02':'现代钻探实践中心'}.get(code,title.split(' · ')[0])
    if code in ('补04','补05'):label=title
    v=f'CUGB {code} · {label}'
    assert len(v.encode())<=63,v
    return v

def records():
    parts=defaultdict(list)
    for r in getrows(root/'docs/post/coverage.tsv'):parts[r[0]].append(r)
    files={r[0]:r[4]for r in getrows(root/'docs/footprints.tsv')}
    for k,rows in parts.items():
        row=rows[0]
        title=public_name(k,row[3])
        shots='、'.join(dict.fromkeys(r[4]for r in rows if r[4]))
        caution=row[-1] if k in ('补13','1279') or row[21]=='局部' else ''
        yield k,short(k,title),title,row[2],files[k],shots,caution

def create(data,previews):
    groups=gather()
    added=[]
    for code,label,title,category,source,shots,caution in data:
        col=bpy.data.collections.new(label)
        assert col.name==label
        members=groups[code]
        for o in members:
            if o.parent and o.parent not in members:raise ValueError((label,o.name,o.parent.name))
            col.objects.link(o)
        me=[o for o in members if o.type=='MESH'and o.visible_camera]
        box=np.concatenate([fp.world_box(o) for o in me])
        # This offset only affects instancing. Ordinary Append preserves the
        # original world transforms and the hierarchy of each object.
        x,y,z=(box.min(0)+box.max(0))*.5
        col.instance_offset=x,y,0.
        col['组号']=code
        col['地点']=title
        col['类别']=category
        col['来源模块']=source
        col['字幕镜号']=shots
        col['说明']='只含归在组内的构件。直接追加保留校区坐标，集合实例按平面包围盒居中。'
        col['校核提示']=caution
        credit(col)
        col.asset_mark()
        asset=col.asset_data
        asset.author=AUTHOR
        asset.description=title+'，'+category+'。'+(caution or '同组构件，含原材质和局部父子层级。')
        for tag in ['学院路校区',category,code]:
            asset.tags.new(tag)
        if previews:
            file=(previews/(code+'.png')).resolve()
            if not file.is_file():raise FileNotFoundError(file)
            with bpy.context.temp_override(id=col):
                assert bpy.ops.ed.lib_id_load_custom_preview(filepath=str(file))=={'FINISHED'}
            assert col.preview and min(col.preview.image_size)>0,label
        added.append(col)
    return added

def describe(cols,data,require=False):
    by_name={c.name:c for c in cols}
    assert len(by_name)==len(cols)==len(data)
    rows=[]
    processed={}
    for code,label,title,category,source,shots,caution in data:
        c=by_name[label]
        assert c.get('作者')==c.get('author')==c.asset_data.author==AUTHOR
        assert c.asset_data and c.get('组号')==code and c['地点']==title
        assert c['字幕镜号']==shots and c.get('来源模块')==source and c['校核提示']==caution
        assert set(x.name for x in c.asset_data.tags)=={'学院路校区',code,category}
        assert not c.children and not c.library
        objects=set(c.objects)
        assert len(objects)>0
        assert all(not o.library and not o.hide_render and (not o.parent or o.parent in objects) for o in objects)
        meshes={o.data for o in objects if o.type=='MESH'}
        types=Counter(o.type for o in objects)
        mats={slot.material for o in objects for slot in o.material_slots if slot.material}
        roots=sorted(o.name for o in objects if not o.parent)
        hash_object=hashlib.sha256()
        for o in sorted(objects,key=sig.name):
            sig.add(hash_object,o.name)
            sig.object_info(hash_object,o)
        for kind,obs,method in [('mesh',meshes,sig.mesh),
                                ('curves',{o.data for o in objects if o.type in ('FONT','CURVE')},sig.curve),
                                ('light',{o.data for o in objects if o.type=='LIGHT'},sig.light),
                                ('material',mats,sig.shading)]:
            for ob in sorted(obs,key=sig.name):
                if ob not in processed:
                    h=hashlib.sha256()
                    method(h,ob)
                    processed[ob]=h.hexdigest()
                sig.add(hash_object,kind,ob.name,processed[ob])
        thumb=tuple(c.preview.image_size) if c.preview else (0,0)
        if require:assert min(thumb)>=100,(code,thumb)
        rows.append([code,label,title,category,source,shots,' / '.join(roots),len(objects),len(meshes),
                     types['MESH'],types['FONT'],types['CURVE'],types['LIGHT'],types['EMPTY'],len(mats),
                     *['%.4f'%x for x in c.instance_offset[:2]],'×'.join(map(str,thumb)),hash_object.hexdigest()])
    return rows

def main(opts):
    if not bpy.app.background or bpy.app.version[:2]!=(4,5):raise RuntimeError('Use Blender 4.5 in background')
    data=list(records())
    assert len(data)==90
    if opts.check:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene=bpy.context.scene
        with bpy.data.libraries.load(str(opts.check.resolve()),link=False)as (src,dst):
            assert not src.scenes and not src.cameras
            dst.collections=list(src.collections)
        cols=dst.collections
        for c in cols:scene.collection.children.link(c)
        scene.frame_end=5874
        scene.frame_set(3210)
        bpy.context.view_layer.update()
        assert len(scene.objects)==len(bpy.data.objects)
        # Blender retains a temporary Library record for Append, even
        # when none of the local data blocks is linked to that source.
        print('Library records',[(lib.name,lib.users,len(lib.users_id)) for lib in bpy.data.libraries],flush=True)
        assert all(not list(lib.users_id) for lib in bpy.data.libraries)
        assert all(font.packed_file or font.filepath=='<builtin>' for font in bpy.data.fonts)
        assert all(i.packed_file or i.source=='GENERATED'for i in bpy.data.images)
        result=describe(cols,data,opts.thumbnails)
        original=getrows(opts.table)
        different=[v[0] for v,w in zip(result,original)if [str(t)for t in v]!=w]
        if different or len(result)!=len(original):raise ValueError(('collection mismatch',different))
        print('PASS',len(cols),'collections',len(bpy.data.objects),'objects',len(bpy.data.meshes),'meshes',
              len(bpy.data.materials),'materials',len(bpy.data.fonts),'fonts',len(bpy.data.images),'images',flush=True)
        return
    path=opts.out.resolve()
    if path.exists()or path.suffix!='.blend' or opts.table.exists():raise ValueError('Use new paths')
    path.parent.mkdir(parents=True,exist_ok=True)
    opts.table.parent.mkdir(parents=True,exist_ok=True)
    scene=next(s for s in bpy.data.scenes if s.name.startswith('01 · '))
    bpy.context.window.scene=scene
    scene.frame_set(3210)
    bpy.context.view_layer.update()
    cols=create(data,opts.thumbnails)
    result=describe(cols,data,opts.thumbnails)
    bpy.data.libraries.write(str(path),set(cols),fake_user=True,compress=True)
    with opts.table.open('x',encoding='utf8',newline='')as f:
        writer=csv.writer(f,delimiter='\t',lineterminator='\n')
        writer.writerow('组号 追加集合 地点 类别 代码模块 字幕镜号 顶层对象 对象数 独立网格 网格对象 文字 曲线 灯 空物体 材质 实例偏心X 实例偏心Y 预览尺寸 数据SHA256'.split())
        writer.writerows(result)
    print('CREATED',len(cols),path.name,path.stat().st_size,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--out',type=Path)
    g.add_argument('--check',type=Path)
    p.add_argument('--table',type=Path,required=True)
    p.add_argument('--thumbnails',type=Path)
    main(p.parse_args(sys.argv[sys.argv.index('--')+1:]))
