import json,base64,numpy as np,sys
R='/home/claude/b4/m/d/'; J=json.load(open(R+'scene.json')); s=open(R+'shapes.json').read(); B=base64.b64decode(json.loads(s)); MO={m['name']:m for m in J['mo']}
def get(n):
    m=MO[n]; N=m['n']; p=np.frombuffer(B,np.uint16,N*4,m['p']).reshape(-1,4); uv=np.frombuffer(B,np.uint16,N*2,m['uv']).reshape(-1,2)/65535; n8=np.frombuffer(B,np.int8,N*4,m['n8']).reshape(-1,4)/127; u8=np.frombuffer(B,np.uint8,N*8,m['u8']).reshape(-1,8); P=np.array(m['lo'])+p[:,:3]/65535*np.array(m['sp']); L=[np.frombuffer(B,np.uint16,c,o).reshape(-1,3) for o,c in m['l']]; return P,uv,n8,u8,L
if __name__=='__main__':
    for n in sys.argv[1:]:
        P,uv,n8,u8,L=get(n); print('==',n,len(P),[len(l) for l in L]); 
        for i in range(0,len(P),4 if len(P)<400 else 1)[:60]: print(np.round(P[i:i+4],3).tolist(),np.round(n8[i],2).tolist(),((u8[i,:3]/255.)**2).round(3).tolist(),u8[i,3:].tolist(),np.round(uv[i],3).tolist())
