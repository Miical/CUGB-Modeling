"""Read-only receipt check for this edition. Python 3.10+, standard library.
Optional --decode also runs FFmpeg to compare every picture to the accepted shots.
Verifies consistency with the supplied manifest. It is not a digital signature.
"""
from pathlib import Path, PurePosixPath
from collections import Counter
from functools import lru_cache
import argparse,csv,hashlib,json,re,subprocess,sys,struct

ROOT=Path(__file__).resolve().parents[2]
VERIFY=ROOT/'docs/verification'
LENGTH=5874
FPS=24
SAMPLES=LENGTH*2000

def require(q,*where):
    if not q:raise ValueError(' '.join(map(str,where)) or 'validation error')

@lru_cache(None)
def checksum(p):
    digest=hashlib.sha256()
    with p.open('rb')as src:
        for block in iter(lambda:src.read(2097152),b''):
            digest.update(block)
    return digest.hexdigest()

def report(k):return json.loads((VERIFY/(k+'.json')).read_text(encoding='utf8'))
def rows(p):
    with p.open(encoding='utf8',newline='')as f:
        table=list(csv.reader(f,delimiter='\t'))
    require(len(table)>1,p)
    return table[1:]

def manifest():
    names=set();total=0
    for r in (ROOT/'SHA256SUMS').read_text(encoding='utf8').splitlines():
        code,sep,rel=r.partition('  ')
        pos=PurePosixPath(rel)
        require(sep and re.fullmatch('[0-9a-f]{64}',code) and rel and not pos.is_absolute()
                and '\\'not in rel and '..'not in pos.parts and ':'not in rel and rel==pos.as_posix(),r)
        require(rel.casefold()not in names,'duplicate',rel)
        names.add(rel.casefold())
        p=ROOT/rel
        require(p.is_file()and p.resolve().is_relative_to(ROOT)and not p.is_symlink(),'missing or external file',rel)
        require(checksum(p)==code,'different content',rel)
        total+=p.stat().st_size
    for entry in ('CUGB-Edit.blend','CUGB-Campus.blend','CUGB-Collections.blend','CUGB-Tour.mp4',
                  'CUGB-Tour-Clean.mp4','data/CUGB-Views.blend','index.html','docs/CUGB-Frames.pdf',
                  'README.md','LICENSE','PROJECT.json','THIRD_PARTY_NOTICES.md','docs/verification/credits.json',
                  'docs/DELIVERY.md','CITATION.cff','src/survey/still_metadata.py','docs/verification/still-metadata.tsv',
                  'src/survey/credit_check.py','src/survey/byline.py','docs/verification/byline.json','src/survey/authorship.py','docs/AUDIT.md','src/build.py','docs/shots.tsv','docs/verification/render.json'):
        require(entry.casefold()in names,'missing manifest entry',entry)
    print('SHA256',len(names),'files,',total,'bytes')

def assets():
    sh=rows(ROOT/'docs/shots.tsv')
    ranges=[tuple(map(int,r[0].split('–')))for r in sh]
    require(len(sh)==67 and [int(r[1])for r in sh]==list(range(1,68)),'shot count')
    require([f for a,b in ranges for f in range(a,b+1)]==list(range(1,LENGTH+1)),'shot ranges')
    require([r[5]for r in sh[:4]]==['dew','branch','wind','sky']and ranges[3][-1]==332,'flight')
    require(ranges[57]==(4383,4844) and [r[5] for r in sh[57:60]]==['gates','reach','cliff'],'south flight')
    emb=report('embedded')
    require(emb['frames']==LENGTH and len(emb['resources'])==8 and emb['takes']==len(sh),'packed resources')
    for source,mark in emb['resources'].items():
        require(source.startswith('//data/')and '..'not in source and checksum(ROOT/source[2:])==mark,source)
    require(report('project')['types']['CAMERA']==146,'camera count')
    flight=report('clearpath')['gates']
    require([flight['start'],flight['end']]==list(ranges[57]) and 845<flight['metres']<846
            and not flight['crossing'] and not flight['block'],'gate route')
    ground,alt,stage=(report(k) for k in ('gate-ground','gate-alt','gate-screen'))
    names={x['actor'] for x in ground}
    require(set(stage)==names=={x['actor']for x in alt}and len(names)==9,'gate pedestrians')
    for v in [ground,alt]:
        require(len(v)==9 and all(x['rays']==462*9 and x['range']==list(ranges[57])for x in v),'foot samples')
    require(sum(r['line_test'].get('frames',0)for r in stage.values())==255 and
            not any(r['line_test'].get('feet')for r in stage.values()),'foot sight lines')
    require(max(abs(j)for a in alt for j in a['support'])<=.0042
            and not report('gate-alt.camera')['crossing'],'alternate routes')
    coverage=rows(ROOT/'docs/post/coverage.tsv')
    groups=rows(VERIFY/'blocks.tsv')
    require(len(coverage)==98 and len(groups)==len({r[0] for r in groups})==90,'buildings')
    library=report('library')
    book=ROOT/'docs/blocks/index.html'
    require(checksum(ROOT/'CUGB-Campus.blend')==library['source_sha256'] and
            checksum(ROOT/'CUGB-Collections.blend')==library['library_sha256'] and
            checksum(VERIFY/'blocks.tsv')==library['table_sha256'] and
            checksum(book)==library['index_sha256'] and
            library['offline_book']['linked_observations']==len(coverage) and
            not library['offline_book']['runtime_errors'],'collection assets')
    items=json.JSONDecoder().raw_decode(book.read_text(encoding='utf-8').split('const all=',1)[1])[0]
    require(len(items)==len(groups) and {g[0]for g in groups}=={r[0]for r in coverage},'collection keys')
    for g,it in zip(groups,items):
        selected=[r for r in coverage if r[0]==g[0]]
        shots='、'.join(dict.fromkeys(r[4] for r in selected if r[4]))
        require(shots==g[5]==it['shots'] and g[0]==it['code'] and g[1]==it['col'] and
                g[4]==it['module'] and int(g[7])==it['objects'],'collection metadata',g[0])
        windows=[]
        for r in selected:
            mark=int(r[12])if r[12]else ((int(r[7])+int(r[8]))//2 if r[7]else None)
            windows.append(dict(key=g[0]+'-'+(r[7] or 'out'),shots=r[4],frame=mark,when=r[5],
                                title=r[9],short=r[10],status=r[21],desc=r[-1]))
        require(windows==it['appearances'],'collection film references',g[0])
    for x in ('Music','Ambience','Foley','Mix'):
        p=ROOT/'sound'/(x+'.wav')
        # FFmpeg writes WAVE_FORMAT_EXTENSIBLE. Python 3.10 wave cannot read it.
        with p.open('rb')as fp:
            riff,stored,fmt=struct.unpack('<4sI4s',fp.read(12))
            require((riff,fmt)==(b'RIFF',b'WAVE')and stored+8==p.stat().st_size,x)
            ok=False
            while fp.tell()<stored+8:
                tag,size=struct.unpack('<4sI',fp.read(8))
                if tag==b'fmt ':
                    header=fp.read(size)
                    code,*params=struct.unpack('<HHIIHH',header[:16])
                    require(params==[2,48000,288000,6,24],x)
                    ok=code==1 or (code==65534 and header[24:40]==bytes.fromhex('0100000000001000800000aa00389b71'))
                elif tag==b'data':
                    require(ok and size==SAMPLES*6 and fp.tell()+size<=stored+8,x)
                    break
                else:fp.seek(size,1)
                if size&1:fp.seek(1,1)
            else:raise ValueError('No PCM in '+x)
    sources=rows(ROOT/'docs/post/audio-sources.tsv')
    require(len(sources)==28,'audio sources')
    for r in sources:require(checksum(ROOT/'data/audio'/(r[0]+'.wav'))==r[-1],r[0])
    events=rows(ROOT/'sound/cues.tsv')
    require(Counter(r[0]for r in events)=={'Music':11,'Ambience':64,'Foley':216},'sound cues')
    require(all(0<=float(r[3])<float(r[4])<=LENGTH/FPS for r in events),'cue range')
    c=rows(ROOT/'docs/post/places.tsv')
    require(len(c)==47,'location count')
    f=[k for r in c for k in range(int(r[0]),int(r[1])+1)]
    require(len(f)==3659 and f==sorted(set(f))and 1<=f[0]<=f[-1]<=LENGTH,'card exposures')
    for i in range(1,len(c)+1):require((ROOT/'data/plates'/f'{i:02}.png').is_file(),'plate',i)
    print('Assets',len(ranges),'shots,',len(c),'cards,',len(events),'cues,',SAMPLES,'samples per channel')
    return ranges,f

def weather(ranges,receipt,records,clips):
    import statistics
    result=receipt['weather']
    source=rows(VERIFY/'post.tsv')
    negative=rows(VERIFY/'negatives.tsv')
    judged=rows(VERIFY/'reviews.tsv')
    provenance=rows(VERIFY/'origins.tsv')
    cameras=rows(VERIFY/'camera-origins.tsv')
    require(len(source)==len(negative)==len(judged)==len(provenance)==len(cameras)==len(ranges),'source count')
    for name,digest in result['post_sources'].items():
        require(Path(name).name==name and checksum(ROOT/'src/post'/name)==digest,'weather code',name)
    require(set(result['post_sources'])=={'grade.py','printlight.cpp','develop.py','lettering.py','airpass.py','aerial.cpp'},'post code')
    air=[]
    for k,(a,b) in enumerate(ranges,1):
        post,neg,final,original,cam,clip=(t[k-1]for t in [source,negative,judged,provenance,cameras,clips])
        shift=408 if 58<k<67 else 0
        require(list(map(int,post[:5]))==[k,a-shift,b-shift,a,b],'source mapping',k)
        require(int(original[0])==int(neg[1])==int(final[1])==int(cam[0])==k,'approval order',k)
        require(int(cam[10])==shift and original[2]==cam[1],'camera basis',k)
        require(neg[-1]==post[8]and final[-1]==clip[-2]and all('通过'in v[2]for v in [neg,final]),'shot approval',k)
        require(all(re.fullmatch('[0-9a-f]{64}',h)for h in post[8:]),'frame hashes',k)
        if post[6] or post[7]:
            require(all(re.fullmatch('[0-9a-f]{64}',h)for h in post[6:8]),'air hashes',k)
            air.append(k)
        if k==25:require(post[9]==post[10],'microscope colours')
        for f in range(a,b+1):
            require(list(map(int,records[f-1][:3]))==[f,k,f-shift],'production frame',f)
    require(len(air)==52 and air==result['air_shots'] and 58 in air,'air coverage')
    displays=rows(ROOT/'stills/film/index.tsv')
    require(len(displays)==len({r[0]for r in displays})==20,'film photographs')
    for r in displays:
        f,k,origin=map(int,r[:3])
        a,b=ranges[k-1]
        require(a<=f<=b and origin==f-(408 if 58<k<67 else 0),'print timeline',f)
        require(r[3]==source[k-1][5] and r[7]==source[k-1][10],'print RGB',f)
        require(r[4]==f'{f:04}.png'and checksum(ROOT/'stills/film'/r[4])==r[5],'print file',f)
    study=report('air')
    require(study['blend']==receipt['blend'] and study['identical_maps'] and study['identical_views'],
            'independent air check')
    require((study['width'],study['height'])==(416,234) and
            study['compiled']['wet.so']==result['library_sha256'],'light pass build')
    require(set(study['code'])=={'survey/sight.py','survey/visibility.cpp','post/aerial.cpp',
                                  'post/airpass.py','post/grade.py','post/printlight.cpp'},'air code')
    for name,h in study['code'].items():
        require(checksum(ROOT/'src'/name)==h,'altered air source',name)
    require([s['shot'] for s in study['shots']]==air,'air indices')
    for i,s in zip(air,study['shots']):
        require((s['first'],s['last'])==tuple(ranges[i-1]),'air duration',i)
        require(source[i-1][6:8]==[s['maps_sha256'],s['rays_sha256']],'air fields',i)
    require(sum(s['last']-s['first']+1 for s in study['shots'])==study['fields']==5013,
            'air field count')
    # The uninterrupted gate flight remains the approved edition 37 negative.
    # Only the title and end card were rendered again using the credited scene.
    sources=receipt['sources']
    require(sources['37']['shots']==[58] and
            receipt['based_on']==sources['37']['blend']==provenance[57][3] and
            provenance[57][4]==receipt['table']==sources['37']['table'],'flight provenance')
    require(receipt['producer']==checksum(ROOT/'src/produce.py') and
            receipt['renderer']==checksum(ROOT/'src/render.py'),'source identity')
    require(receipt['credit_updates']==sources['38']['shots']==[4,67] and
            sources['38']['producer']==receipt['producer'] and sources['38']['blend']==receipt['blend']
            and sources['38']['table']==receipt['table'],'credited render')
    require(sorted(k for v in sources.values() for k in v['shots'])==list(range(1,68)),'source partition')
    for k,row in enumerate(provenance,1):
        src=sources[row[2]]
        require(k in src['shots'] and row[3:5]==[src['blend'],src['table']],'source version',k)
    light=rows(VERIFY/'weather.tsv')
    require(len(light)==result['frames']==LENGTH and result['pixels']==LENGTH*1920*1080,'RGB coverage')
    for f,row in enumerate(light,1):
        require(int(row[0])==f and int(row[5])==0 and all(0<=float(v)<=255 for v in row[1:5])
                and float(row[3])>=float(row[4]),'pre-encode spread',f)
    for n,field in enumerate(('y_source','y_final','spread_source','spread_final'),1):
        require(abs(statistics.mean(float(row[n])for row in light)-result[field])<1e-6,field)
    require(result['increases']==0 and result['y_final']<=result['y_source'],'reference levels')
    # The first four camera segments are continuous. Every other change
    # of shot is an edit and has no valid three-frame neighbourhood.
    interior=[(j,f) for j,(a,b) in enumerate(ranges,1)
              for f in range(a,b+1) if a<f<b or (j<=4 and 1<f<332)]
    colour=rows(VERIFY/'chroma.tsv')
    require(len(colour)==len(ranges),'chroma count')
    for k,(a,b) in enumerate(ranges,1):
        c=colour[k-1]
        require(list(map(int,c[:3]))==[k,a,b]and a<=int(c[-1])<=b,'chroma range',k)
        require(all(0<=float(v)<=200 for v in c[3:11]),'chroma metrics',k)
        # Shot 25 retains the original interference colours. AVC quantization
        # changes individual channel values even at identical RGB inputs.
        if k!=25:require(float(c[8])<float(c[4]) and float(c[11])<0,'chroma change',k)
        else:require(abs(float(c[8])-float(c[4]))<.01,'microscope chroma')
    pulse=rows(VERIFY/'airtime.tsv')
    require([(int(a[0]),int(a[1])) for a in pulse]==interior,'local light continuity')
    for a in pulse:
        require(0<=float(a[2])<=1 and abs(float(a[5]))<=510 and
                21<=int(a[6])<=1899 and 21<=int(a[7])<=1059 and
                (31<=int(a[8])<=49 or float(a[5])==0),'pulse window',a[:2])
    for key,indices,centres in (
            ('opening',[72,140,169],[f for j in (72,140,169) for f in range(j-11,j+13)]),
            ('south',[4427,4469,4554,4626,4693,4765],list(range(4384,4844)))):
        line=rows(VERIFY/(key+'.tsv'))
        require([int(q[1])for q in line]==centres and
                [(int(q[0]),int(q[1]))for q in line if int(q[2])]==
                [(j,f)for j in indices for f in (j,j+1)],'flight samples',key)
        require(all(0<=int(q[13])<=int(q[12]) and len(q)==21 for q in line),'feature tracking',key)
    print('Pre-encode weather check',len(light),'frames,',len(air),'outdoor passes,',
          len(pulse),'three-frame checks')

def final(ranges,visible):
    project=checksum(ROOT/'CUGB-Campus.blend')
    build=report('rebuild')
    require(build['original_sha256']==project==build['relocated_scene_sha256'],'campus identity')
    require(build['checked_blocks']==44837 and build['equal_selected_block_data'],'rebuild comparison')
    for p,s in build['relocated_frames'].items():require(checksum(ROOT/'stills'/p)==s,p)
    import still_metadata
    originals=still_metadata.verify()
    require(len(originals)==78 and build['render_metadata']=='still-metadata.tsv','still inventory')
    angles=rows(VERIFY/'angles.tsv')
    require(len({row[0]for row in angles})==19 and all(checksum(ROOT/'stills'/(row[0]+'.png'))==row[-1] for row in angles),
            'supplementary views')
    photos=rows(VERIFY/'album.tsv')
    require({int(row[0])for row in photos}==set(range(1,23)),'album pagination')
    require(len(photos)==len({row[-2]for row in photos})==57,'published images')
    for row in photos:require(checksum(ROOT/'stills'/row[-2])==row[-1],row[-2])
    album=report('book')
    require(album['pdf']==checksum(ROOT/'docs/CUGB-Frames.pdf')and
            album['album']==checksum(VERIFY/'album.tsv'),'notebook')
    require([(i['page'],i['png'])for i in album['images']]==
            [(int(row[0]),row[-2])for row in photos],'embedded pictures')
    r=report('render')
    require(r['blend']==project and r['table']==checksum(ROOT/'docs/shots.tsv'),'render inputs')
    require(r['verified_png_digests']and r['frames']==LENGTH and r['shots']==67,'rendered frames')
    clips=rows(VERIFY/'clips.tsv')
    visits=rows(VERIFY/'boundaries.tsv')
    require([int(q[0])for q in visits]==list(range(2,68)),'all shot boundaries')
    records=rows(VERIFY/'renders.tsv')
    require([int(q[0])for q in records]==list(range(1,LENGTH+1)),'frame numbers')
    weather(ranges,r,records,clips)
    cuts=report('cuts-page')
    edges=rows(VERIFY/'pace.tsv')
    require(cuts['html']==checksum(ROOT/'docs/cuts.html') and cuts['data']==checksum(VERIFY/'pace.tsv'),'cut viewer')
    require([int(row[2])for row in edges]==[b[0]for b in ranges[1:]],'cut viewer timing')
    require(cuts['frames']==[f for a,b in ranges[1:]for f in (a-1,a)] and not cuts['errors'],'reviewed frame pairs')
    require(cuts['links']==['docs/cuts.html#to-'+str(max(2,j))for j in range(1,68)],'camera links')
    # The album pairs 42 original PNG frames with five frames re-rendered
    # from the relocated project and ten fixed views. Two extra independent frames
    # (4671 and 5831) belong to the verification set only.
    independent=report('still-check')['comparison']
    require(set(independent)=={p for p in build['relocated_frames']if p[:4].isdigit()},'independent frames')
    lighting=report('light')
    photoset=report('light-page')
    require(photoset['page']==checksum(ROOT/'docs/light.html') and not photoset['errors']
            and len(photoset['pairs'])==len(lighting)==len(independent)==7,'comparison page')
    require([int(x['frame'])for x in lighting]==sorted(int(k[:4])for k in independent),'relocated comparison frames')
    for picture,entry in zip(lighting,photoset['pairs']):
        key=f"{picture['frame']:04}.png"
        detail=independent[key]
        require(picture['raised']==0 and picture['sha256']==[detail['still_sha256'],detail['weather_sha256']]
                and entry[1]=='../index.html#frame-'+str(picture['frame']),'comparison',key)
    for key,d in independent.items():
        require(d['still_sha256']==build['relocated_frames'][key] and
                d['animation_sha256']==records[int(key[:4])-1][-1],'independent record',key)
        require(d['weather_sha256']==checksum(VERIFY/'developed'/key) and d['animation']['luma_mae']<2
                and d['decoded'][str(int(key[:4]))]['luma_mae']<4,'weather match',key)
    original=[q for q in photos if q[-2][:4].isdigit() and q[-2]not in independent]
    require(len(original)==42 and len(set(q[-2]for q in photos)&set(independent))==5,'frame selection')
    for row in original:
        require(originals[row[-2]]==records[int(row[-2][:4])-1][-1],'original frame',row[-2])
    touches=rows(VERIFY/'touches.tsv')
    marks=sorted(int(r[-1])for r in rows(ROOT/'sound/cues.tsv')if r[0]=='Foley'and r[-1])
    require(len(marks)==216 and [int(q[4])for q in touches]==marks,'Foley marks')
    for q in rows(VERIFY/'reviews.tsv'):
        require('通过'in q[2]and q[-1]==clips[int(q[1])-1][-2],'approval',q[1])
    for i,k in enumerate(('clean','main')):
        file=ROOT/('CUGB-Tour.mp4' if i else 'CUGB-Tour-Clean.mp4')
        meta=report(k)
        require(meta['sha256']==checksum(file),'master',k)
        evidence=rows(VERIFY/(k+'.tsv'))
        require(len(clips)==len(evidence)==len(ranges),k)
        for j,(row,clip,bounds)in enumerate(zip(evidence,clips,ranges),1):
            require(int(row[0])==int(clip[0])==j and tuple(map(int,clip[1:3]))==bounds,'shot',j)
            require(row[5]==row[6]and row[-1]==clip[i-2],'decoded shot',j)
    snd=report('sound');cap=report('captions')
    stereo=report('stereo')
    require(stereo['pcm']==snd['pcm_sha256'] and stereo['movie']==snd['sha256'] and
            stereo['windows']*stereo['step_frames']==LENGTH and
            min(stereo['pcm_to_aac_lr'])>.97,'stereo identity')
    require([(int(a),int(b)) for a,b,*rest in rows(VERIFY/'stereo.tsv')]==
            [(f,f+5)for f in range(1,LENGTH+1,6)],'stereo times')
    watch=report('playback')
    clean_watch=report('clean-screen')
    require(clean_watch['sha256']==report('clean')['sha256'] and clean_watch['ended'] and
            clean_watch['speed']==1 and clean_watch['fullscreen'] and clean_watch['dimensions']==[1920,1080]
            and clean_watch['frames']==LENGTH and not clean_watch['webAudioBytes'] and
            not clean_watch['errors'] and not clean_watch['corrupt'] and not clean_watch['dropped']
            and clean_watch['at']==[LENGTH,67] and clean_watch['lastCallback']==LENGTH and
            [i[0] for i in clean_watch['sequence']]==list(range(1,68)),'clean playback')
    map_test=report('offline')['locator']
    require(map_test['file']==checksum(ROOT/'index.html') and not map_test['errors'] and
            map_test['paths']==dict(exterior=60,positions=5421,failures=[]),'live camera map')
    require(watch['sha256']==report('main')['sha256'] and watch['end'] and watch['speed']==1
            and not watch['muted'] and watch['webAudioBytes']>0 and not watch['dropped']
            and not watch['corrupt'] and not watch['errors'] and watch['decoded']==LENGTH
            and watch['lastCallback']==LENGTH and watch['at']==[67,LENGTH] and
            [k[0]for k in watch['sequence']]==list(range(1,68)),'continuous playback')
    for name in ('clean','main'):
        proof=report('display-'+name)
        require(proof['sha256']==report(name)['sha256'] and proof['source_table']==checksum(VERIFY/'weather.tsv')
                and proof['frames']==LENGTH and proof['total_pixels']==LENGTH*1920*1080,'colour test',name)
        require(all(proof['stream']['color_'+q]=='bt709'for q in ('space','transfer','primaries'))
                and proof['stream']['color_range']=='tv','BT.709',name)
        seq=rows(VERIFY/('display-'+name+'.tsv'))
        require([int(a[0])for a in seq]==list(range(1,LENGTH+1)) and
                all(abs(sum(float(r[i])for r in seq)/LENGTH-proof['decoded'][i-1])<1e-6
                    for i in [1,2]),'decoded levels',name)
        require(all(d<v for d,v in zip(proof['decoded'],proof['original'])),'reference levels',name)
    require(snd['sha256']==cap['main_sha256']==report('main')['sha256'],'main')
    require(cap['clean_sha256']==report('clean')['sha256'],'clean')
    require(snd['pcm_sha256']==r['mix']==checksum(ROOT/'sound/Mix.wav')and snd['pcm_samples']==SAMPLES,'mix')
    require(snd['full_decode']and snd['continuous_timestamps']and snd['max_abs_lag_samples']<=1
            and snd['ebu']['true_peak_dbtp']<-1 and -16.7<=snd['ebu']['integrated_lufs']<=-15.3,'sound check')
    require(not cap['flagged'] and cap['count']==47 and cap['exposures']==len(visible),'captions')
    require([int(a[1])for a in rows(VERIFY/'captions.tsv')]==visible,'on-screen title frames')
    require(cap['locations_sha256']==checksum(ROOT/'docs/post/places.tsv'),'caption source')
    edit=report('edit');check=report('edit-match')
    require(edit['frames']==LENGTH and edit['relative'] and not edit['proxy'] and edit['strips']==
            {'SOUND':3,'MOVIE':67,'IMAGE':47},'edit strips')
    require(check['movie_sha256']==cap['clean_sha256'] and check['mix_sha256']==snd['pcm_sha256'],'VSE sources')
    require(len(check['frames'])==53 and
            set(map(int,check['frames']))==set(edit['preview_frames']) and
            all(str(f) in check['frames'] for f in range(LENGTH-5,LENGTH+1)),'edit frame coverage')
    for k,detail in check['frames'].items():
        offsets=detail['native_mae_by_offset']
        require(detail['nearest_offset']==detail['native_nearest_offset']==0 and
                offsets['0']<3 and all(v>offsets['0'] for i,v in offsets.items()if i!='0')
                and detail['luma_mae']<3,'edit comparison',k)
    require(check['audio']['valid_samples']==SAMPLES and
            {row[0]for row in check['audio']['frame_lag_correlation']}==set(edit['preview_frames']) and
            all(lag==0 and ncc>.9999 for k,lag,ncc in check['audio']['frame_lag_correlation']),
            'edit sound')
    relocated=report('edit-relocated')
    require(relocated['sha256']==checksum(ROOT/'CUGB-Edit.blend')and relocated['relative']and relocated['mixdown']
            and len(relocated['media'])==53 and len(relocated['preview_frames'])==15
            and set(relocated['matches'])=={'replay.wav',*(f'{f:04}.png' for f in relocated['preview_frames'])},
            'relocated edit')
    for key,value in relocated['media'].items():
        require((ROOT/key).resolve().is_relative_to(ROOT) and checksum(ROOT/key)==value,'relocated media',key)
    links=report('offline')['prints']
    require(links['page']==checksum(ROOT/'index.html')and not links['errors']and links['two_pause_tests']
            and links['still']==[[int(a[1]),int(a[0]),'stills/film/'+a[4]]for a in rows(ROOT/'stills/film/index.tsv')]
            and links['compare']==[[int(r['shot']),r['frame'],'docs/light.html#f'+str(r['frame'])]for r in lighting],
            'player and still links')
    print('Verified both masters, edit sources,',len(photos),'published views and',len(visits),'joins')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--decode',action='store_true',help='Also check the two video streams with FFmpeg')
    d=p.parse_args()
    manifest()
    final(*assets())
    sys.path.insert(0,str(ROOT/'src/survey'))
    import credit_check
    credit_check.verify(report('credits'),d.decode,checksum)
    import byline
    byline.verify(report('byline'),checksum)
    if d.decode:
        for k,name in [('main','CUGB-Tour.mp4'),('clean','CUGB-Tour-Clean.mp4')]:
            subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('match_frames.py')),str(ROOT/name),
                            '--check',str(VERIFY/(k+'.tsv'))],check=True)
    print('PASS',LENGTH,'frames,',LENGTH/FPS,'seconds')
if __name__=='__main__':main()
