import sys,random,itertools
import pair; from pair import *; from emu import CPU
M=0xffffffff; CODE,ST,RT,LOG=0x95000,0x95a00,0x95b00,0x95e00
w,lab=pair.build(CODE,ST,RT); print('code words',len(w))
regs=[(0x3f81,0x275118,0xc),(0x10020,1,1),(0x1000a,1,3),(0x10440,5,0x1f),(0x10500,0x202c3,0x80000001),(0x20011,0,7),(0x10000,2,0x10)]
bits=[(i,1<<b) for i,(a,d,m) in enumerate(regs) for b in range(32) if m>>b&1]
def run(mode,k=3,lock=None,nmax=10**6,init=None,logn=50):
    mem={0x90000+4*i:0 for i in range(0x4000)}|{CODE+4*i:x for i,x in enumerate(w)}; aux={0x41:0}; seq=[]; t=[0]; pos=[0]; st={'n':0}
    def rd(a):
        if a==0x29: t[0]+=3; return t[0]
        if a==0x10404:
            if not(lock and lock(cur) and pos[0]>40): pos[0]+=2*(random.random()<.5)
            return pos[0]%2048
        return aux.get(a,0)
    cur={}
    def wr(a,v):
        assert a in(0x3f80,0x41,0x3f81) or (0x10000<=a<0x10800 and a!=0x1000a),hex(a)
        if a==0x3f81: assert v&~0xc==0x275110,hex(v)
        if a==0x41: assert v==0x76c; return
        if a==0x3f80 and v==0: cur.clear(); pos[0]=0
        cur[a]=v
        if a==0x3f80 and v: seq.append(dict(cur))
    c=CPU(mem,rd,wr)
    I,J,L=init or {0:((0,1),)*3,1:((M,1<<31),(0,0),(0,0)),2:(bits[0],bits[0],(0,0)),3:(bits[0],bits[1],bits[1])}[mode]
    for o,v in((EN,1),(NMAX,nmax),(K,k),(DW,600),(STK,150),(NREG,len(regs)),(RI,I[0]),(MI,I[1]),(RJ,J[0]),(MJ,J[1]),(RL,L[0]),(ML,L[1]),(MODE,mode),(LP,LOG),(LE,LOG+32*logn)): mem[ST+o]=v
    for i,r in enumerate(regs):
        for j in range(3): mem[RT+12*i+4*j]=r[j]
    while mem[ST+EN]==1:
        rr=[random.getrandbits(32) for _ in range(64)]; rr[28]=0x97f00; rr[31]=0x453c4; c.r=rr[:]; assert c.run(CODE,{pair.ORIG},10**8)==pair.ORIG; assert c.r[13:29]==rr[13:29] and c.r[31]==rr[31]
    log=[[mem[LOG+32*i+4*j] for j in range(8)] for i in range((mem[ST+LP]-LOG)//32)]
    return seq,mem[ST+N],mem[ST+EN],log,mem[ST+HITS]
def want(combo):
    d={a:df for a,df,_ in regs if a not in(0x1000a,0x20011)}
    for i,m in combo:
        if regs[i][0] in d: d[regs[i][0]]^=m
    return d|{0x3f80:0x80000000}
print('bits',len(bits))
s,n,e,l,h=run(0,nmax=5); assert s==[want([])]*5 and not l,(s[0],want([])); print('defaults ok',n,e)
for m in(1,2,3):
    exp=[want(c) for c in itertools.combinations(bits,m)]; s,n,e,l,h=run(m); print('mode',m,'tests',n,'EN',e,'all combos exact:',s==exp,'false hits',h); assert s==exp and h==0
f=lambda c:c.get(0x10440)==5^4 and c.get(0x10500)==0x202c3^1
s,n,e,l,h=run(2,lock=f); print('planted pair -> hits',h,[(regs[x[0]][0],hex(x[1]),regs[x[2]][0],hex(x[3])) for x in l]); assert h==1
s,n,e,l,h=run(3,lock=f); print('planted in triples -> hits',h,'(want 9: third bit in the same register destroys the planted value)'); assert h==9
s,n,e,l,h=run(3,lock=f,logn=3); print('log full EN',e,'logged',len(l)); assert e==4 and len(l)==3
