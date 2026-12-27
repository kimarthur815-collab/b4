# look.py scene out.png [quality 1|2] : renders and develops
import subprocess,sys,numpy as np,cv2,os
def render(name,W,H,ppm,cx,cy,yaw=0,pit=8,L=(.55,.75,.62),q=1):
    subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-w',f'-DSCENE="{name}.h"','main.c','-o',f'/tmp/s_{name}','-lm']); w,h=int(W*q),int(H*q); subprocess.check_call([f'/tmp/s_{name}',str(w),str(h),str(ppm*q),str(cx),str(cy),str(yaw),str(pit),*map(str,L),f'/tmp/s_{name}.raw']); return np.fromfile(f'/tmp/s_{name}.raw',np.float32).reshape(h,w,8)
