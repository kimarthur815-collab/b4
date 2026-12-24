# the small one in the yellow raincoat: washed out and a little dirty, wet, and the two stripes that throw the light back
import boxer1; from paint import *; import pickle,json,sys
def girl(P):
    for part,p in enumerate(P):
        c,q,ao=p['col'].copy(),p['pos'],p['ao']; y=q[...,1]; L=lum(c)[...,0]; b,g,r=[c[...,k] for k in range(3)]; n1=noise(q,30,41); n2=noise(q,110,42); n3=noise(q,11,43)
        yellow=(r>b*1.75)&(g>b*1.35)&(g>r*.50)&(L>26)
        if part==0: yellow&=~((q[...,0]>.055)&(np.abs(q[...,2])<.060)&(y<.876)&(y>.765))
        grey_=(b>r*.70)&(L>70)&(L<215)&~yellow; p['grey']=grey_&(y>.18)&(y<.70)&(np.abs(q[...,2])<.20) if part==1 else np.zeros_like(yellow); p['yel']=yellow; p['n']=(n1,n2,n3)
        coat=yellow&~((part==0)&(y<.0)); s=grey(c,.80,(1.,.93,.80)); fold=ss(.35,.95,ao); s=s*(.40+.30*fold[...,None])*(.92+.24*(n1[...,None]-.5)); 
        dirt=np.clip(ss(.60,.80,n3)*.55+ss(.30,.02,y)*ss(.30,.70,n1)*.8+ss(.62,.80,n2)*.35,0,1)*coat; s=mixc(s,s*np.array([.55,.60,.62])+[9,11,12],dirt); run_=noise(q*np.array([1.,.10,1.]),120,44,2); s=mixc(s,s*np.array([.70,.76,.80]),ss(.58,.76,run_)*coat*.55)
        rough=np.where(coat,.40+.22*(n1-.5)+.30*dirt-.13*ss(.5,.7,run_),.62)
        hair=(part==0)&(L<72)&~yellow; hair=cv2.medianBlur(hair.astype(np.uint8),3)>0; skin=~yellow&~hair&(L>40); 
        if part==1: skin=skin&~p['grey']
        s=np.where(hair[...,None],grey(c,.35,(.95,.97,1.0))*.42,s); rough=np.where(hair,.38,rough); pale=grey(c,.52,(.90,.93,.95))*(.60+.10*ao[...,None]); 
        if part==0: # she has been down here for a long time
            for z in(-.026,.026): pale=mixc(pale,pale*np.array([.70,.60,.58]),ball(q,(.105,.838,z),(.05,.016,.021),.8)*.75)
            pale=mixc(pale,pale*np.array([.86,.74,.66]),ball(q,(.115,.787,0),(.05,.011,.024),.8)*.7)
        s=np.where(skin[...,None],pale,s); rough=np.where(skin,.55,rough); retro=np.zeros_like(y)
        if part==1:
            on=((np.abs(q[...,2])<.150)&((np.abs(q[...,0])<.20)))
            for y0,h in((.3175,.0125),(.6147,.0105)): retro=np.maximum(retro,(1-ss(h-.0012,h+.0008,np.abs(y-y0+.0012*np.sin(q[...,2]*31+q[...,0]*17))))*on)
            worn=1-.75*ss(.66,.80,noise(q,170,45))-.4*ss(.62,.8,n3); tape=np.array([128,130,126],np.float32)*(.58+.24*fold[...,None])*(.9+.3*(n2[...,None]-.5)); s=mixc(s,tape,retro); rough=rough*(1-retro)+.5*retro; retro=retro*np.clip(worn,.15,1)
            # the seams of the tape
            edge=sum(np.exp(-((np.abs(y-y0)-h)/.0011)**2)*on for y0,h in((.3175,.0125),(.6147,.0105))); s=mixc(s,s*.55,np.clip(edge,0,1)*.6)
        p['c2']=s; p['r2']=np.clip(rough,.12,.95); p['skin']=np.clip(skin*.46*(1-retro)+retro,0,1)
    return P
if __name__=='__main__':
    json.dump({'girl':{}},open(D+'bk/marks.json','w')); P=pickle.load(open(D+'bk/girl_bake.pkl','rb')); girl(P); out=[]
    for part,p in enumerate(P):
        p['c2']=np.clip(p['c2'],0,255); lin=(p['c2']/255.)**2.2; g=np.sqrt(lin)*255; a=np.clip(p['ao'],0,1); rgba=np.dstack([g,a*255]).clip(1,255).round().astype(np.uint8); x=p['nor']; nr=np.dstack([p['r2']*255,x[...,1]*127.5+127.5,x[...,0]*127.5+127.5,np.clip(p['skin'],0,1)*254+1]).clip(1,255).round().astype(np.uint8); cv2.imwrite(f'{D}bk/girl_{part}_c.png',rgba); cv2.imwrite(f'{D}bk/girl_{part}_n.png',nr); out.append(dict(col=p['c2']*1.5,nor=p['nor'],ao=p['ao']))
    look('girl',out,'/tmp/girl2.jpg',[((2.9,.75,.6),(0,.5,0),21,420,620),((1.0,.88,.15),(0,.84,0),14,460,620),((-2.9,.8,-.5),(0,.5,0),21,420,620),((.9,.5,1.6),(.0,.45,.0),22,360,620)])
