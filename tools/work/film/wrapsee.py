from wrap import *
fresh(560,420,14); m=newborn(); R,h=lying(m,float(sys.argv[1]) if len(sys.argv)>1 else 0.,.35); print(m.parts.keys()); z=np.load('/home/claude/film/src/baby/wrap.npz'); lin=Mat('linen',.78,.95,sheen=.3); lin.bump(lin.noise(900,2),.06,.0006)
for k in '12': o=mesh('w'+k,z['V'+k],z['F'+k].tolist(),lin,sub=1); fixn(o); q=o.modifiers.new('t','SOLIDIFY'); q.thickness=.0022; q.offset=1; o.modifiers.move(1,0)
a=Actor(m,{'body':babyskin(m)},skip={'body':only(m)}); down(m,a.o['body']); a.pose(R,h); lamp('AREA',(.8,.9,-.3),7,.5,(0,.3,0)); lamp('AREA',(.2,.3,-1),2.5,.5,(0,.3,0)); eye((.75,.55,-.55),(.02,.32,-.01),42); shot('/home/claude/film/b0.png'); eye((.9,.2,.10),(.02,.32,0),42); shot('/home/claude/film/b1.png')
