# a row of people in the clothes there are
from sets import *
fresh(1900,520,12); P=plaster('w',.5,.05); box('f',(-5,-.1,-12),(3,0,12),P); box('b',(-1.6,0,-12),(-1.5,4,12),P); lamp('AREA',(3,4,3),380,2.5,(0,1,0)); lamp('AREA',(3,3,-5),120,3,(0,1,0))
YM='macrodetails/universal-male-young-'; B={'macrodetails/asian-male-young':1,YM+'averagemuscle-averageweight':1}
L=[('hair_short01','shoes_shoes01'),('hair_short02','shoes_shoes02'),('hair_short03','shoes_shoes03'),('hair_short04','shoes_shoes04'),('hair_culturalibre_hair_02','shoes_shoes05'),('hair_culturalibre_hair_05','shoes_shoes06'),('outfit_male_casualsuit01','hair_short01'),('outfit_male_casualsuit03',),('outfit_male_casualsuit05',),('outfit_male_elegantsuit01','hat_fedora01'),('outfit_male_worksuit01',),('outfit_toigo_male_double-breasted_suit','hat_fedora_cocked')]
for i,w in enumerate(L):
    m=Man(1.73,B,w); mats={'body':skin(sweat=.2)}
    for n in w:
        t=m.parts[n]['tex']; k=Mat(n,.3,.7); 
        if t: im=k.image(TX+t); k.L(im.outputs[0],k.p.inputs['Base Color']); 
        if t and n.startswith('hair'): k.L(im.outputs['Alpha'],k.p.inputs['Alpha'])
        mats[n]=k
    hid=np.zeros(len(m.V),bool); 
    for n in w:
        h=m.parts[n].get('hide')
        if h is not None: hid[h if h.dtype!=np.uint8 else np.nonzero(h[:len(hid)])[0]]=True
    a=Actor(m,mats,skip={'body':hid}); R,h=m.rest(); a.pose(R,h,(about([0,1,0],.0 if i%2 else math.pi*.0),np.array([0,0,(i-5.5)*.62])))
eye((11,1.2,0),(0,.88,0),45); print(shot('/home/claude/film/see.png'))
