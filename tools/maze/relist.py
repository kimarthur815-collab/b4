# the models changed, the pictures did not: refresh the list only
import json,os
p='/home/claude/work/maze/'; J=json.load(open(p+'site/d/scene.json')); J['mo']=json.load(open(p+'models.json')); sz=lambda *a: sum(os.path.getsize(p+'site/'+f) for f in a); b=sz('d/shapes.json'); J['total']=[b+sz('x/1.json'),b+sz(*J['plain'])]; json.dump(J,open(p+'site/d/scene.json','w'),separators=(',',':')); print(J['total'],[k for k in J if k!='mo'])
