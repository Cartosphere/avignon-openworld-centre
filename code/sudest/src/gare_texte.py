import numpy as np,triangle as tr
from shapely.geometry import Polygon
def texte(s,t,P,h,col,prof=.12):
    """lettres en relief ; P(s,z,e)->xyz, centré"""
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    pa=TextPath((0,0),t,size=1,prop=FontProperties(family='DejaVu Sans'));G=[Polygon(p) for p in pa.to_polygons() if len(p)>3];G=[g.buffer(0) for g in G];o=None
    for g in sorted(G,key=lambda g:-g.area):o=g if o is None else o.symmetric_difference(g)
    x0,y0,x1,y1=o.bounds;k=h/(y1-y0)
    for g in getattr(o,'geoms',[o]):
        g=g.simplify(.004);rs=[np.array(r.coords)[:-1] for r in[g.exterior,*g.interiors]];v=np.concatenate(rs);S=[];q=0
        for r in rs:S+=[(q+i,q+(i+1)%len(r)) for i in range(len(r))];q+=len(r)
        d=dict(vertices=v,segments=np.array(S))
        if len(rs)>1:d['holes']=np.array([Polygon(r).representative_point().coords[0] for r in rs[1:]])
        m=tr.triangulate(d,'p');q=m['vertices'];f=m['triangles'];V=np.array([P(-((a-(x0+x1)/2)*k),(b-y0)*k,prof) for a,b in q])
        s.add('trottoir',V,np.r_[f,f[:,::-1]],None,np.repeat([col],len(V),0))
