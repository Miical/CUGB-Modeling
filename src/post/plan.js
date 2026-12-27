// B01. The image and the row spans share the Blender camera and native pixel grid.
// Hit testing is based on the model. There are no network calls or colour-key reads.
if(plan) {
    const {width:W,height:H,metres_per_pixel:mpp,codes}=plan;
    const clamp=(a,b,c)=>Math.min(c,Math.max(a,b));
    const decode=atob(plan.spans), word=i=>decode.charCodeAt(i)+256*decode.charCodeAt(i+1);
    const hits=new Uint8Array(W*H), bounds=codes.map(()=>[W,H,0,0]);
    const areas=codes.map(()=>new Path2D());
    for(let i=0;i<decode.length;i+=8) {
        const k=word(i), y=word(i+2),a=word(i+4),b=word(i+6), r=bounds[k];
        hits.fill(k,y*W+a,y*W+b);
        areas[k].rect(a,y,b-a,1);
        r[0]=Math.min(r[0],a);r[1]=Math.min(r[1],y);
        r[2]=Math.max(r[2],b);r[3]=Math.max(r[3],y+1);
    }
    const groups=codes.map(code=>rows.filter(r=>r.code===code).sort((a,b)=>(+b.area||0)-(+a.area||0)));
    const c=el('overview'), ctx=c.getContext('2d',{alpha:false}), image=new Image();
    let k=0, z=1, cx=W/2, cy=H/2, pending=false, shown=false;
    let w,h,s,ox,oy,viaPointer=false,hover=0;
    function view(){
        w=c.clientWidth;h=c.clientHeight;
        s=z*Math.min(w/W,h/H);
        const limit=(v,L,d)=>s*L<=d?L*.5:clamp(d*.5/s,v,L-d*.5/s);
        cx=limit(cx,W,w);cy=limit(cy,H,h);
        ox=w*.5-s*cx;oy=h*.5-s*cy;
    }
    function name(j){
        const r=groups[j][0];
        return r?r.desc.split(' · 模型 ')[0]:'';
    }
    function tip(j){
        hover=j;
        txt('tip',j&&j!==k&&name(j)?name(j):current.desc);
    }
    const box=el('track'), slider=el('scrub');
    let spec=null;
    function currentView(){
        return spec&&box.checked&&shown;
    }
    function displayPath(reset=false){
        spec=current?tracks[current.track]:null;
        el('trace').hidden=!spec;
        el('studio').hidden=!currentView();
        if(!spec)return;
        if(reset){
            slider.min=spec.first;
            slider.max=spec.last;
            slider.value=current.frame;
        }
        if(!currentView())return;
        const n=+slider.value, p=spec.way[n-spec.first];
        txt('movecam',String(current.track).padStart(2,'0')+'　'+spec.name);
        txt('readframe','第 '+n+' 帧');
        txt('walkcopy',spec.move+'。');
        const pitch=p[4];
        const attitude=Math.abs(pitch)<.5?'平视':(pitch>0?'仰':'俯')+Math.abs(pitch).toFixed(1)+'°';
        txt('walkfine',spec.lens+' mm　·　镜头行程 '+spec.distance.toFixed(1)+' m　·　模型高度 '+
            p[2].toFixed(1)+' m　·　'+attitude+'。白线为本镜路线，青色箭头为视轴的水平朝向。拖动滑块逐帧查看。');
    }
    function drawPath(){
        if(!currentView())return;
        const [X,Y,Z,angle]=spec.way[Number(slider.value)-spec.first];
        const x=X*s+ox,y=Y*s+oy;
        ctx.save();ctx.lineJoin='round';ctx.lineCap='round';
        // The actual horizontal camera track. The marker is drawn in CSS
        // pixels to remain readable at every map scale. It is not a frustum.
        ctx.beginPath();
        for(let i=0;i<spec.way.length;i++){
            const p=spec.way[i],a=p[0]*s+ox,b=p[1]*s+oy;
            if(i===0)ctx.moveTo(a,b);else ctx.lineTo(a,b);
        }
        ctx.lineWidth=4;ctx.strokeStyle='#0a292aab';ctx.stroke();
        ctx.lineWidth=1.9;ctx.strokeStyle='#fff';ctx.stroke();
        const start=spec.way[0];
        ctx.beginPath();ctx.arc(start[0]*s+ox,start[1]*s+oy,3.2,0,Math.PI*2);
        ctx.lineWidth=1.3;ctx.fillStyle='#fff';ctx.fill();ctx.strokeStyle='#0d2224';ctx.stroke();
        if(x<0||x>w||y<0||y>h){
            ctx.fillStyle='#0a2024eb';ctx.fillRect(9,47,124,29);
            ctx.fillStyle='white';ctx.font='13px sans-serif';ctx.fillText('机位在当前图外',20,66);
        }else{
            ctx.translate(x,y);ctx.rotate(angle*Math.PI/180);
            ctx.beginPath();ctx.moveTo(23,0);ctx.lineTo(6,7);ctx.lineTo(9,0);
            ctx.lineTo(6,-7);ctx.closePath();
            ctx.fillStyle='#81f9ea';ctx.strokeStyle='#04232e';ctx.lineWidth=3;ctx.stroke();ctx.fill();
            ctx.beginPath();ctx.arc(0,0,5.4,0,Math.PI*2);
            ctx.lineWidth=3;ctx.fillStyle='#81f9ea';ctx.stroke();ctx.fill();
        }
        ctx.restore();
    }
    function follow(){
        if(!currentView())return;
        const r=bounds[k];
        let left=r[0],top=r[1],right=r[2],bottom=r[3];
        for(const [x,y] of spec.way){
            left=Math.min(left,x);right=Math.max(right,x);top=Math.min(top,y);bottom=Math.max(bottom,y);
        }
        z=clamp(1,Math.min(W*.65/Math.max(1,right-left),H*.56/Math.max(1,bottom-top)),11);
        cx=(left+right)*.5;cy=(top+bottom)*.5;refresh();
    }
    box.onchange=()=>{displayPath();if(box.checked)follow();else focus();};
    slider.oninput=()=>{displayPath();refresh();};
    el('startpath').onclick=()=>{slider.value=spec.first;slider.oninput();};
    el('centerpath').onclick=()=>{slider.value=current.frame;slider.oninput();};
    function draw(){
        pending=false;
        if(!shown||!image.naturalWidth)return;
        view();
        const d=Math.min(2,window.devicePixelRatio||1);
        if(c.width!==Math.round(w*d)||c.height!==Math.round(h*d)){
            c.width=Math.round(w*d);c.height=Math.round(h*d);
        }
        ctx.setTransform(d,0,0,d,0,0);
        ctx.fillStyle='#132a30';ctx.fillRect(0,0,w,h);
        ctx.imageSmoothingQuality='high';
        ctx.save();ctx.translate(ox,oy);ctx.scale(s,s);ctx.drawImage(image,0,0);
        if(k>0){
            const r=bounds[k], pad=Math.max(4,5/s);
            ctx.fillStyle='#10273042';ctx.fillRect(0,0,W,H);
            ctx.save();ctx.clip(areas[k]);ctx.drawImage(image,0,0);
            ctx.fillStyle='#ffcf566b';ctx.fillRect(0,0,W,H);ctx.restore();
            const x=r[0]-pad,y=r[1]-pad,b=r[2]-r[0]+2*pad,t=r[3]-r[1]+2*pad;
            // Open corners stay legible when a gate fills just a few pixels.
            const a=Math.min(13/s,Math.min(b,t)*.31);
            ctx.beginPath();
            for(const dx of [0,b])for(const dy of [0,t]){
                ctx.moveTo(x+dx+(dx?-a:a),y+dy);ctx.lineTo(x+dx,y+dy);
                ctx.lineTo(x+dx,y+dy+(dy?-a:a));
            }
            ctx.strokeStyle='#1c222488';ctx.lineWidth=4.5/s;ctx.stroke();
            ctx.strokeStyle='#ffe09a';ctx.lineWidth=2.4/s;ctx.stroke();
        }
        ctx.restore();
        drawPath();
        const m=[200,100,50,20,10,5].find(v=>v*s/mpp<=Math.min(146,.3*w))||5;
        txt('scale',m+' m');el('scale').style.width=Math.round(m*s/mpp)+'px';
        el('still').disabled=!current.frame;
        txt('still',current.frame?'看片中帧':'暂无画面');
    }
    function refresh(){
        if(shown&&!pending){pending=true;requestAnimationFrame(draw);}
    }
    function middle(){
        if(k<1)return;
        const [a,b,x,y]=bounds[k];cx=(a+x)*.5;cy=(b+y)*.5;
    }
    function focus(){
        if(currentView()){follow();return;}
        const [a,b,x,y]=bounds[k];
        z=clamp(1,Math.min(W*.61/(x-a),H*.59/(y-b)),10);
        middle();refresh();
    }
    onSelect=r=>{
        const j=codes.indexOf(r.code);
        if(j!==k){k=j;if(z>1&&!viaPointer)middle();}
        displayPath(true);if(currentView()&&!viaPointer)follow();
        tip(0);refresh();
    };
    function xy(x,y){return [(x-ox)/s,(y-oy)/s];}
    function at(x,y){
        const [a,b]=xy(x,y);
        return a>=0&&a<W&&b>=0&&b<H?hits[Math.floor(b)*W+Math.floor(a)]:0;
    }
    function choose(x,y){
        const id=at(x,y);
        if(!id||!groups[id].length)return;
        viaPointer=true;
        const r=groups[id].find(v=>filtered.includes(v))||groups[id][0];
        if(!filtered.includes(r)){el('q').value='';el('scope').value='';filter();}
        activate(r,true);viaPointer=false;
    }
    function zoom(factor,x=w*.5,y=h*.5){
        const [a,b]=xy(x,y), next=clamp(1,z*factor,13);
        cx=a+(cx-a)*z/next;cy=b+(cy-b)*z/next;z=next;view();refresh();
    }
    function toggle(){
        shown=!shown;
        el('switch').setAttribute('aria-pressed',String(shown));
        txt('switch',shown?'返回镜头':'全校找楼');
        el('navframe').hidden=shown;
        el('ortho').hidden=el('navplan').hidden=!shown;
        displayPath(true);
        if(shown){view();if(currentView())follow();refresh();}
    }
    const pos=e=>{const r=c.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top];};
    c.onwheel=e=>{e.preventDefault();zoom(Math.exp(-clamp(-260,e.deltaY,260)*.0027),...pos(e));};
    const drag=new Map();
    let moved=false,start;
    const touches=()=>{
        const [a,b]=drag.values();
        if(!b)return [a[0],a[1],0];
        return [(a[0]+b[0])/2,(a[1]+b[1])/2,Math.hypot(a[0]-b[0],a[1]-b[1])];
    };
    c.onpointerdown=e=>{
        if(e.button!==0)return;
        c.setPointerCapture(e.pointerId);drag.set(e.pointerId,pos(e));
        start=pos(e);moved=drag.size>1;c.style.cursor='grabbing';
    };
    c.onpointermove=e=>{
        const p=pos(e);
        if(!drag.has(e.pointerId)){
            const j=at(...p);
            c.style.cursor=groups[j].length?'pointer':'grab';
            if(j!==hover)tip(j);
            return;
        }
        if(Math.hypot(p[0]-start[0],p[1]-start[1])>4)moved=true;
        if(!moved)return;
        const [a,b,len]=touches();drag.set(e.pointerId,p);
        const [x,y,distance]=touches();
        if(len>2&&distance>2)zoom(distance/len,a,b);
        cx-=(x-a)/s;cy-=(y-b)/s;view();refresh();
    };
    c.onpointerup=c.onpointercancel=c.onlostpointercapture=e=>{
        if(!drag.has(e.pointerId))return;
        drag.delete(e.pointerId);
        if(!moved&&e.type==='pointerup')choose(...pos(e));
        if(!drag.size)c.style.cursor='grab';
    };
    c.onpointerleave=()=>tip(0);
    c.ondblclick=e=>zoom(2,...pos(e));
    el('fit').onclick=()=>{z=1;cx=W/2;cy=H/2;refresh();};
    el('focus').onclick=focus;
    el('zin').onclick=()=>zoom(1.6);
    el('zout').onclick=()=>zoom(1/1.6);
    el('switch').onclick=el('still').onclick=toggle;
    el('north').querySelector('svg').style.transform='rotate('+plan.north+'deg)';
    window.addEventListener('resize',refresh);
    document.addEventListener('keydown',e=>{if(shown&&e.key==='Escape')toggle();});
    image.onload=()=>{show('switch');refresh();};
    image.src='frames/campus.jpg';
}
