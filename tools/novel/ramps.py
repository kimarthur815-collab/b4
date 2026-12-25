# the three floors of the ramp, painted with the same brush as the street
import sys; sys.path.insert(0,'.')
import cv2,numpy as np
from paint import paint
for f in (1,2,3): paint(f'out/ramp{f}_rgb.exr','out/ramp_z.exr',f'out/ramp{f}.jpg',focus=9,lens=.5)
cv2.imwrite('out/ramps.jpg',np.hstack([cv2.resize(cv2.imread(f'out/ramp{f}.jpg'),(960,540),interpolation=cv2.INTER_AREA) for f in(1,2,3)]),[1,88])
