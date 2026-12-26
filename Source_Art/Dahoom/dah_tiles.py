"""Where the traced face patches sit in the head atlas (2048, y upwards): one row on top"""
import numpy as np
N=2048
TILES=dict(mouth=(4,1794,747,2034),must=(757,1794,1217,2014),brow=(1227,1794,1747,2009),gap=(1757,1794,1885,2034),lash=(1895,1794,2041,1890))
def atlas_uv(name,uv,inn=None):
    """tile coordinates 0..1 -> atlas coordinates"""
    def put(k): x0,y0,x1,y1=TILES[k]; return (np.array([x0,y0])+uv*np.array([x1-x0,y1-y0]))/N
    r=put('brow' if name[:4]=='brow' else 'lash' if name[:4]=='lash' else name)
    if name[:4]=='lash': r=np.tile(np.array([(TILES['lash'][0]+TILES['lash'][2])/2,(TILES['lash'][1]+TILES['lash'][3])/2])/N,(len(uv),1))
    return np.where(inn[:,None],put('gap'),r) if inn is not None else r
