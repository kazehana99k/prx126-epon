import sys,random
import vm; from emu import CPU
CODE,VST,PROG,BUF,BE,NXT=0x95000,0x96400,0x96440,0x96800,0x97400,0x4a880
w,lab=vm.build(CODE,VST,NXT); print('vm words',len(w))
def run(prog,aux=None,rd=None,en=1,be=BE,tmo=5000):
    mem={CODE+4*i:x for i,x in enumerate(w)}; mem.update({0x96000+4*i:0 for i in range(0x800)}); log=[]; t=[0]; aux=dict(aux or {})
    for i,x in enumerate(y&0xffffffff for s in prog for y in (list(s)+[0,0,0])[:4]): mem[PROG+4*i]=x
    for i,x in enumerate((en,PROG,BUF,be,0,0,0,tmo)): mem[VST+4*i]=x
    def r(a):
        if a==0x29: t[0]+=7; return t[0]
        v=rd(a,t[0],aux) if rd else None
        return aux.get(a,0) if v is None else v
    def wr(a,v): log.append((a,v)); aux[a]=v
    c=CPU(mem,r,wr); rr=[random.getrandbits(32) for _ in range(64)]; rr[28]=0x97f00; rr[31]=0x453c4; c.r=rr[:]
    assert c.run(CODE,{NXT},10**7)==NXT; assert c.r[13:29]==rr[13:29] and c.r[31]==rr[31]
    n=(mem[VST+8]-BUF)//4; return mem[VST],[mem[BUF+4*i] for i in range(n)],log,mem
E=(vm.END,)
print('idle',run([(1,0x10011,5),E],en=0)[2]==[])
# whitelist, exhaustive over the whole aux space that matters and random values
def allowed(a,v):
    if a==0x1000a: return False
    return a==0x22410 or (a==0x20002 and v<16) or 0x10000<=a<0x10900 or 0x3fc0<=a<0x3fc4 or a in(0x20c0,0x20c1) or (a==0x3f80 and not v&0x7fffffff) or (a==0x41 and not v&~0x7fc&0xffffffff) or (a==0x45 and v&~0x7fc&0xffffffff==0x12000)
bad=0;n=0
A=list(range(0,0x100))+list(range(0x3f00,0x4000))+list(range(0x2080,0x2100))+list(range(0xfff0,0x10a00))+list(range(0x223f0,0x22430))+list(range(0x1fff0,0x20030))+[0x20000,0x20001,0x48,0xffffffff,0x80010011]
for a in A:
    for v in (0,1,0xf,0x10,0x80000000,0xc0000000,0x40000000,0x12000,0x12120,0x76c,0x1076c,0x7fc,random.getrandbits(32)):
        e,b,l,m=run([(1,a,v),E]); n+=1; bad+= (l!=([(a,v)] if allowed(a,v) else [])) or m[VST+20]!=(0 if allowed(a,v) else 1) or e!=2
print('whitelist cases',n,'bad',bad)
e,b,l,m=run([(2,0x10404),(3,0x10404,3),E],rd=lambda a,t,x:t//2 if a==0x10404 else None); print('lr/samp',e,len(b)==7,b)
e,b,l,m=run([(6,VST+24,5),(1,0x10011,7),(4,100),(5,VST+24,PROG+16),E]); print('loop',e,len(l)==5)
e,b,l,m=run([(6,0x96000,5),E]); print('set outside scratch refused',m[0x96000]==0,m[VST+20]==1)
e,b,l,m=run([(7,0x10012,0x100,0x100),E],rd=lambda a,t,x:(0x105 if t>900 else 5) if a==0x10012 else None); print('poll',e,b)
e,b,l,m=run([(7,0x10012,0x100,0x100),E]); print('poll timeout',e,b[0]>=5000,b[1]==0)
e,b,l,m=run([(8,0x10404,4,100000),E],rd=lambda a,t,x:t//300 if a==0x10404 else None); print('chg',e,b)
e,b,l,m=run([(8,0x10404,4,3000),E]); print('chg none',e,b==[])
e,b,l,m=run([(3,0x10404,100),E],be=BUF+80); print('full',e,len(b)<=20)
e,b,l,m=run([(9,0x10012,1,1),(1,0x10011,1),(1,0x10011,2),E],aux={0x10012:0}); print('ifeq skip',l==[(0x10011,2)]); e,b,l,m=run([(9,0x10012,1,1),(1,0x10011,1),(1,0x10011,2),E],aux={0x10012:1}); print('ifeq take',l==[(0x10011,1),(0x10011,2)])
