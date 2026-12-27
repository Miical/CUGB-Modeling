"""Build a printable Chinese shooting notebook from the supplied full gate renders.
No network, external image, or off-screen generation. PNGs are served next to
the document. Optional PDF printing uses an installed Chromium with Playwright.
"""
from pathlib import Path
import re, json
import argparse, base64, csv, hashlib, html, os, struct
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
AUTHOR=json.loads((ROOT/'PROJECT.json').read_text(encoding='utf-8'))['author']
PHOTO=ROOT/'stills'
def rows(p):
    with p.open(encoding='utf8',newline='') as f:return list(csv.reader(f,delimiter='\t'))[1:]
shots=[(*map(int,r[0].split('–')),int(r[1]),r[4],r[6])for r in rows(ROOT/'docs/shots.tsv')]
cameras={f'C{i:02}':1295 for i in range(1,8)}
# The R302 camera reproduces the view in R302_001, using the reconstruction.
cameras.update(A05=375,B01=3210,R302=3210)
def key(x):
    if isinstance(x,int):
        a,b,k,t,l=next(row for row in shots if row[0]<=x<=row[1])
        return f'{x:04}',f'镜 {k:02}　/　{x:04}',f'{l} mm',t
    return f'{x}-{cameras[x]:04}',f'{x}　/　{cameras[x]:04}',('场景 03' if x=='B01' else '场景 02'),''
def fmt(x):
    if type(x) in (str,int):x=(x,'')
    return x
def checksum(p):return hashlib.sha256(p.read_bytes()).hexdigest()
pages=[]
def page(layout,name,main,items,tone='',hint='',chapter='学院路校区'):
    pages.append((layout,name,main,list(map(fmt,items)),tone,hint,chapter))

page('front','去往山河的路','',[(25,'叶尖的露水')],'dark')
page('trio','叶尖到天边',
    '露珠落下，扇形的叶子轻轻弹起。枝条间先露出一排窗，再往上，东操场、楼群和西山才一起出现。整段飞行用了十三秒多，直到东门前才有第一次切景。',
    [(237,'从冬旭广场上空望向西山'),(75,'露珠落下后'),(157,'树梢上的教五楼')],
    hint='四台相机用同一条轨迹。焦距固定在 26.8 毫米，景别的改变来自摄影机后退和升高。',chapter='晨露')
page('photograph','学院路二十九号',
    '站在门前，可以透过两排石柱看见教五楼。沿着这条视线穿过校门，冬旭广场就在脚下。',[('A05','东门')],'dark')
page('panel','广场上的两次转身',
    '跟着学生走向教五楼，转身回望东门，再从塑像背后看广场西端。',
    [(502,'走进冬旭广场'),(586,'从塑像旁回望东门'),(776,'教五楼与广场'),('C01','教五楼门廊')],chapter='冬旭广场')
page('trio','转角处的校徽',
    '绕过逸夫实验楼的东南角，成排的长窗折向另一边。抬头看，两面墙上各有一枚蓝白校徽。',
    [(899,'逸夫实验楼'),('C07','西南入口'),('C02','东翼的玻璃雨棚')],
    hint='博物馆设在东翼十至十二层。两个独立机位留在场景 02，方便沿立面再看一次。',chapter='逸夫实验楼')
page('photograph','雨停在摇篮路',
    '日光斜穿过树干。雨留下的水面接住一条亮边，沿着车道一直伸向树荫深处。',[(989,'摇篮路东段')],'dark')
page('panel','从入口辨认一栋楼',
    '看门旁的两块牌子、白色檐口下的阴影、树干之间的红砖墙，还有挑廊上的圆窗。',
    [('C04','教三楼南门'),('C05','教二楼正门'),(1256,'教四楼与行道树'),('C06','教十三楼')],chapter='教学区')
page('trio','从庭院走到窗前',
    '先在积水里遇见一排倒过来的窗。沿路口抬高视线，教学楼和科研楼之间的距离就清楚了。再靠近一点，窗里有人正伏在实验台前。',
    [(1509,'教一楼与科研楼一带'),(1121,'教二楼前的积水'),(1630,'科研楼九层')],
    hint='留意树影从一面墙移到另一面墙的方向。下一页沿着同一扇窗，走进晶体光学实验课。',chapter='求真路')
page('panel','从薄片到水面',
    '转动载物台，干涉色在视野中变换。镜下的蓝色和金色在淼园的倒影里又出现了一次。',
    [(1685,'科研楼九层的实验课'),(1737,'偏光显微镜'),(1821,'正交偏光下的薄片示意'),(1930,'淼园')],'dark',chapter='晶体光学')
page('panel','走出实验室',
    '竹径、实习室外的钻塔、球场边的矿石。沿校园里这条路走，地质课也延伸到室外。',
    [(2179,'晶园竹径'),(2312,'现代钻探实践中心一带'),('C03','露天钻塔'),(2501,'金石坪 · 斑岩型铜矿石')],chapter='实践教学')
page('panel','圆弧接着圆弧',
    '篮球从指尖飞出，穿过篮圈。看台旁换成转动的车轮，最后在图书馆的弧形门厅前慢下来。',
    [(2422,'东操场'),(2468,'篮下'),(2578,'踏上摇篮路'),(2806,'中国地质图书馆')],chapter='午后')
page('trio','书架之间',
    '沿路追着单车向前，到了秋时广场，脚步拾级而上。借阅大厅里，一条长尾从书架上方伸过来。绕到另一边，才看见整副骨架。',
    [(2996,'中国地质图书馆借阅大厅'),(2677,'摇篮路上'),(2886,'图书馆前的台阶')],
    hint='墙上写着“有馆尤贵有书，有书尤贵有用”。展品形态参照馆内照片，物种与材质没有定论。',chapter='中国地质图书馆')
page('photograph','把走过的路放回校园',
    '沿用一张公开斜航片的视角，重新拍摄三维校园。选取三十九个控制点，用檐口、看台和东门校对楼群的高低和远近。',[('R302','航片对照机位')],'dark')
page('trio','两片操场之间',
    '抬高视线，田径场和球场落在同一幅画面里。中间是刚刚走过的教学楼和图书馆。从这里沿摇篮路向西，就到了学生宿舍和食堂。',
    [(3210,'东、西两片校园'),(3041,'校史馆外的中北路'),(3107,'学九楼前的摇篮石')],
    hint='同一座校园，上一页从街外斜看，这一页从高处俯视。试着沿运动场找到东门，再去找另一头的拱顶。',chapter='学院路校区')
page('panel','从宿舍院到红瓦长街',
    '银杏、藤架和草坪把学生生活区串在一起。体育馆旁那一列红瓦房是南侧家属区。',
    [(3742,'学生生活区'),(3850,'夏日广场'),(3978,'鑫园留影'),(4197,'南侧家属区')],chapter='生活区')
page('panel','越过南门',
    '从地大南路穿过南门，掠过看台的白色顶篷。图书馆从树后升起，楼间小路连成一片。',
    [(4383,'从地大南路望向南门'),(4444,'西操场看台'),(4526,'越过球场望向图书馆'),(4594,'教学区上空')],chapter='飞行')
page('photograph','转身又见跑道',
    '转过教学区，刚刚越过的看台又出现在画面右边。顺着红色弯道望过去，攀岩墙上有人正伸出手去。',
    [(4703,'回望跑道与攀岩场')],'night')
page('trio','手攀到高处',
    '目光沿着岩点向上。直到手指扣住下一处支点，镜头才越过攀岩墙，让西山从檐口上方露出来。',
    [(5038,'攀岩场'),(4914,'保护与配合'),(5123,'西操场弧形看台')],
    hint='从近处的支点转到看台的弧线。跑者沿弯道加速，把视线送向最后一片天光。',chapter='西操场')
page('photograph','天还没有黑',
    '一盏灯先亮起来，另一侧的灯接上。跑道和球场把刚刚走过的校园连在夜色里。',[(5280,'东西操场')],'night')
page('trio','灯下的归途',
    '图书馆亮起灯时，台阶上还有人往里走。沿摇篮路回去，翻开野外实习簿，熟悉的扇形就夹在那两行字旁边。',
    [(5612,'野外实习簿'),(5348,'秋时广场'),(5478,'摇篮路')],
    'night',hint='后来，我走过很多山。\n最常梦见的，还是这条路。',chapter='入夜')
page('photograph','西山还在',
    '再看一次早晨的天际线。近处的屋顶渐渐暗下去，山脊沿着天边延伸，城里还有灯亮着。',[(5720,'从学院路望向西山')],'night')
page('imprint','图版索引与说明','',[('B01','东西校园正射总图')])

def layout(edition=None):
    global pages
    index=[]
    css=(HERE/'album.css').read_text(encoding='utf8')
    out=[f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="author" content="{html.escape(AUTHOR)}"><title>去往山河的路 · 学院路校区取景手记</title>',
         '<meta name="viewport" content="width=1120"><style>'+css+'</style><body>']
    for n,(style,title,txt,items,tone,hint,chapter) in enumerate(pages,1):
        if edition and n not in edition:continue
        pieces=[]
        for x,subject in items:
            k,slug,info,where=key(x)
            src=PHOTO/(k+'.png')
            with src.open('rb')as f:
                header=f.read(24)
            assert header[:8]==b'\x89PNG\r\n\x1a\n'
            w,h=struct.unpack('>II',header[-8:])
            assert (w,h)==(3840,1920) if x=='B01' else w>=1920 and 9*w==h*16
            data=dict(page=n,name=title,subject=subject,reference=slug,info=info,shot=where,png=src.name,sha256=checksum(src))
            index.append(data)
            im=f'<img src="../stills/{k}.png" alt="{html.escape(subject)}" width="{w}" style="height:auto">'
            full='<a class="image" title="打开原始 PNG" href="../stills/'+k+'.png">'+im+'</a>'
            if isinstance(x,int):
                slug=f'<a class="screen" href="../index.html#frame-{x}" title="在影片中找此帧">{slug}</a>'
            im=full
            long=slug+'　/　'+info
            cap=f'<span>{subject}</span><em>{slug}</em>'
            pieces.append((im,long,'<figure>'+im+f'<figcaption>{cap}</figcaption></figure>'))
        number=f'{n:02}'
        out.append(f'<section class="{style} {tone}" aria-label="{title}" id="p{number}">')
        pic,label,_=pieces[0]
        sub=items[0][1]
        right=f'<i>{number}　/　{len(pages):02}</i>'
        geo=f'<span class="tag">{chapter}</span>'
        titlebar=f'<header>{geo}<span>去往山河的路　　学院路校区取景手记</span></header>'
        if style=='front':
            out.append(pic+'<div class="folio"><h1>去往山河的路<span class="seal">北<br>地</span></h1>'
                +f'<div class="school">中国地质大学（北京）<small>学院路校区　/　取景手记</small><small>作者　{html.escape(AUTHOR)}</small></div></div>')
        elif style=='photograph':
            out.append(pic+f'<div class="base"><div><em>{sub}　{label}</em><h2>{title}</h2></div><p>{txt}</p></div>{right}')
        elif style=='panel':
            out.append(f'<header><div class="heading"><b>{title}</b>{geo}</div>{right}</header>'
                      +'<div class="pairs">'+''.join(q[2]for q in pieces)+'</div>'
                      +f'<footer style="letter-spacing:.01em;font-size:15px">{txt}</footer>')
        elif style=='trio':
            out.append(titlebar+'<div class="layout"><div>'+pieces[0][-1]+
                       f'<div class="prose"><h2>{title}</h2><p>{txt}</p></div></div><div class="aside">'+
                       ''.join(x[2]for x in pieces[1:])+'<div class="hint">'+hint.replace('\n','<br>')+'</div></div></div>'
                       +f'<footer><span>{label}</span>{right}</footer>')
        elif style=='imprint':
            out.append(titlebar+pic+f'<div class="plan label"><span>学院路校区　/　正北朝上</span><em>{label}</em></div>'+'''
              <div class="notes"><h2>照着画面找机位</h2>
              <p>图版选自调色前的三维渲染。图注中的“镜”是影片的制作镜号，斜线后是帧号。第一帧从 1 起算，按每秒 24 帧排列。</p>
              <p>在 Blender 里选场景 01，输入对应帧号，即可查看那一刻的取景。封面是第 25 帧。</p>
              <p>A、C 和 R 开头的是场景 02 的固定机位。B01 是场景 03 的正射总图。选中相机，按 Ctrl 和小键盘 0，再跳到图注中的帧。</p>
              <p>地点以公开资料为据。楼背、室内和远景有推定与简化。影片中的学生、天气和光线为创作。总图不作为测绘依据。</p></div>
              <div class="credits">
              <p><strong>地图与路网</strong> © OpenStreetMap contributors　·　openstreetmap.org/copyright　·　Open Database License 1.0<br>
              <strong>地形</strong> Mapzen Terrain Tiles / Skadi　·　SRTM data courtesy of the U.S. Geological Survey.</p>
              <p><strong>校外建筑参考及个别校内补点</strong> 3D-GloBFP　·　Yangzi Che, Xuecao Li, Xiaoping Liu, Yuhao Wang, Weilin Liao, Xianwei Zheng, Xucai Zhang, Xiaocong Xu, Qian Shi, Jiajun Zhu, Honghui Zhang, Hua Yuan, Yongjiu Dai.　10.6084/m9.figshare.28904453.v4　·　10.6084/m9.figshare.28906499.v3<br>
              CC BY 4.0　·　creativecommons.org/licenses/by/4.0/　·　按范围筛选、简化和投影，部分高度采用邻近估计。</p>
              <p><strong>查考</strong> 资料出处、数据变换、字体与许可详见随附工程的 docs/DATA.md 及 docs/REFERENCES.md。</p></div>'''
              +f'<footer><span>中国地质大学（北京）　/　学院路校区三维重建</span>{right}</footer>')
        else:raise ValueError(style)
        out.append('</section>')
    assert len({r['png']for r in index})==len(index)
    return '\n'.join(out+['</body></html>']),index

def stamp_author(path):
    """Incrementally update a newly printed Chromium/Skia PDF 1.4 Info dictionary.

    Leave all tagged pages, embedded font subsets and JPEG streams untouched.
    Restrict the parser to the simple classic xref trailer emitted by this print job.
    """
    with path.open('rb+') as fp:
        meta=fp.read(4096)
        fp.seek(-1024,os.SEEK_END)
        end=fp.read()
        trailer=re.search(rb'trailer\s*<<(.*?)>>\s*startxref\s*(\d+)\s*%%EOF\s*$',end,re.S)
        if not trailer or b'/Prev' in trailer[1] or b'/Encrypt' in trailer[1]:
            raise ValueError('Unexpected print trailer. Inspect the Chromium build.')
        ref=re.search(rb'/Info\s+(\d+) 0 R',trailer[1])
        if not ref:raise ValueError('No document info')
        head=ref[1]+b' 0 obj'
        info=re.search(rb'(?m)^'+head+rb'\s*<<(.*?)>>\s*endobj',meta,re.S)
        if not info or b'/Author' in info[1]:raise ValueError('Unexpected document info')
        author=(b'\xfe\xff'+AUTHOR.encode('utf-16-be')).hex().upper().encode()
        offset=fp.tell()
        fp.write(head+b'\n<<'+info[1]+b'\n/Author <'+author+b'>>>\nendobj\n')
        cross=fp.tell()
        fp.write(b'xref\n'+ref[1]+b' 1\n%010d 00000 n \n' % offset)
        fp.write(b'trailer\n<<'+trailer[1]+b'\n/Prev '+trailer[2]+b'>>\nstartxref\n%d\n%%%%EOF\n' % cross)

def printdoc(file,pdf,exe,count):
    from playwright.sync_api import sync_playwright
    with sync_playwright()as p:
        browser=p.chromium.launch(headless=True,executable_path=str(exe.resolve()),
            args=['--disable-background-networking','--host-resolver-rules=MAP * ~NOTFOUND'])
        web=browser.new_page(locale='zh-CN',offline=True,viewport={'width':1120,'height':792})
        errors=[]
        web.on('pageerror',lambda err:errors.append(str(err)))
        web.on('requestfailed',lambda x:errors.append((x.url,x.failure)))
        web.on('request',lambda x:None if x.url.startswith(('file:','data:image/jpeg;'))else errors.append(x.url[:128]))
        web.emulate_media(media='print')
        web.goto(file.resolve().as_uri())
        # This PDF can travel independently. Keep machine-specific file
        # paths and local hyperlink actions out of the printed edition.
        web.evaluate("""()=>document.querySelectorAll('a').forEach(a=>a.removeAttribute('href'))""")
        # Encode the PDF's embedded photographs at their full pixel dimensions.
        # Both the HTML edition and the contact index keep the original PNGs.
        # No crop, rescale, colour grading or text is applied here.
        from PIL import Image
        from io import BytesIO
        pictures=web.locator("img").all()
        for pic in pictures:
            source=pic.get_attribute('src')
            image=(file.parent/source).resolve()
            assert image.parent==PHOTO.resolve() and image.suffix=='.png'
            stream=BytesIO()
            with Image.open(image)as im:
                assert im.mode=='RGB',image
                im.save(stream,format='JPEG',quality=96,subsampling=0,optimize=True)
            pic.evaluate("async (el,j)=>{el.src='data:image/jpeg;base64,'+j;await el.decode()}",
                         base64.b64encode(stream.getvalue()).decode('ascii'))
        sizes=web.evaluate("""async()=>{
            // Each replacement has just been decoded individually. Requesting
            // another decode for all offscreen images can exhaust the image
            // budget. Verify the DOM here and inspect the PDF image streams
            // separately after printing.
            for(const m of document.images){
              if(!m.complete || !m.naturalWidth || !m.naturalHeight)
                throw new Error('Missing image: '+m.alt);
            }
            await Promise.all([...document.fonts].map(f=>f.load()));await document.fonts.ready;
            return [...document.querySelectorAll('section')].map(page=>{
              let base=page.getBoundingClientRect();
              let data=[page.id,base.width,base.height];
              for(let item of page.querySelectorAll('*')){
                let r=item.getBoundingClientRect();
                if(r.x<base.x-1||r.y<base.y-1||r.right>base.right+1||r.bottom>base.bottom+1)data.push(item.outerHTML.slice(0,90));
              }
              return data;
            })
        }""")
        assert not errors and len(sizes)==count and all(s[1:]==[1120,792]for s in sizes),(errors,sizes)
        pdf.parent.mkdir(exist_ok=True,parents=True)
        # Stream large albums in bounded pieces so the complete PDF need
        # not be held as a single encoded message in the browser driver.
        dev=web.context.new_cdp_session(web)
        job=dev.send('Page.printToPDF',dict(preferCSSPageSize=True,printBackground=True,
            displayHeaderFooter=False,generateTaggedPDF=True,generateDocumentOutline=True,
            marginTop=0,marginBottom=0,marginLeft=0,marginRight=0,
            transferMode='ReturnAsStream'))
        token=job['stream']
        part=pdf.with_suffix('.printing.pdf')
        with part.open('wb')as stream:
            while True:
                r=dev.send('IO.read',dict(handle=token,size=262144))
                stream.write(base64.b64decode(r['data']) if r.get('base64Encoded') else r['data'].encode())
                if r.get('eof'):break
        dev.send('IO.close',dict(handle=token))
        stamp_author(part)
        part.replace(pdf)
        assert not errors,errors
        print('Printed',count,'pages',int(pdf.stat().st_size),'bytes, Chromium',browser.version)
        browser.close()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pdf',type=Path,help='Optional output PDF')
    p.add_argument('--chromium',type=Path,help='Local Chrome or Chromium with Playwright support')
    p.add_argument('--pages',type=int,nargs='+',help='Optional proof sheet subset')
    p.add_argument('--html',type=Path,default=ROOT/'docs/frames.html')
    p.add_argument('--index',type=Path,default=ROOT/'docs/verification/album.tsv')
    d=p.parse_args()
    if bool(d.chromium)!=bool(d.pdf):p.error('Use --pdf and --chromium together')
    if d.pages and (not d.html.stem.startswith('proof-')or not d.index.stem.startswith('proof-')):p.error('Use proof- output names for partial tests')
    source,data=layout(d.pages)
    # Preserve relative paths when run on a separate proofing directory.
    if d.html.parent.resolve()!=(ROOT/'docs').resolve():
        prefix=Path(os.path.relpath(ROOT,d.html.parent)).as_posix()+'/'
        source=source.replace('../data/',prefix+'data/').replace('../stills/',prefix+'stills/').replace('../index.html',prefix+'index.html')
    d.html.parent.mkdir(parents=True,exist_ok=True)
    d.html.write_text(source,encoding='utf8')
    d.index.parent.mkdir(parents=True,exist_ok=True)
    with d.index.open('w',encoding='utf8',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n',delimiter='\t')
        w.writeheader();w.writerows(data)
    print('Linked',len(data),'stills')
    if d.pdf:printdoc(d.html,d.pdf,d.chromium,len({r['page']for r in data}))
if __name__=='__main__':main()
