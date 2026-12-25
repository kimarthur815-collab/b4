import glb,view,numpy as np,cv2,sys
S=[]
for m in sys.argv[1:]:
    g=glb.read(f'glb/{m}_rig.glb'); V=g['V']; print(m,len(V),len(g['I']),'lo',V.min(0).round(3),'hi',V.max(0).round(3),{k:v.shape for k,v in g['im'].items()}); print(len(g['names']),g['names']); w=g['world'][:,:3,3]
    for n in('Hips','Head','HeadTop_End','LeftHand','RightHand','LeftArm','LeftFoot','LeftToeBase'): 
        if n in g['names']: print('  ',n,w[g['names'].index(n)].round(3))
    L=view.Look(V,g['I'],g['N'],g['U'],g['im']['col'],g['im'].get('nor')); c=(V.min(0)+V.max(0))/2; h=V[:,1].max()-V[:,1].min()
    for d in((1,0,0),(.7,.1,.7),(0,0,1),(-1,0,0)): e=c+np.array(d)*h*2.4; S.append(L.shot(e,c,fov=27,w=360,h=480,ao=6))
    hd=w[g['names'].index('Head')]+[0,.05*h,0]; S.append(L.shot(hd+[h*.62,0,0],hd,fov=27,w=360,h=480,ao=6))
cv2.imwrite('/tmp/look1.jpg',view.sheet(S,5),[1,88])
