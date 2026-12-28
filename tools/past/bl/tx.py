# tx.py : the pictures of the clothes, the hair and the skin half as large, or two people do not fit into the memory
import cv2,os,sys
T='/home/claude/work/hand/ara/package/assets/textures/'; X='/home/claude/cut/bl/tx/'; os.makedirs(X,exist_ok=True); n=0
for f in sorted(os.listdir(T)):
    if not f.startswith(('outfit','hair','shoes','skin_young_asian','hat','fedora')) or os.path.exists(X+f): continue
    m=cv2.imread(T+f,-1); s=max(m.shape[:2])
    if s>1024: m=cv2.resize(m,(m.shape[1]*1024//s,m.shape[0]*1024//s),interpolation=cv2.INTER_AREA)
    cv2.imwrite(X+f,m,[1,92] if f.endswith('.jpg') else []); n+=1
print(n,'pictures')
