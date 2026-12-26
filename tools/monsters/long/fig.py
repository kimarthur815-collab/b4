# reads a figure out of the game's own files: places, uv, normals, bones, weights, triangles
import json,base64,numpy as np
def fig(path,name,lod=0):
    J=json.load(open(path)); B=base64.b64decode(J['data']); f=J['figs'][name]; n=f['n']; v=np.frombuffer(B,np.uint8,n*24,f['v']).reshape(n,24)
    p=v[:,0:8].copy().view(np.uint16)[:,:3]/65535.*np.array(f['sp'])+np.array(f['lo']); uv=v[:,8:12].copy().view(np.uint16)/65535.; no=v[:,12:16].copy().view(np.int8)[:,:3]/127.; bi=v[:,16:20].copy(); w=v[:,20:24]/255.
    o,c=f['l'][lod]; I=np.frombuffer(B,np.uint16,c,o).reshape(-1,3).astype(np.int32); return dict(P=p,uv=uv,N=no,b=bi,w=w,I=I,bones=f['bones'],par=f['par'],f=f)
if __name__=='__main__':
    g=fig('/home/claude/b4/m/d/girl.json','girl'); P=g['P']; print(P.min(0).round(3),P.max(0).round(3),len(g['I'])); I=g['I']
    for s in ('Left','Right'):
        k=[g['bones'].index(s+x) for x in ('Leg','Foot','ToeBase')]; W=np.zeros(len(P)); 
        for q in range(4): W+=np.where(np.isin(g['b'][:,q],k),g['w'][:,q],0)
        m=W>.5; print(s,m.sum(),P[m].min(0).round(3),P[m].max(0).round(3))
