"""Scan ordered meshes in the active Blender view layer. Standard library, Blender and NumPy only."""
from pathlib import Path
import argparse, hashlib, json, math, sys, uuid
import numpy as np
import bpy

def bulk(coll, key, width=1, kind="i4"):
    x=np.empty((len(coll), width), dtype=kind)
    coll.foreach_get(key,x.ravel())
    return x if width!=1 else x[:,0]

def coords(m):
    x=bulk(m.vertices,'co',3,'f4')
    if not np.isfinite(x).all():raise ValueError("Non-finite position")
    return x

def hashes(*data):
    h=hashlib.sha256()
    for arr in data:
        h.update(np.asarray(arr.shape,'<i8').tobytes())
        h.update(np.ascontiguousarray(arr).tobytes())
    return h.hexdigest()

def layout(m):
    faces=bulk(m.polygons,'loop_total')
    v=bulk(m.loops,'vertex_index')
    e=bulk(m.loops,'edge_index')
    digest=hashes(np.array([len(m.vertices)],'i4'),bulk(m.edges,'vertices',2),faces,v,e)
    m.calc_loop_triangles()
    return digest,bulk(m.loop_triangles,'vertices',3),bulk(m.loop_triangles,'polygon_index')

def boundary(m,Q,cell=0.):
    """Co-located but separately indexed endpoints of exactly paired boundary edges."""
    vertex=bulk(m.loops,'vertex_index')
    edge=bulk(m.loops,'edge_index')
    sel=np.flatnonzero(np.bincount(edge)[edge]==1)
    starts=bulk(m.polygons,'loop_start')
    ends=starts+bulk(m.polygons,'loop_total')-1
    follow=np.arange(len(vertex))+1
    follow[ends]=starts
    loops=np.column_stack([sel,follow[sel]])
    qkey=np.round((Q.astype('f8')-Q.min(axis=0))/cell) if cell else Q
    _,inv=np.unique(qkey,axis=0,return_inverse=True)
    equiv=inv.ravel()
    nodes=equiv[vertex[loops]]
    loops[nodes[:,0]>nodes[:,1]]=loops[nodes[:,0]>nodes[:,1],::-1]
    loops=loops[nodes[:,0]!=nodes[:,1]]
    nodes=equiv[vertex[loops]]
    keys=nodes[:,0].astype('i8')*len(Q)+nodes[:,1]
    order=np.argsort(keys)
    unique,first,cnt=np.unique(keys[order],return_index=True,return_counts=True)
    i=first[cnt==2]
    a,b=loops[order[i]].ravel(),loops[order[i+1]].ravel()
    uv=None
    if m.uv_layers.active:
        uv=bulk(m.uv_layers.active.data,'uv',2,'f4')
    ok=vertex[a]!=vertex[b]
    a,b=a[ok],b[ok]
    pairs=np.sort(np.column_stack([vertex[a],vertex[b]]),axis=1)
    pairs,inv=np.unique(pairs,axis=0,return_inverse=True)
    split=np.zeros(len(pairs),bool)
    if uv is not None:
        np.logical_or.at(split,inv.ravel(),np.any(np.abs(uv[a]-uv[b])>1.e-6,axis=1))
    return pairs,split,dict(boundary_edges=len(sel),paired_edges=len(i),ambiguous_edges=int(cnt[cnt>2].sum()),
                           endpoint_pairs=len(pairs),split_uv_pairs=int(split.sum()),uv_layer=m.uv_layers.active.name if uv is not None else None)

def seams(Q,V,pairs,split,diag,tol):
    if not len(pairs):return None
    dist=np.linalg.norm(V[pairs[:,0]].astype('f8')-V[pairs[:,1]],axis=1)
    base=np.linalg.norm(Q[pairs[:,0]].astype('f8')-Q[pairs[:,1]],axis=1)
    extra=np.maximum(dist-base,0.)
    j=int(np.argmax(extra)); bad=extra>diag*tol
    return dict(open_pairs=int(bad.sum()),open_uv_pairs=int((bad&split).sum()),max_opening_local=float(extra[j]),
                max_opening_over_diagonal=float(extra[j]/diag),rest_gap_local=float(base[j]),posed_gap_local=float(dist[j]),pair=pairs[j].tolist(),split_uv=bool(split[j]))

def partition(obj,F,mode):
    """Highest summed rest influence per triangle. Avoid an nVertices x nBones matrix."""
    names=[a.name for a in obj.vertex_groups]
    bones=set()
    for mod in obj.modifiers:
        if mod.type=='ARMATURE' and mod.show_viewport and mod.object:
            bones.update(b.name for b in mod.object.data.bones if b.use_deform)
    if mode=="auto":mode='bones' if bones else 'all'
    keep={j for j,name in enumerate(names) if mode=='all' or (mode=='bones' and name in bones)}
    unassigned=len(names)
    if not keep:return [None],np.zeros(len(F),'i4'),mode
    weights=[[(a.group,a.weight) for a in v.groups if a.group in keep and a.weight>0] for v in obj.data.vertices]
    # Direct sparse summation. O(number of active weights) rather than O(number of groups).
    def winner(a,b,c):
        totals={}
        for j,w in weights[a]+weights[b]+weights[c]:totals[j]=totals.get(j,0.)+w
        return max(totals,key=lambda k:(totals[k],-k)) if totals else unassigned
    cls=np.fromiter((winner(*p) for p in F),count=len(F),dtype='i4')
    return names+[None],cls,mode

def batches(n):
    for start in range(0,n,65536):yield slice(start,min(n,start+65536))

def length(u):
    return np.sqrt(np.einsum('ij,ij->i',u,u))

def sides(Q,F):
    x=Q[F].astype('f8')
    return x[:,1]-x[:,0],x[:,2]-x[:,0]

def rest(Q,F,diag):
    # Rotate triangle indexing so its longest edge defines the first tangent axis.
    # B = [[|e|, dot(e,f)/|e|], [0, |e x f|/|e|]].
    basis=np.zeros((len(F),3))
    G=F.copy()
    for k in batches(len(F)):
        u,v=sides(Q,G[k]);i=np.argmax(np.stack([length(u),length(v-u),length(v)],axis=1),axis=1)
        G[k]=np.take_along_axis(G[k],(i[:,None]+np.arange(3))%3,axis=1)
        u,v=sides(Q,G[k]);l=length(u)
        basis[k]=np.column_stack([l,np.einsum('ij,ij->i',u,v)/np.maximum(l,1e-100),length(np.cross(u,v))/np.maximum(l,1e-100)])
    a,_,c=basis.T
    valid=(c>1.e-6*a)&(c>1.e-9*diag)
    if not np.any(valid):raise ValueError("No well-conditioned triangles")
    return valid,G[valid],basis[valid],.5*a[valid]*c[valid]

def strains(V,F,basis):
    # J = [posed edges] @ inv(B); use largest eigenvalue of J.T @ J
    # and area ratio for the smaller singular value, avoiding cancellation.
    lo,hi,area=np.empty((3,len(F)),dtype='f8')
    for k in batches(len(F)):
        e,f=sides(V,F[k])
        a,b,c=basis[k].T
        u=e/a[:,None]
        v=(f-b[:,None]*u)/c[:,None]
        x,y=length(u)**2,length(v)**2
        z=np.einsum('ij,ij->i',u,v)
        hi[k]=np.sqrt(.5*(x+y+np.hypot(x-y,2*z)))
        area[k]=length(np.cross(u,v))
        lo[k]=area[k]/np.maximum(hi[k],1e-100)
    return lo,hi,area

def summarize(ids,cls,groups,F,P,w,basis,lo,hi,area,args):
    compress=lo<args.low; extend=hi>args.high; flat=area<args.collapse
    bad=compress|extend|flat
    total=w.sum()
    def part(j):
        f=int(ids[j])
        return dict(tri=f,poly=int(P[f]),points=F[f].tolist(),group=groups[cls[j]],
                    s_min=float(lo[j]),s_max=float(hi[j]),area_ratio=float(area[j]),
                    rest_area_fraction=float(w[j]/total),height_over_longest_edge=float(basis[j,2]/basis[j,0]))
    def rates(mask):return dict(count=int(mask.sum()),rest_area_fraction=float(w[mask].sum()/total))
    def percentile(x,p):
        order=x.argsort()
        return float(x[order[min(len(w)-1,np.cumsum(w[order]).searchsorted(p*total))]])
    out=dict(compressed=rates(compress),extended=rates(extend),near_flat=rates(flat),flagged=rates(bad),
             worst_compression=part(lo.argmin()),worst_extension=part(hi.argmax()),smallest_area=part(area.argmin()))
    if not args.fast:
        out['area_weighted_quantiles']=dict(s_min_p01=percentile(lo,.01),s_max_p99=percentile(hi,.99))
    if args.groups!='none':
        peak=np.bincount(cls,weights=w,minlength=len(groups))
        touched=np.bincount(cls[bad],weights=w[bad],minlength=len(groups))
        by=[]
        for group in np.argsort(-touched,kind='stable'):
            if touched[group]<=0:continue
            sel=np.flatnonzero((cls==group)&bad)
            i=sel[lo[sel].argmin()];j=sel[hi[sel].argmax()]
            by.append(dict(group=groups[group],flagged_count=len(sel),fraction_of_group=float(touched[group]/peak[group]),
                           fraction_of_mesh=float(touched[group]/total),
                           min_flagged_stretch=float(lo[i]),compressed_tri=int(ids[i]),compressed_poly=int(P[ids[i]]),
                           max_flagged_stretch=float(hi[j]),extended_tri=int(ids[j]),extended_poly=int(P[ids[j]])))
        out['groups_with_flags']=by
    return out

def scan(obj,args):
    mesh=obj.data
    if not obj.visible_get() or not mesh.is_editable or obj.mode!='OBJECT':
        raise ValueError('A visible, editable mesh in Object Mode is required: '+obj.name)
    # Basis bypasses an active shape mix. Pre-existing shape animation remains live.
    Q=bulk(mesh.shape_keys.reference_key.data,'co',3,'f4') if mesh.shape_keys else coords(mesh)
    if not np.isfinite(Q).all():raise ValueError("Non-finite rest mesh")
    topo,F,polys=layout(mesh)
    diag=float(np.linalg.norm(np.ptp(Q.astype('f8'),axis=0)))
    valid,G,B,w=rest(Q,F,diag)
    ids=np.flatnonzero(valid)
    groups,cls,mode=partition(obj,F[valid],args.groups)
    pairs,uv,spec=boundary(mesh,Q,args.seam_cell*diag)
    out=dict(mesh=obj.name,basis_sha256=hashes(Q,F,polys),topology_sha256=topo,diagonal_local=diag,
             vertices=len(Q),triangles=len(F),triangles_scored=len(ids),excluded_rest_triangles=int((~valid).sum()),
             first_excluded_triangles=np.flatnonzero(~valid)[:16].tolist(),
             rest_area_scored=float(w.sum()),group_mode=mode,seam_candidates=spec,frames=[])
    # Add sequential IDs for this run only. A missing, interpolated or reordered
    # ID invalidates correspondence regardless of vertex count.
    marker='strain_'+uuid.uuid4().hex
    seq=np.arange(1,len(Q)+1,dtype='i4')
    mesh.attributes.new(marker,'INT','POINT')
    try:
        mesh.attributes[marker].data.foreach_set('value',seq)
        mesh.update()
        for t in args.frames:
            a=math.floor(t)
            bpy.context.scene.frame_set(a,subframe=t-a)
            dg=bpy.context.evaluated_depsgraph_get()
            x=obj.evaluated_get(dg)
            if not obj.visible_get() or not x.is_evaluated: raise RuntimeError(f'{obj.name} hidden or unevaluated at frame {t}')
            m=x.data
            tag=m.attributes.get(marker)
            if (not tag or tag.domain!='POINT' or tag.data_type!='INT' or
                not np.array_equal(bulk(tag.data,'value'),seq)):
                raise RuntimeError(f'Point ID mismatch at {t} on {obj.name}. Stop before topology-changing modifiers.')
            key,f,poly=layout(m)
            if key!=topo:raise RuntimeError(f'Edge or polygon connectivity/order changed at {t} on {obj.name}.')
            same=np.array_equal(f,F) and np.array_equal(poly,polys)
            if not same and not args.freeze_diagonal:
                raise RuntimeError(f'Tessellation changed at {t} on {obj.name}. Consider --freeze-diagonal.')
            V=coords(m)
            record=summarize(ids,cls,groups,F,polys,w,B,*strains(V,G,B),args)
            record.update(frame=t,ordered_ids_match=True,topology_match=True,tessellation_match=same,
                          seams=seams(Q,V,pairs,uv,diag,args.seam_gap))
            out['frames'].append(record)
            print(f"{obj.name} @{t:g}: flagged {record['flagged']['rest_area_fraction']:.3%} of reference area, {record['flagged']['count']} triangles",flush=True)
    finally:
        if mesh.attributes.get(marker):mesh.attributes.remove(mesh.attributes[marker])
        mesh.update()
    return out

def main(argv):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mesh',action='append',required=True,help="Exact mesh object name. Repeat for multiple meshes.")
    parser.add_argument('--frames',nargs='+',type=float,required=True)
    parser.add_argument('--groups',choices=['auto','bones','all','none'],default='auto')
    parser.add_argument('--low',type=float,default=.50,help='Minimum stretch flag cutoff.')
    parser.add_argument('--high',type=float,default=2.,help='Maximum stretch flag cutoff.')
    parser.add_argument('--collapse',type=float,default=.10,help='Minimum triangle area ratio flag cutoff.')
    parser.add_argument('--seam-cell',type=float,default=0.,help='Round reference coordinates for seam search only. Grid cell relative to bounding diagonal. Default exact matching.')
    parser.add_argument('--seam-gap',type=float,default=1.e-5,help='Gap as fraction of rest bounding-box diagonal.')
    parser.add_argument('--freeze-diagonal',action='store_true',help='Accept retessellation only if ordered polygons, edges and point tags match.')
    parser.add_argument('--fast',action='store_true',help='Skip per-frame weighted quantiles. Still evaluates all triangles.')
    parser.add_argument('--json',help='Output path. Must end in .json and replaces an existing report.')
    args=parser.parse_args(argv)
    if not 0<args.low<1<args.high<np.inf or not 0<args.collapse<1 or not 0<=args.seam_gap<1:
        parser.error("Invalid flag limits")
    if args.seam_cell != 0 and not 1.e-14 < args.seam_cell<.1:parser.error('Seam cell too large or small')
    if any(not -1048574<=t<=1048574 for t in args.frames):parser.error("Frame out of Blender range")
    if args.json and Path(args.json).suffix.lower()!='.json':parser.error("Expected .json output path")
    context=bpy.context
    objs=[context.view_layer.objects.get(n) for n in args.mesh]
    if any(x is None or x.type!='MESH' for x in objs):parser.error("Expected mesh object(s) in the current view layer")
    sc=context.scene
    start=(sc.frame_current,sc.frame_subframe)
    result=dict(blender=bpy.app.version_string,scene=sc.name,blend=Path(bpy.data.filepath).name,
                space='mesh local, relative to shape key basis or undeformed points',
                scope='In-plane principal stretches and triangle area. No bulk, orientation or collision test.',
                args={k:v for k,v in vars(args).items() if k!='json'},objects=[])
    try:
        for x in objs:result['objects'].append(scan(x,args))
    finally:
        sc.frame_set(start[0],subframe=start[1])
    text=json.dumps(result,indent=2,allow_nan=False,ensure_ascii=False)
    if args.json:Path(args.json).write_text(text,encoding='utf-8')
    else:print(text)
    return result

if __name__=='__main__':
    main(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['--help'])
