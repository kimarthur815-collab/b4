from sets import *
W,H_=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (640,480); fresh(W,H_,int(sys.argv[3]) if len(sys.argv)>3 else 32); t=time.time(); corridor(); 
YM='macrodetails/universal-male-young-'; B={'macrodetails/asian-male-young':1,YM+'maxmuscle-averageweight':.75,YM+'averagemuscle-averageweight':.25}
m=Man(1.73,B,('hair_short04','shoes_shoes04')); mv=Move(m,'09_03')
hair=Mat('hair',.02,.4); im=hair.image(TX+'hair_short04.png'); hair.L(im.outputs['Alpha'],hair.p.inputs['Alpha'])
a=Actor(m,{'body':skin(),'hair_short04':hair,'shoes_shoes04':leather(.05)}); R,h=mv.at(.52); a.pose(R,h,(np.eye(3),np.array([3.2,0,.1])))
eye((-.9,1.25,.35),(6.5,1.15,0),32); print('set',round(time.time()-t,1)); print('render',round(shot('/home/claude/film/g3t.png'),1))
