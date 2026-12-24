import ctypes as C,numpy as np,cv2,time,sys
lib=C.CDLL('./glove.so'); f=lambda a:a.ctypes.data_as(C.c_void_p)
def look(e,at=(0,.05,0),z=.62,W=520,H=620): o=np.zeros((H,W,3),np.float32); lib.look(W,H,f(np.array([*e,*at,z],np.float32)),f(o)); o=o/(1+o*.35); return (np.clip(o,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1]
t=time.time(); V=[look((.12,.16,.52)),look((-.42,.12,.28)),look((-.10,.10,-.52)),look((.45,.30,-.05))]; print(round(time.time()-t,1)); cv2.imwrite(sys.argv[1] if len(sys.argv)>1 else 'look.jpg',np.hstack(V),[1,90])
