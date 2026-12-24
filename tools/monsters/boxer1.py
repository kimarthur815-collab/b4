import sys; sys.path.insert(0,'/home/claude/work/mon'); import glb,numpy as np
_r=glb.read
def read(p):
    g=_r(p); g['im'].setdefault('nor',np.full((8,8,3),(255,128,128),np.uint8)); g['im'].setdefault('orm',np.full((8,8,3),(0,170,255),np.uint8)); return g
glb.read=read
import make
make.CFG['boxer']=(20000,2.4,2.0); make.CFG['girl']=(16000,2.6,2.0)
if __name__=='__main__': make.bake(sys.argv[1])
