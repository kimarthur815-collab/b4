from man import *
import time; t=time.time()
YM='macrodetails/universal-male-young-'; B={'macrodetails/asian-male-young':1,YM+'maxmuscle-averageweight':.75,YM+'averagemuscle-averageweight':.25}
m=Man(1.73,B); print('made',round(time.time()-t,1),m.V.shape,m.X0[AT['Head']],m.X0[AT['LeftHand']]); mv=Move(m,'09_03'); print('run',mv.n,mv.dt,mv.h[0],mv.h[-1]); R,h=mv.at(.5); P=m.skin_(R,m.fk(R,h)); print(P.min(0),P.max(0))
import os; print([n for n in os.listdir(TX) if 'skin' in n or 'male' in n][:40])
