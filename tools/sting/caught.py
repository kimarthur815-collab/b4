# what lies behind the page one sees when one has been caught: one clarinet all alone, low down. three notes in one breath, each a little lower, and at the end the breath gives out
# somebody played it: Versilian Studios Chamber Orchestra 2, Community Edition (CC0). caught.py m/d/sting.json puts it with the others there (after sting.py, which writes that file anew)
import sys; sys.path.insert(0,'/home/claude/vl'); from lib import *
CL='Woodwinds/Clarinet/susLong/DCClar_susLong_'; END=4.6
def curve(n,pts): t=np.arange(int(n*SR*1.5))/SR; return np.interp(t,[p[0] for p in pts],[p[1] for p in pts])
def blow(M,p,st,t,sec,v,e,at):  # st: half tones, a number or a curve. e: how it swells and goes. at: seconds into the recording
    x=onset(load(CL+p+'_rr1_sum.wav'),-30)[int(at*SR):]; x=x/np.sqrt((x[:int(3*SR)]**2).mean()); n=int(sec*SR); y=lp(fit(bend(x,st),n).copy(),2600)*env(n,e); m=int(.03*SR); y[:m]*=np.linspace(0,1,m)[:,None]; y[-m:]*=np.linspace(1,0,m)[:,None]; put(M,y,t,v*.1)
def caught():
    M=np.zeros((int(5*SR),2),np.float32); blow(M,'D3_v1',0,.06,1.42,.98,[(0,0),(.16,.75),(.7,1),(1.30,.95),(1.42,0)],.02); blow(M,'D3_v1',-1,1.38,.98,.96,[(0,0),(.10,1),(.86,.95),(.98,0)],1.6); blow(M,'A#2_v2',curve(2.4,[(0,0),(1.3,0),(2.3,-.35)]),2.26,2.3,.95,[(0,0),(.10,1),(.7,.92),(1.5,.5),(2.2,0)],1.2)
    # one pure tone and its own echo can cancel each other out. in this room (seed 3) they do not
    M=hall(hp(M,100),2.5,.30,3,.018); n=int(END*SR); M=fit(M,n).copy(); f=int(1.1*SR); M[-f:]*=(np.cos(np.linspace(0,np.pi,f))*.5+.5)[:,None]; return M*LOUD
LOUD=1.138  # as loud as the one that was chosen by ear
if __name__=='__main__':
    import json,base64
    x=caught(); print('caught','%.2fs'%(len(x)/SR),'peak %.2f'%np.abs(x).max(),save(x,'caught','96k',48000))
    if len(sys.argv)>1: j=json.load(open(sys.argv[1])); j['clarinet']=base64.b64encode(open('/home/claude/vl/out/caught.mp3','rb').read()).decode(); json.dump(j,open(sys.argv[1],'w'))
