import sys
from PIL import Image
n=sys.argv[1]; k=float(sys.argv[2]); I=[Image.open(f'/home/claude/work/shots/{n}_{q}.png').convert('RGB') for q in ('first','goal','how','foes')]
w,h=I[0].size; o=Image.new('RGB',(w*2,h*2))
for j,i in enumerate(I): o.paste(i,((j%2)*w,(j//2)*h))
o.resize((int(w*2*k),int(h*2*k)),Image.LANCZOS).save(f'/home/claude/work/out/{n}.jpg',quality=88)
