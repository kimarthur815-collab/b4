# what one hears when one of them has found out where one is. every note of it was played by somebody: Versilian Studios Chamber Orchestra 2, Community Edition (CC0). here only put together
import sys; sys.path.insert(0,'/home/claude/vl'); from lib import *
SV='Strings/Solo Violin/'; VS='Strings/Violin Section/'; VA='Strings/Viola Section/'; UR='Keys/Upright Nr1/'; UP='Keys/Upright Piano/'
g=np.random.default_rng(11)
def note(p,st=0,sec=4,at=0,db=-26):  # a recording from where the bow bites, tuned by half tones; at: seconds into it
    x=onset(load(p),db); x=x[int(at*SR):]; n=int(sec*SR); y=bend(x,st+g.normal(0,.05)) if np.isscalar(st) else bend(x,st); y=fit(y,n).copy(); m=min(n,int(.05*SR)); y[-m:]*=np.linspace(1,0,m)[:,None]; return y/ (np.sqrt((y[:int(.8*SR)]**2).mean())+1e-9)*.12
def slide(n,pts): t=np.arange(int(n*SR*1.6))/SR; return np.interp(t,[p[0] for p in pts],[p[1] for p in pts])
def fp(n,hit=.22,low=.62,top=1.25,peak=.95,end=3.0):  # hard, then suddenly soft, then growing, then gone
    return env(n,[(0,1),(hit,1),(hit+.12,low),(peak,top),(peak+.35,top*.8),(end,0)])
def desk(M,p,st,t,v,pan,e=None,sec=3.6,at=0,**k): x=note(p,st,sec,at,**k); x=x*(e(len(x)) if callable(e) else 1); put(M,x,t+max(0,g.normal(.008,.006)),v,pan)
def stab(M,t,v,ST):  # everybody at once, close to the bridge
    for (p,st,pan) in ST:
        for r in (1,2): desk(M,VS+f'Spic/VlnEns_Spic_{p}_v2_rr{r}.wav',st,t,v,pan+(-.12 if r==1 else .12),lambda n:env(n,[(0,1),(.16,.9),(.34,0)]),.5,db=-18)
def keys(M,t,v,K,sec=3):
    for i,(p,st,pan) in enumerate(K): x=onset(load(UR+p),-30)[:int(sec*SR*1.3)]; x=bend(x,st+g.normal(0,.02)); x=fit(x,int(sec*SR)).copy(); x*=env(len(x),[(0,1),(sec*.6,1),(sec,0)]); put(M,x,t+i*.004+abs(g.normal(0,.003)),v*(.9 if i%2 else 1),pan)
def done(M,wet=.34,sec=1.9,top=1.0): 
    M=hp(M,190); M=peak(M,2900,3.0,.8); M=hall(M,sec,wet,5); e=np.abs(M).max(1); k=len(M)-1; th=e.max()*.0016
    while k>0 and e[k]<th: k-=1
    M=M[:k+int(.05*SR)].copy(); f=int(.35*SR); M[-f:]*=np.linspace(1,0,f)[:,None]**1.5; M[:44]*=np.linspace(0,1,44)[:,None]; return lim(M/np.abs(M).max(),.92,1.55*top)
def s0():  # the violins shriek: a cluster in half tones at the very top, hard, and it hangs in the air and shakes
    M=np.zeros((int(4.2*SR),2),np.float32); stab(M,0,1.5,[('D5',5,-.5),('D5',4,.5),('B4',9,-.15),('B4',6,.35)])
    for p,st,pan,v in (('Trem/VlnEns_Trem_D5_v2.wav',4,-.6,.75),('Trem/VlnEns_Trem_D5_v2.wav',5,.55,.70),('Trem/VlnEns_Trem_B4_v2.wav',6,.2,.55)): desk(M,VS+p,st,0,v,pan,fp,3.4,.25+.5*g.random())
    desk(M,SV+'Trem/LLVln_trem_C6_v2_rr1.wav',0,.01,.75,-.2,fp,3.4,.3); desk(M,SV+'Trem/LLVln_trem_G5_v2_rr1.wav',4,.02,.60,.3,fp,3.4,.4)
    desk(M,SV+'Arco Vib/LLVln_ArcoVib_C7_f.wav',slide(1.2,[(0,-4),(.13,.4),(.5,.2),(1.2,-.6)]),0,.9,0,lambda n:env(n,[(0,1),(.4,.75),(1.1,0)]),1.2,.05); return done(M)
def s1():  # the piano: right at the end of the keys, a fist. the violins only hold it
    M=np.zeros((int(4.2*SR),2),np.float32); keys(M,0,.62,[('UR1_C7_f_RR1.wav',0,-.1),('UR1_C7_f_RR2.wav',1,.15),('UR1_G6_f_RR1.wav',-1,-.3),('UR1_G6_f_RR2.wav',0,.3),('UR1_C6_f_RR1.wav',1,0)],3.4); keys(M,0,.26,[('UR1_C5_f_RR1.wav',-1,-.2),('UR1_G4_f_RR1.wav',-1,.2)],2.2)
    keys(M,.19,.40,[('UR1_C7_f_RR2.wav',0,-.1),('UR1_C7_f_RR1.wav',1,.15),('UR1_G6_f_RR2.wav',-1,.1)],3.0)
    q=lambda n:env(n,[(0,0),(.25,.25),(1.0,.8),(1.6,.55),(3.2,0)])
    for p,st,pan,v in (('Trem/LLVln_trem_C6_v2_rr1.wav',1,-.4,.55),('Trem/LLVln_trem_C6_v2_rr1.wav',0,.4,.55),('Trem/LLVln_trem_G5_v2_rr1.wav',-1,0,.40)): desk(M,SV+p,st,.05,v,pan,q,3.4,.5+g.random()*2)
    return done(M,.36)
def s2():  # twice: short, and then one that slides up and will not end
    M=np.zeros((int(4.3*SR),2),np.float32); stab(M,0,1.15,[('D5',2,-.4),('D5',3,.4),('B4',4,0)]); desk(M,SV+'spic/LLVln_spic_C6_v2_rr1.wav',-1,0,.9,.1,None,.6)
    t=.235; stab(M,t,1.5,[('D5',6,-.5),('D5',7,.5),('B4',9,.1)])
    for p,a,b,pan,v in (('Trem/VlnEns_Trem_D5_v2.wav',3,7,-.55,.75),('Trem/VlnEns_Trem_D5_v2.wav',2,6,.55,.70)): desk(M,VS+p,slide(3.4,[(0,a),(.22,b),(1.6,b+.25),(3.4,b-1.2)]),t,v,pan,lambda n:fp(n,.3,.75,1.2,.8,2.9),3.3,.3+g.random())
    desk(M,SV+'Trem/LLVln_trem_C6_v2_rr1.wav',slide(3.4,[(0,-3),(.25,1),(3.4,.2)]),t,.80,0,lambda n:fp(n,.3,.8,1.2,.8,2.9),3.3,.8); return done(M)
def s3():  # one violin alone, too close, too high, and a second one that does not quite agree with it
    M=np.zeros((int(4.2*SR),2),np.float32); desk(M,SV+'spic/LLVln_spic_A5_v2_rr1.wav',2,0,1.2,-.1,None,.6); desk(M,SV+'spic/LLVln_spic_C6_v2_rr2.wav',0,0,1.2,.1,None,.6)
    a=lambda n:env(n,[(0,.7),(.05,1),(.45,.8),(1.3,.62),(2.4,.3),(3.2,0)])
    desk(M,SV+'Arco Vib/LLVln_ArcoVib_C7_f.wav',slide(3.4,[(0,-5),(.10,.7),(.22,1),(1.2,1.1),(3.4,.4)]),0,1.05,-.25,a,3.3,.02); desk(M,SV+'Arco Vib/LLVln_ArcoVib_A6_f.wav',slide(3.4,[(0,-3),(.14,2.2),(.3,3),(1.4,2.7),(3.4,2.1)]),.02,.95,.3,a,3.3,.04)
    desk(M,SV+'Trem/LLVln_trem_G5_v2_rr1.wav',5,.05,.55,0,lambda n:env(n,[(0,.2),(.7,.7),(1.3,.5),(3.0,0)]),3.2,1.0); keys(M,0,.20,[('UR1_C7_f_RR1.wav',0,0),('UR1_G6_f_RR1.wav',-1,.1)],1.6); return done(M,.36)
def s4():  # only seen, not yet run: it comes out of nothing, very high and thin
    M=np.zeros((int(3.6*SR),2),np.float32); q=lambda n:env(n,[(0,0),(.10,.5),(.55,1),(1.2,.55),(2.7,0)])
    for p,st,pan,v in (('Arco Vib/LLVln_ArcoVib_C7_p.wav',0,-.4,.7),('Arco Vib/LLVln_ArcoVib_C7_p.wav',-1,.4,.7),('Trem/LLVln_trem_C6_v2_rr1.wav',3,0,.42)): desk(M,SV+p,st,0,v,pan,q,2.8,.6)
    keys(M,.02,.10,[('UR1_C7_f_RR1.wav',-1,.2)],2.0); return done(M,.42,1.9,.62)
def no(k):  # a wrong key, with the hand taken away at once
    C=[[('UR1_C4_f_RR1.wav',0),('UR1_C4_f_RR1.wav',1),('UR1_G4_f_RR1.wav',-1)],[('UR1_C4_f_RR1.wav',2),('UR1_G3_f_RR1.wav',6),('UR1_G4_f_RR1.wav',1)],[('UR1_G4_f_RR1.wav',-3),('UR1_C4_f_RR1.wav',3),('UR1_C5_f_RR1.wav',-2)]][k]; M=np.zeros((int(.75*SR),2),np.float32)
    for i,(p,st) in enumerate(C): x=bend(onset(load(UR+p),-30)[:int(1.2*SR)],st); x=fit(x,int(.6*SR))*env(int(.6*SR),[(0,1),(.10,.85),(.20,.22),(.42,0)]); put(M,x,i*.006,.5)
    M=peak(hp(M,160),1500,4,.7); M=hall(M,.7,.18,7)[:int(.75*SR)]; M[-2000:]*=np.linspace(1,0,2000)[:,None]; return lim(M/np.abs(M).max(),.92,1.5)
if __name__=='__main__':
    import json,base64
    for k,f in enumerate((s0,s1,s2,s3,s4)): x=f(); print('sp%d'%k,'%.2fs'%(len(x)/SR),save(x,'sp%d'%k,'88k'))
    for k in range(3): x=no(k); print('no%d'%k,'%.2fs'%(len(x)/SR),save(x,'no%d'%k,'64k',44100,1))
    if len(sys.argv)>1: json.dump({k:base64.b64encode(open(f'/home/claude/vl/out/{k}.mp3','rb').read()).decode() for k in ('sp0','sp1','sp2','sp3','sp4','no0','no1','no2')},open(sys.argv[1],'w'))
