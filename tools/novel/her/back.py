# seen from behind, when she walks ahead: the first picture turned round. where her face and her shirt were there is hair now, strand by strand, in the tones of the hair beside it
import pickle,sys,numpy as np,cv2
from PIL import Image
from her import finish,G,ss
R=np.random.default_rng(5)
def back(u,ua):
    H,W=ua.shape; o=u[:,::-1].copy(); a=ua[:,::-1].copy(); xc=W-518; Y=np.arange(H,dtype=np.float32); X=np.arange(W,dtype=np.float32)[None]
    # what has to be covered: from the parting down, between the two heavy locks
    cl=np.interp(Y,[70,110,160,240,330,430,520,640,800,1000,1230,H],[0,34,92,128,146,142,132,140,156,156,148,120]); cr=np.interp(Y,[70,110,160,240,330,430,520,640,800,1000,1230,H],[0,30,86,122,138,138,126,130,150,168,166,150])
    wide=lambda y:np.interp(y,[60,120,200,330,470,620,900,1230,H],[6,74,146,196,206,206,206,204,200])
    S=2; C=np.zeros((H*S,W*S,3),np.float32); C[:]=np.float32([.034,.031,.044]); A=np.zeros((H*S,W*S),np.float32)
    K=17; ks=np.linspace(-1,1,K)+R.uniform(-.035,.035,K); kw=R.uniform(0,6.28,(K,3)); kb=R.uniform(.55,1.25,K); N=3000; sl=R.uniform(-1.12,1.12,N); top=58
    def line(P,w,c,cover):
        T=np.int32(np.round(P*S*16)); 
        if cover:
            for i in range(len(P)-1): cv2.line(A,tuple(map(int,T[i])),tuple(map(int,T[i+1])),1.0,max(2,int(round((w+1.6)*S))),cv2.LINE_AA,4)
        for i in range(len(P)-1): cv2.line(C,tuple(map(int,T[i])),tuple(map(int,T[i+1])),tuple(float(v) for v in c[i]),max(1,int(round(w*S))),cv2.LINE_AA,4)
    y=np.concatenate([np.linspace(0,1,90)**1.2*300+top,np.linspace(top+300,H+30,60)[1:]])
    for i in range(N):
        s=float(sl[i]); k=int(np.argmin(np.abs(ks-s))); d=(s-ks[k])*(K-1)/2; q=np.clip((y-top)/(H-top),0,1); gather=.42*ss(.30,.95,q)*(R.random()<.86); sg=s+(ks[k]-s)*gather; x=xc+sg*wide(y)+(6*np.sin(y/170+kw[k,0])+2.6*np.sin(y/61+kw[k,1]))*ss(.18,.6,q)+R.uniform(-5,5)*ss(.2,1,q)*np.sin(y/R.uniform(130,300)+i)
        # most of it is nearly black. single hairs catch the light, and over the head and down the heavy locks there are bands of it
        b=R.random(); L=.030+.055*b*b+.10*(R.random()<.05); band=np.exp(-((y-(188+46*s*s+7*np.sin(s*23)))/24.0)**2)*(.44*R.random()**3)*(1-.35*abs(s)); low=np.exp(-((y-(640+150*np.sin(kw[k,2])))/170.0)**2)*np.exp(-((d+.30)/.26)**2)*.17*R.random()**1.6*kb[k]; L=np.clip(L*(1-.25*ss(.6,1,q))+band+low,.02,.60)[:,None]; tint=np.float32([.95,.95,1.10]) if L.max()<.2 else np.float32([.97,.98,1.06]); e=np.interp(y,Y,cr if s>0 else cl); inside=np.mean((np.abs(x-xc)<e+10)[y>420])>.8; line(np.stack([x,y],1),R.choice([.7,.9,1.2,1.7],p=[.35,.35,.2,.1]),L*tint,inside)
    c=cv2.resize(C,(W,H),interpolation=cv2.INTER_AREA); lum=o@np.float32([.30,.59,.11]); dark=1-ss(.16,.30,G(lum,2.0))
    # its edge runs along the strands, not across them: where there was dark hair already that stays
    cover=np.clip(cv2.resize(A,(W,H),interpolation=cv2.INTER_AREA),0,1); m=((X>xc-cl[:,None]+16)&(X<xc+cr[:,None]-16)&(Y[:,None]>84)).astype(np.float32); m=np.maximum(G(m,7),cover*(Y[:,None]>300))*ss(84,150,Y)[:,None]; near=((X>xc-cl[:,None]-46)&(X<xc+cr[:,None]+46)&(Y[:,None]>96)).astype(np.float32); m=np.maximum(m,G(near*(1-dark),2.2)*ss(96,140,Y)[:,None]*G(near,3)); m=np.clip(m,0,1)[...,None]
    o=o*(1-m)+c*m; return np.clip(o,0,1).astype(np.float32),np.maximum(a,m[...,0]*(a>.02))
if __name__=='__main__':
    (A,al,pm,mm,lm,lw,u,ua,P,N)=pickle.load(open('/home/claude/vn/her/all.pkl','rb')); L=u@np.float32([.30,.59,.11]); q=L[600:900,340:440]; print('her hair, how bright:',np.round(np.percentile(q,[5,25,50,75,95,99]),3)); o,a=back(u,ua); o=finish(o,a,1.0,.0); H=1230; im=np.dstack([o,a])[:H]; Image.fromarray((np.clip(im,0,1)*255+.5).astype(np.uint8),'RGBA').save('/home/claude/vn/out/back.webp',quality=86,alpha_quality=95,method=6)
    bg=np.float32([.36,.40,.38]); v=im[...,:3]*im[...,3:]+bg*(1-im[...,3:]); f=finish(u,ua,1.0,.0)[:H]; g=f*ua[:H,:,None]+bg*(1-ua[:H,:,None]); cv2.imwrite('/home/claude/vn/out/back_view.jpg',np.uint8(np.clip(np.hstack([g,v]),0,1)*255)[:,:,::-1],[1,90])
