import re,json
s=open('/home/claude/b4/m/novel.js',encoding='utf-8').read(); L=[]
for t in re.findall(r"who:'her',say:'([^']*)'",s):
    if t not in L: L.append(t)
json.dump(L,open('her.json','w'),ensure_ascii=False,indent=0); print(len(L)); print('\n'.join(L))
