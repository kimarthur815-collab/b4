# puts the pieces that came over from the browser together: join_parts.py name out.glb
import glob,re,base64,os,sys,time
P={}
for f in glob.glob('/tmp/claude-tool-results/*/mcp-remote-devices-Claude_Browser__javascript_tool-*.txt'):
    if time.time()-os.path.getmtime(f)>1800: continue
    m=re.search(r'PART '+sys.argv[1]+r' (\d+) ([A-Za-z0-9+/=]+)',open(f).read())
    if m: P[int(m[1])]=base64.b64decode(m[2])
b=b''.join(P[i] for i in range(len(P))); open(sys.argv[2],'wb').write(b); print(len(P),len(b),b[:4])
