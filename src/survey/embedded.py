"""Export the in-file guide and the table of shot boundaries for independent comparison.

Run from Blender, after loading an unrelated path with --disable-autoexec.
Only built-in modules are used. No file is read from the source or data directories.
"""
from pathlib import Path
import bpy,sys,json,hashlib
from datetime import datetime
from collections import Counter

def verify(out):
    out.mkdir(exist_ok=True,parents=True)
    db=bpy.data
    assert not db.libraries and not db.cache_files
    s=bpy.context.scene
    table=db.texts['01 · 分镜表'].as_string()
    guide=db.texts['00 · 使用说明'].as_string()
    data=db.texts['02 · 地理数据与字体'].as_string()
    rows=[r.split('\t')for r in table.splitlines()[1:]]
    marks=sorted(s.timeline_markers,key=lambda m:m.frame)
    assert (marks[0].frame,len(rows))==(1,len(marks))
    assert str(s.frame_end) in guide and len(data)>300
    end=0
    for j,(record,m) in enumerate(zip(rows,marks),1):
        start,stop=map(int,record[0].split('–'))
        assert start==end+1==m.frame==m.camera['入点'] and m.camera['出点']==stop
        assert m.camera['分镜']==record[5] and int(record[1])==j
        assert m.name==m.camera.name==f'{j:02} · {record[4]}' and abs(float(record[6])-m.camera.data.lens)<.006,(record,m.name,m.camera.name)
        end=stop
    assert end==s.frame_end
    dep={}
    for o in (*db.images,*db.fonts):
        if o.filepath and not o.filepath.startswith('<'):
            assert o.filepath.startswith('//data/') and o.packed_file and o.packed_file.size,(o.name,o.filepath)
            dep[o.filepath]=hashlib.sha256(o.packed_file.data).hexdigest()
    assert dep
    paths=[o.filepath for t in [db.images,db.fonts] for o in t if o.filepath in dep and Path(bpy.path.abspath(o.filepath)).is_file()]
    for name,body in [('shots.tsv',table),('guide.txt',guide),('DATA.md',data)]:
        (out/name).write_bytes(body.encode('utf-8'))
    digest=dict(blender=bpy.app.version_string,checked=datetime.now().astimezone().isoformat(timespec='seconds'),
                name=Path(db.filepath).name,scenes=[t.name for t in db.scenes],takes=len(marks),frames=end,
                table_hash=hashlib.sha256(table.encode('utf-8')).hexdigest(),resources=dep,
                loose_files_in_search_path=paths,external_libraries=len(db.libraries))
    (out/'embedded.json').write_text(json.dumps(digest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('EMBEDDED',len(rows),end,len(dep),'packed',len(paths),'loose')
if __name__=='__main__':
    verify(Path(sys.argv[sys.argv.index('--')+1]))
