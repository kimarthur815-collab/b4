# three old pieces to choose from
from music import *
def kern(f):
    """notes of a piece: when (in quarters), which, how long, which hand"""
    A=[];t=0.; hand=None; tie={}; J=[]
    P={'c':0,'d':2,'e':4,'f':5,'g':7,'a':9,'b':11}
    sp=[]; busy=[]
    for l in open(f,encoding='latin1'):
        l=l.rstrip('\n')
        if not l or l.startswith('!'): continue
        c=l.split('\t')
        if l.startswith('**'): sp=[i for i,x in enumerate(c) if 1]; kind=[x=='**kern' for x in c]; hd=[]; k=0; 
        if l.startswith('**'):
            ks=[i for i,x in enumerate(c) if x=='**kern']; hand=[('L' if i==ks[0] else 'R') if kind[i] else None for i in range(len(c))]; busy=[0.]*len(c); continue
        if l.startswith('*'):
            nh=[];nb=[];i=0
            while i<len(c):
                if c[i]=='*^': nh+=[hand[i]]*2; nb+=[busy[i]]*2; i+=1
                elif c[i]=='*v':
                    j=i
                    while j<len(c) and c[j]=='*v' and hand[j]==hand[i]: j+=1
                    nh.append(hand[i]); nb.append(max(busy[i:j])); i=j
                elif c[i]=='*-': i+=1
                else: nh.append(hand[i]); nb.append(busy[i]); i+=1
            hand,busy=nh,nb; continue
        if l.startswith('='): continue
        now=None
        for i,x in enumerate(c):
            if hand[i] is None or x=='.': continue
            dl=None
            for n in x.split(' '):
                m=re.match(r'[^\d]*(\d+)(\.*)',n); q='q' in n
                if m: d=4./int(m[1]) if int(m[1]) else 8.; d*=2-.5**len(m[2]); dl=d
                elif dl is None: continue
                else: d=dl
                if q: continue
                busy[i]=t+d; s=re.search(r'([a-gA-G]+)([#\-n]*)',re.sub(r'[\d.]','',n))
                if 'r' in n or not s: continue
                p=s[1]; o=(3+len(p) if p[0].islower() else 4-len(p)); mi=12*(o+1)+P[p[0].lower()]+s[2].count('#')-s[2].count('-'); key_=(hand[i],mi)
                if '_' in n or ']' in n:
                    if key_ in tie: J[tie[key_]][2]+=d; 
                    if ']' in n: tie.pop(key_,None)
                    continue
                J.append([t,mi,d,hand[i]]); 
                if '[' in n: tie[key_]=len(J)-1
        nx=[b for b in busy if b>t+1e-6]; t=min(nx) if nx else t
    return J
import re
def rag(bpm=94,t0=.2,upto=20.):
    N_=kern('/home/claude/kern/mapleleaf.krn'); q=60/bpm; a=N_[0][0]; L=[]
    for t,m,d,h in N_:
        s=t0+(t-a)*q; 
        if s>upto: break
        b=(t%1); L.append((s,m,min(d,1.2)*q*(.72 if h=='L' else .95),(.50 if h=='L' else .74)*(1.08 if b<.01 else .94)))
    return L
def chopin(bpm=66,t0=.2,upto=20.):
    N_=kern('/home/claude/kern/p04.krn'); q=60/bpm; L=[]
    for t,m,d,h in N_:
        s=t0+t*q
        if s>upto: break
        L.append((s,m,d*q*1.03,(.21+.03*np.sin(t*.8)) if h=='L' else .80))
    return L
def gnoss(q=.80,t0=.2,upto=20.):
    """Satie 1890. every line 4 quarters"""
    T1=[[('g',None),(1,'C5',.5),(1.5,'Eb5',.5),(2,'D5',1),(3,'C5',1)],[(0,'B4',2,'C5'),(2,'B4',2,'C5')],[(1,'C5',.5),(1.5,'Eb5',.5),(2,'D5',1),(3,'C5',1)],[(0,'F5',2,'E5'),(2,'F5',2,'E5')],[(1,'C5',.5),(1.5,'Eb5',.5),(2,'D5',1),(3,'C5',1)],[(0,'B4',2,'C5'),(2,'G4',2,'Ab4')],[(0,'G4',1,'F4'),(1,'G4',2.5,'F4')]]
    L=[]
    for b,bar in enumerate(T1):
        o=t0+b*4*q; B,H=('F2',('Ab3','C4','F4')) if b!=6 else ('C2',('Eb3','G3','C4')); L.append((o,B,4*q*1.02,.56)); 
        for s,d in((1,2),(3,1)):
            for j,h in enumerate(H): L.append((o+s*q+j*.006,h,d*q*1.0,.27))
        for n in bar:
            if n[0]=='g': continue
            s,m,d=n[:3]; 
            if len(n)>3: L.append((o+s*q-.085,n[3],.12,.44))
            L.append((o+s*q,m,d*q*1.05,.74))
    return [l for l in L if l[0]<upto]
if __name__=='__main__':
    for n,f in(('rag',rag),('chopin',chopin),('satie',gnoss)): L=f(); print(n,len(L),L[:6]); 
