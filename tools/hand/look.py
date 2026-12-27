import sys,json,pickle,numpy as np
sys.path.insert(0,'/home/claude/work/hand')
d=pickle.load(open(sys.argv[1],'rb')); from see3 import scene
for name,o in d['views'].items(): scene(d['meshes'],o['cam'],o['look'],o['up'],o['out'],fov=o['fov'],size=o['size'],spp=o.get('spp',20),lights=o.get('lights'))
