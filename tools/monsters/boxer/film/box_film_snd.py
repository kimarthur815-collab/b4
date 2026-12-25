# what is heard: a palm on the canvas for every number, a hall that goes quiet, and at the end only he
from seek_snd import *; from box_join import times
import sys
H=lambda k:game('hall',k); V_=lambda k:game('voices',k); S_=lambda k:game('sounds',k); C_=lambda k:game('scare',k); BIG=hall_(3.0,2600,7); W=sys.argv[1:] or ['1','2','3']
crowd=H('crowd'); room=lambda sec,hi,p,env: norm(flt(np.tile(crowd,6)[:int(sec*SR)],70,hi,3)*np.interp(np.arange(int(sec*SR))/SR,*env),p)
slap=lambda r=1.: norm(flt(np.r_[rate(H('block1'),.62*r),np.zeros(2000)],40,2600),.9)
def count(t,at,g,ir,k): t.put(wet(slap(),ir,k),at,g)
if '1' in W:
    T=times('box1'); t=Tape(T['end']); t.put(room(T['end'],1500,.30,([0,.8,2.2,4.5,T['end']],[.9,1,.55,.25,.16])),0); t.put(norm(H('gasp_'),.42),.12); k=.18; n=0
    while k<1.5: f=k/1.5; t.put(wet(rate(ST[n%7],1.12+.05*rng.normal()),COR,.3+.6*f),k,.80*(1-.72*f)); k+=.21+.012*rng.normal(); n+=1
    t.put(wet(norm(S_('slam'),.7),BIG,.6),1.62,.62)
    for i,q in enumerate(('n4','n5','n6','n7')): count(t,T[q],.95,BIG,.30+.10*i)
    t.out('box1',45,6000)
if '2' in W:
    T=times('box2'); t=Tape(T['end']); t.put(wet(norm(flt(V_('slap1'),None,3500),.7),COR,.25),T['x2_wide']-.02,.85); t.put(norm(C_('rip'),.10),T['x2_wide']+.25); m=flt(V_('muffle'),380,2200); t.put(norm(np.tile(m,3)[:int((T['end']-1.4)*SR)],.16),1.4)
    for a in(T['x2_face']+.05,T['x2_face']+.42,T['x2_face']+.60): t.put(wet(norm(flt(S_('click'),900,None),.5),COR,.3),a,.55); t.put(norm(flt(rate(H('swish'),2.2),1500,None),.16),a+.01)
    for i,q in enumerate(('n4','n5','n6','n7')): count(t,T[q],.95,COR,.30)
    t.out('box2',45,6200)
if '3' in W:
    T=times('box3'); t=Tape(T['end']); t.put(norm(flt(np.tile(game('sounds','pot'),2)[:SR],None,900),.0001),0); drip=norm(flt(S_('latch'),1200,4200),.3)
    for a in(.5,2.05): t.put(wet(rate(drip,1.5),BIG,1.2),a,.35)
    b=norm(flt(V_('breath'),160,2400),.5); q0=T['n4']; ks=['n4','n5','n6','n7','n8','n9']
    for i,q in enumerate(ks): count(t,T[q],.80+.03*i,BIG,.75); t.put(wet(norm(flt(rate(H('huff%d'%(i%3)),.60),90,2600),.8),BIG,.4),T[q]+.10,.42+.05*i)
    t.put(wet(norm(flt(H('bell1'),None,4200),.8),BIG,.9),T['n10'],.80); count(t,T['n10'],1.0,BIG,.9)
    f=T['x3_face']; t.put(wet(norm(V_('bone0'),.6),COR,.3),f+.42,.75); t.put(wet(norm(V_('bone1'),.6),COR,.3),f+.60,.85); lift=f+9/16
    r=norm(rate(V_('roar'),.80),.95); t.put(r[:int((T['end']-lift+.3)*SR)],lift+.10,.95); t.put(norm(flt(rate(H('big1'),.45),30,600),.9),lift+.12,1.0); t.put(norm(flt(rate(C_('teeth'),1.0),500,None),.35),lift+.30,.6); t.out('box3',35,7000,.92)
