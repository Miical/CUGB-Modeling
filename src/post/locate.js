// Reproject the camera route into the north-up B01 orthographic image.
// With the navigator closed no secondary frame loop or map fetch is needed.
const locate=(()=>{
 const plan=/* map data */;
 const panel=by('locator'),btn=by('mapMode'),host=panel.parentNode,home=by('mapClose');
 const map=by('plane'),chart=by('altitude'),slider=by('explore'),missing=by('notMapped');
 const portrait=matchMedia('(max-width:820px)');
 const plate=new Image(),base=document.createElement('canvas');
 let active=false,load=false,invalid=false,request=false,lastID=0,first=1,path=[],cached=null,reading=1;
 let scale=1,ox=0,oy=0,low=0,range=1,marker=null;
 const startPath=[1,2,3,4].flatMap(n=>plan.tracks[n]);
 function dock(){
   if(portrait.matches)document.querySelector('section.note').before(panel);
   else host.prepend(panel);
   cached=null;
   redraw();
 }
 function set(activeNow){
   active=activeNow;panel.hidden=!active;
   btn.setAttribute('aria-pressed',String(active));host.classList.toggle('tracking',active);
   if(active){
     if(!load){plate.src='stills/B01-3210.png';load=true}
     lastID=0;update(shot||at(frame),frame);
   }
   follow();
 }
 function bounds(target){
   const w=target.clientWidth,h=target.clientHeight,d=Math.min(2,devicePixelRatio||1);
   if(!w||!h)return;
   const ctx=target.getContext('2d');
   const W=Math.round(w*d),H=Math.round(h*d);
   if(target.width!==W||target.height!==H){target.width=W;target.height=H}
   ctx.setTransform(W/w,0,0,H/h,0,0);
   return {w,h,W,H,ctx}
 }
 function face(g,w,h,W,H){
   // The lens can be outside B01 in a high shot. Keep it at its actual
   // projected point and show the boundary of the available map.
   base.width=W;base.height=H;
   const k=base.getContext('2d');
   k.setTransform(W/w,0,0,H/h,0,0);
   let x0=0,y0=0,x1=plan.width,y1=plan.height;
   if(path.length){
     const x=path.map(p=>p[0]),y=path.map(p=>p[1]);
     x0=Math.min(...x);x1=Math.max(...x);y0=Math.min(...y);y1=Math.max(...y)
   }
   const size=Math.max(path.length?200/plan.scale:0,x1-x0,y1-y0);
   const extra=path.length?Math.max(size*.165,32/plan.scale):0;
   scale=Math.min(w/(Math.max(x1-x0,path.length?150/plan.scale:0)+extra*2),
                  h/(Math.max(y1-y0,path.length?121/plan.scale:0)+extra*2));
   ox=(w-(x0+x1)*scale)/2;oy=(h-(y0+y1)*scale)/2;
   k.fillStyle='#10252c';k.fillRect(0,0,w,h);
   k.fillStyle='#35505b';
   for(let i=8;i<w;i+=11)for(let j=8;j<h;j+=11)k.fillRect(i,j,1,1);
   k.imageSmoothingEnabled=true;k.imageSmoothingQuality='high';
   k.drawImage(plate,ox,oy,plan.width*scale,plan.height*scale);
   k.fillStyle='#06192254';k.fillRect(0,0,w,h);
   if(!path.length)return;
   k.lineCap='round';k.lineJoin='round';
   k.beginPath();for(const [x,y] of path)k.lineTo(x*scale+ox,y*scale+oy);
   k.strokeStyle='#081a20cf';k.lineWidth=5.5;k.stroke();
   k.strokeStyle='#fff7e3ec';k.lineWidth=1.7;k.stroke();
   k.beginPath();k.arc(path[0][0]*scale+ox,path[0][1]*scale+oy,3,0,Math.PI*2);
   k.fillStyle='white';k.fill();k.strokeStyle='#142128';k.lineWidth=1.3;k.stroke();
   // Map key and distance remain in screen pixels while the route changes scale.
   k.shadowColor='#000';k.shadowBlur=4;k.lineJoin='round';k.textAlign='center';
   k.fillStyle='#fff4df';k.font='bold 11px sans-serif';k.fillText('北',18,17);
   k.beginPath();k.moveTo(18,20);k.lineTo(24,38);k.lineTo(18,34);k.lineTo(12,38);k.closePath();k.fill();
   const m=[10,20,25,50,100,200,500].filter(v=>v*scale/plan.scale<w*.25).pop()||10;
   const q=m*scale/plan.scale;
   k.fillStyle='#0a1e27c9';k.fillRect(8,h-35,Math.max(53,q+14),28);
   k.font='11px sans-serif';k.fillStyle='white';k.textAlign='left';k.fillText(m+' m',15,h-21);
   k.beginPath();k.moveTo(15,h-17);k.lineTo(15,h-13);k.lineTo(15+q,h-13);k.lineTo(15+q,h-17);
   k.lineWidth=1.5;k.strokeStyle='white';k.stroke();
 }
 function elevation(j){
   const bag=bounds(chart);if(!bag)return;
   const {ctx:c,w,h}=bag,x=i=>7+(w-14)*i/(path.length-1),y=i=>h-7-(h-14)*(path[i][2]-low)/range;
   c.clearRect(0,0,w,h);c.beginPath();
   for(let i=0;i<path.length;i++)c.lineTo(x(i),y(i));
   c.strokeStyle='#b6c6cd';c.lineWidth=1.2;c.stroke();
   c.lineTo(w-7,h-3);c.lineTo(7,h-3);c.closePath();c.fillStyle='#b4ccd11c';c.fill();
   c.beginPath();for(let i=0;i<=j;i++)c.lineTo(x(i),y(i));
   c.strokeStyle='#efca8a';c.lineWidth=2;c.stroke();
   c.fillStyle='#efca8a';c.fillRect(x(j)-.6,0,1.2,h);
   c.beginPath();c.arc(x(j),y(j),3.5,0,Math.PI*2);c.fill();
 }
 function draw(){
   request=false;
   if(!active||!plate.naturalWidth||invalid)return;
   const dims=bounds(map);if(!dims)return;
   const {ctx:g,w,h,W,H}=dims;
   if(cached!==lastID||base.width!==W||base.height!==H){
     face(g,w,h,W,H);cached=lastID;
   }
   g.drawImage(base,0,0,w,h);
   if(!path.length)return;
   const j=reading-first,p=path[j],u=ox+p[0]*scale,v=oy+p[1]*scale;
   marker=[reading,u,v,w,h,p[2]];
   g.save();g.lineJoin='round';g.lineCap='round';g.beginPath();
   for(let i=0;i<=j;i++)g.lineTo(ox+path[i][0]*scale,oy+path[i][1]*scale);
   g.strokeStyle='#ffd596';g.lineWidth=2;g.stroke();
   g.translate(u,v);g.rotate(p[3]*Math.PI/180);
   if(Math.abs(p[4])<89){
     g.beginPath();g.moveTo(25,0);g.lineTo(6,8);g.lineTo(10,0);g.lineTo(6,-8);g.closePath();
     g.strokeStyle='#031c25';g.lineWidth=3;g.stroke();g.fillStyle='#80fff0';g.fill();
   }
   g.beginPath();g.arc(0,0,5.5,0,Math.PI*2);g.fillStyle='#80fff0';g.fill();g.lineWidth=2.5;g.strokeStyle='#061d25';g.stroke();
   g.restore();
   elevation(j);
 }
 function redraw(){if(active&&!request){request=true;requestAnimationFrame(draw)}}
 function update(s,f){
   if(!active)return;
   const id=s.no<5?1:s.no;
   if(lastID!==id){
     lastID=id;marker=null;
     first=id===1?1:s.start;path=id===1?startPath:plan.tracks[id]||[];
     text('routeTitle',id===1?'01–04　从叶尖升起':pad(id)+'　'+s.title);
     slider.min=first;slider.max=first+Math.max(1,path.length-1);
     by('measurements').hidden=!path.length;
     missing.hidden=path.length>0&&!invalid;
     if(!path.length)missing.querySelector('b').textContent=s.title;
     if(path.length){
       const z=path.map(q=>q[2]);low=Math.min(...z);range=Math.max(6,Math.max(...z)-low);
       low=Math.max(0,low-(range-Math.max(...z)+low)*.5);
     }
   }
   reading=f;
   if(path.length){
     const p=path[f-first];
     const a=Math.abs(p[4])<.5?'平视':(p[4]>0?'仰':'俯')+Math.abs(p[4]).toFixed(1)+'°';
     text('elevation',p[2].toFixed(1)+' m　'+a);
     slider.value=f;slider.disabled=still;
     slider.setAttribute('aria-valuetext',clock(f)+'　'+p[2].toFixed(1)+' 米');
     panel.querySelector('.fine span').textContent=still?'代表帧':'沿曲线拖动';
   }
   redraw()
 }
 plate.onload=()=>{cached=null;redraw()};
 plate.onerror=()=>{invalid=true;missing.hidden=false;missing.querySelector('span').textContent='总图未能加载，请检查 stills 目录'};
 btn.onclick=()=>set(!active);home.onclick=()=>{set(false);btn.focus({preventScroll:true})};
 document.addEventListener('keydown',e=>{
   if(e.code==='KeyM'&&!e.ctrlKey&&!e.altKey&&!e.metaKey&&!e.repeat&&!e.target.matches('input,select,textarea'))set(!active)
 });
 slider.oninput=()=>{if(!still)seek(Number(slider.value),true)};
 if('ResizeObserver'in window)new ResizeObserver(redraw).observe(map);
 addEventListener('resize',redraw);portrait.addEventListener('change',dock);
 dock();
 return {update,set,get point(){return marker}};
})();
if(new URLSearchParams(location.search).get('route')==='1')locate.set(true);
