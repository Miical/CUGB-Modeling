"""Run outside Blender with NumPy, SciPy and Shapely 2. Last argument is the traffic_scan.py output.

The footprint test is a conservative triangle envelope around the six driving lanes.
It excludes markings on the asphalt. Bounding boxes include mirrors, even when
they would be above the kerb. Check doubtful cases in the render.
"""
from traffic_data import *
owners,materials=json.loads((D/'static.json').read_text())
def log(*args):print(*args,flush=True)
report={'cars':len(drivers),'active':len(set(driver)),'models':len(actors),'poses':len(frame),
 'frames':len(cams),'camera_count':len(shots),'lanes':np.bincount(lane).tolist()}
from collections import Counter
from scipy.ndimage import minimum_filter1d,maximum_filter1d
def neighbours():
    from scipy.spatial import cKDTree
    print('Counts',len(drivers),len(set(driver)),np.bincount(laneidx),np.bincount(lane),flush=True)
    print('angles',np.abs(s).max(),'dims',dim.max(axis=0),'box',hw.max(),hh.max(),wz.max(),flush=True)
    ix=np.flatnonzero(np.diff(driver)==0)
    print('frame delta',np.unique(np.diff(frame)[ix]),'dx/dy/da',*[np.max(np.abs(np.diff(k)[ix])) for k in (x,y,rot)],flush=True)
    for j in range(6):
     sel=lane==j
     print(j,x[sel].min(),x[sel].max(),y[sel].min(),y[sel].max())
    # Compare all spatial neighbours within 12m in a common frame
    centres=np.stack([x,y,frame*20.],axis=1)
    tree=cKDTree(centres)
    u,v=tree.query_pairs(12.,output_type='ndarray').T
    print('adjacent',len(u),flush=True)
    dx=np.abs(x[u]-x[v])-hw[u]-hw[v]
    dy=np.abs(y[u]-y[v])-hh[u]-hh[v]
    clear=np.maximum(dx,dy)
    sep=np.hypot(dx.clip(0),dy.clip(0))
    for t,name in [(slice(None),'all'),(np.flatnonzero(lane[u]==lane[v]),'same'),(np.flatnonzero(lane[u]!=lane[v]),'different')]:
     if isinstance(t,slice):t=np.arange(len(u))
     if not len(t):print(name,'no pairs in radius');continue
     k=t[sep[t].argmin()]
     print(name,len(t),'overlaps',sum(clear[t]<0),'min',np.min(clear[t]),'sep',sep[k],mark(u[k]),mark(v[k]),flush=True)
    # AABB swept from current to following visible frame in each lane
    dx1=np.where(np.roll(driver,-1)==driver,np.roll(x,-1)-x,0)
    dy1=np.where(np.roll(driver,-1)==driver,np.roll(y,-1)-y,0)
    swept=np.maximum(dx-np.abs(dx1[u])-np.abs(dx1[v])-.02,dy-np.abs(dy1[u])-np.abs(dy1[v])-.02)
    print('swept candidates',sum(swept<0),'min',swept.min(),flush=True)

    report.update(neighbours=len(u),swept_conflicts=int(sum(swept<0)),minimum_separation_m=float(sep.min()),
                  swept_margin_m=float(swept.min()),max_dy_m=float(abs(np.diff(y)[ix]).max()))
    assert (np.diff(frame)[ix]==1).all()
    assert (swept>0).all() and report['max_dy_m']<.55
def corridor():
    from scipy.ndimage import minimum_filter1d,maximum_filter1d
    def yidx(q):return np.floor((q+757.)*10).astype(np.int32).clip(0,15199)
    left=np.full((6,15200),np.inf);right=-left
    np.minimum.at(left,(lane,yidx(y)),x-hw);np.maximum.at(right,(lane,yidx(y)),x+hw)
    r=int(np.ceil((hh.max()+.55)*10))+1
    left=minimum_filter1d(left,2*r+1);right=maximum_filter1d(right,2*r+1)
    src=np.load(D/'tri.npz')
    p,i,m=src['p'],src['i'],src['m']
    roadid=next(j for j,o in enumerate(owners)if o[0]=='主次干道')
    road=p[i==roadid]
    road=road[(road[:,:,2].max(axis=1)-road[:,:,2].min(axis=1)<.0001)&(road[:,:,2].mean(axis=1)>.02)]
    np.save(D/'road.npy',road)
    log('road',road.shape,road[:,:,2].min(),road[:,:,2].max(),'drivers z',z.min(),z.max())
    # Multi-size dilation checks actual projected swept car AABBs against all near-level triangles.
    keep=[];depth=[];nearest=[]
    # Paint is drawn just above the road to avoid z-fighting. Do not
    # mistake the new crosswalk material for a raised kerb. Keep taller
    # geometry in the test, even if it shares the paint material.
    marking=np.array([v in ("白线","停车线","斑马线白") for v in materials])
    report['paint_limit_m_above_asphalt']=.012
    report['ignored_paint_triangles']=0
    for t in range(0,len(p),500000):
     tri=p[t:t+500000]
     surface=tri[:,:,2].max(axis=1)
     paint=marking[m[t:t+len(tri)]]&(surface<=.035)
     report['ignored_paint_triangles']+=int(paint.sum())
     cut=(surface>.0230001)&~paint&(tri[:,:,2].min(axis=1)<(wz.max()+z.max()+.05))
     l=tri[:, :,0].min(axis=1);h=tri[:,:,0].max(axis=1)
     lo=yidx(tri[:,:,1].min(axis=1));hi=yidx(tri[:,:,1].max(axis=1))
     mid=(lo+hi)//2
     span=hi-mid
     close=np.full(len(tri),np.inf)
     previous=-1
     for b in [0,2,5,10,25,55,150,480,1500,5000,15200]:
      u=np.where(cut&(span>previous)&(span<=b))[0]
      previous=b
      if not len(u):continue
      # Positive space means separated, negative means a conservative overlap candidate.
      ll=minimum_filter1d(left,2*b+1) if b else left
      rr=maximum_filter1d(right,2*b+1)if b else right
      close[u]=np.min(np.maximum(ll[:,mid[u]]-h[u],l[u]-rr[:,mid[u]]),axis=0)
     u=np.flatnonzero(close<.30)
     keep.append(t+u);depth.append(close[u])
     if t%2000000==0:log('triangles',t,'retained',sum(map(len,keep)))
    qidx=np.concatenate(keep);sep=np.concatenate(depth)
    log('retained',len(sep),'min',sep.min(initial=np.inf))
    for d in [.30,.12,.05,.00,-.10]:
     hit=qidx[sep<d]
     log(d,len(hit),Counter(owners[k][2] for k in i[hit]).most_common(12),Counter(materials[k]for k in m[hit]).most_common(10))
    log('nearest',[(owners[j][0],min(sep[i[qidx]==j])) for j in np.unique(i[qidx])][:22])
    np.savez(D/'candidate.npz',p=p[qidx],i=i[qidx],m=m[qidx],ti=qidx,sep=sep)

    report.update(corridor_triangles=len(p),road_triangles=len(road),tested_proximity=len(sep))
def kerbs():
    from scipy.ndimage import minimum_filter1d,maximum_filter1d
    # Measured broad-phase retains every potentially intersecting static triangle, including triangles spanning much of the carriageway.
    d=np.load(D/'candidate.npz');P,I,M,SEP=[d[k]for k in ('p','i','m','sep')]
    thresholds=[.12,.18,.42,.95,1.91,3.]
    out=SEP.copy(); laneid=np.full(len(P),-1); who=owners
    def yidx(q):return np.floor((q+757.)*10).astype(np.int32).clip(0,15199)
    def physical(t):
     dims=[]
     for j in range(len(actors)):
      data=np.load(D/f'car{j:02d}.npz')
      v=data['v'];f=data['t']
      # Include all three vertices of triangles reaching this height, even if one lies much higher.
      below=f[v[:,2][f].min(axis=1)<=t-.0229]
      dims.append(np.max(np.abs(v[below,:2]),axis=(0,1)))
     dims=np.array(dims)
     log('slice',t,'model dimensions upper bound',dims.max(axis=0))
     dx,dy=dims[models[driver]].T
     radius=np.abs(c)*dx+np.abs(s)*dy
     length=np.abs(s)*dx+np.abs(c)*dy
     a=np.full((6,15200),np.inf);b=-a
     np.minimum.at(a,(lane,yidx(y)),x-radius)
     np.maximum.at(b,(lane,yidx(y)),x+radius)
     r=int(np.ceil((length.max()+.55)*10))+2
     return minimum_filter1d(a,2*r+1),maximum_filter1d(b,2*r+1)
    def ranges(p):
     # Return the exact triangular horizontal extent within each 10 cm
     # band (min/max over edge intersections and vertices), with a 1 mm guard.
     yl,yh=yidx(p[:,1].min()),yidx(p[:,1].max())
     aa=np.full(yh-yl+1,np.inf);bb=-aa
     for j in (0,1,2):
      x0,y0=p[j,:2];x1,y1=p[(j+1)%3,:2]
      if y0>y1:x0,x1=x1,x0;y0,y1=y1,y0
      low=int(np.floor((y0+757.)*10));high=int(np.floor((y1+757.)*10))
      l=max(low,yl);h=min(high,yh)
      if h<l:continue
      if high==low or y1-y0<1.e-7:
       aa[l-yl]=min(aa[l-yl],x0,x1)
       bb[l-yl]=max(bb[l-yl],x0,x1)
      else:
       v=np.arange(l,h+2,dtype=float)*.1-757
       q=x0+(np.clip(v,y0,y1)-y0)*(x1-x0)/(y1-y0)
       a=slice(l-yl,h-yl+1)
       aa[a]=np.minimum(aa[a],np.minimum(q[:-1],q[1:]))
       bb[a]=np.maximum(bb[a],np.maximum(q[:-1],q[1:]))
     return yl,yh,aa-.001,bb+.001
    prior=-999
    for t in thresholds:
     hit=np.flatnonzero((P[:,:,2].max(axis=1)>prior)&(P[:,:,2].max(axis=1)<=t)&(SEP<.20))
     prior=t
     if not len(hit):continue
     lo,hi=physical(t)
     for k in hit:
      a,b,L,H=ranges(P[k])
      dist=np.maximum(lo[:,a:b+1]-H,L-hi[:,a:b+1])
      out[k]=np.min(dist);laneid[k]=np.argmin(dist)//(b-a+1)
     log('refine',t,len(hit),'min',out[hit].min(),'leq 0.05',sum(out[hit]<.05))
    for owner in ('学院路 · 灯杆与标线','城市公交','学院路 · 树池与站台','道路与铺地'):
     ids=np.flatnonzero(np.array([v[2]==owner for v in owners])[I])
     if not len(ids):continue
     k=ids[np.argmin(out[ids])]
     print('by group',owner,len(ids),'minimum',out[k],'lane',laneid[k],owners[I[k]][0],materials[M[k]],np.round(P[k].mean(axis=0),3),flush=True)
    for dist in [.10,.05,.0]:
     h=out<dist
     print('within',dist,sum(h),Counter(owners[k][2] for k in I[h]),Counter(materials[k] for k in M[h]),flush=True)
     for k in np.flatnonzero(h)[:4]:print('  ',out[k],laneid[k],owners[I[k]][0],np.round(P[k].mean(axis=0),3))
    np.savez(D/'distances.npz',dist=out,lane=laneid)

    report.update(minimum_roadside_clearance_m=float(out.min(initial=25.)))
    assert (out>0.).all()
def wheels():
    import shapely as sh
    T=np.load(D/'road.npy')
    print('triangles',len(T),'z range',T[:,:,2].min(),T[:,:,2].max(),flush=True)
    road=sh.union_all(sh.polygons(T[:,:,:2])).buffer(0)
    print('road area',road.area,'bounds',road.bounds,flush=True)
    sh.prepare(road)
    deltas=[];pt=[]
    for i in range(len(actors)):
     v=np.load(D/f'car{i:02d}.npz')['v']
     base=v[v[:,2]<.00001]
     assert len(base)==24
     for a in (-1,1):
      for b in (-1,1):
       points=base[(base[:,0]*a>0)&(base[:,1]*b>0)]
       assert len(points)==6 and np.ptp(points[:,2])<.00001
       mid=.5*(points.min(axis=0)+points.max(axis=0))
       width=.5*np.ptp(points,axis=0)
       pt.append([mid[:2]+width[:2]*t for t in ((0,0),(-1,-1),(-1,1),(1,1),(1,-1))])
       deltas.extend(points[:,2])
    def transform(g,F):
     return x[F]+g[:,0]*c[F]-g[:,1]*s[F],y[F]+g[:,0]*s[F]+g[:,1]*c[F]
    wheels=np.array(pt).reshape(len(actors),4,5,2)
    print('ground offset interval',z.min()+min(deltas)-T[:,:,2].max(),z.max()+max(deltas)-T[:,:,2].min(),flush=True)
    np.save(D/'wheels.npy',wheels)
    failed=[]
    ids_all=np.arange(len(frame));im= models[driver]
    for a in range(5):
     v=np.zeros((4,len(frame)),bool)
     for q in range(4):
      u,k=transform(wheels[im,q,a],ids_all)
      v[q]=~sh.contains_xy(road,u,k)
      if v[q].any():
       ids=ids_all[v[q]]
       print('miss corner',a,q,len(ids),'lane',np.bincount(lane[ids]),'y',k[ids].min(),k[ids].max(),'first',mark(ids[0]),flush=True)
     print('tested',a,'failed',v.sum(),flush=True)
     failed.append(v)
    bad=np.stack(failed)
    sel=np.flatnonzero(bad.any(axis=(0,1)))
    print('failed car-frames',len(sel),flush=True)
    np.save(D/'ground_miss.npy',sel)
    print('coverage',len(frame)*4,'tires',len(frame)*20,'point tests')

    report.update(tires=len(frame)*4,asphalt_checks=len(frame)*20,missed_wheels=int(bad.sum()),
                  z_range_m=[float(z.min()+min(deltas)-T[:,:,2].max()),float(z.max()+max(deltas)-T[:,:,2].min())])
    assert not bad.any() and max(map(abs,report['z_range_m']))<.0001

if __name__=='__main__':
    neighbours()
    corridor()
    kerbs()
    wheels()
    (D/'fleet.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print('TRAFFIC PASS',report)
