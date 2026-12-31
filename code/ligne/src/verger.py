"""outils de tracé communs, sans les jardins de la gare"""
import numpy as np,shapely
from lot import Lot
def triangles(G):
    """triangles d'un polygone quelconque"""
    import mapbox_earcut as ec
    for g in shapely.get_parts(G):
        if g.geom_type!='Polygon' or g.area<1e-4:continue
        R=[np.array(r.coords)[:-1] for r in(g.exterior,*g.interiors)];Q=np.concatenate(R)
        yield from Q[ec.triangulate_float64(Q,np.cumsum([len(r) for r in R]).astype(np.uint32)).reshape(-1,3).astype(int)]
