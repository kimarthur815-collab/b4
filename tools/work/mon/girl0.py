import boxer1; from paint import *; import pickle,json,paint
json.dump({'girl':{}},open(D+'bk/marks.json','w')); P=pickle.load(open(D+'bk/girl_bake.pkl','rb')); out=[]
for p in P: print({k:(v.shape if hasattr(v,'shape') else v) for k,v in p.items()}); out.append(dict(col=p['col'],nor=p['nor'],ao=p['ao']))
q=np.concatenate([p['pos'].reshape(-1,3) for p in P]); print(q.min(0),q.max(0))
look('girl',out,'/tmp/girl0.jpg',[((2.9,.75,.6),(0,.5,0),21,420,620),((1.0,.95,.15),(0,.84,0),17,460,620),((-2.9,.8,-.5),(0,.5,0),21,420,620),((.9,.5,1.6),(.0,.45,.0),22,360,620)])
