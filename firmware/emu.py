# Independent-minded executor for the subset above. mem/aux are dict-like; stops at `stop` pcs.
M=0xffffffff
class CPU:
    def __init__(s,mem,rd,wr): s.r=[0]*64; s.mem=mem; s.rd=rd; s.wr=wr; s.Z=s.N=s.C=s.V=0; s.n=0
    def cond(s,c):
        Z,N,C,V=s.Z,s.N,s.C,s.V
        return {0:1,1:Z,2:not Z,3:not N,4:N,5:C,6:not C,7:V,8:not V,9:(N==V) and not Z,10:N==V,11:N!=V,12:Z or N!=V,13:not C and not Z,14:C or Z,15:not N and not Z}[c]
    def run(s,pc,stop,limit=10**9):
        r=s.r; mem=s.mem
        while pc not in stop:
            s.n+=1; assert s.n<limit,'limit'
            w=mem[pc]; nx=pc+4; o=w>>27; a=w>>21&63; b=w>>15&63; c=w>>9&63; si=w&511; si=si-512 if si&256 else si
            use=[False]
            def src(f):
                if f==62: use[0]=True; return mem[pc+4]
                if f in(61,63): return si&M
                return r[f]
            if o in(4,5):
                assert not w>>5&3
                if s.cond(w&31):
                    d=w>>7&0xfffff; d=d-(1<<20) if d>>19 else d
                    if o==5: r[31]=nx
                    nx=pc+4+4*d
                pc=nx; continue
            if o==7: assert not w>>5&3 and s.cond(w&31); pc=r[b]; continue
            if o==1:
                x=src(b)
                if w>>13&1: v=s.rd(x)
                else: assert not w>>9&0xf; ad=(x+si)&M; assert ad%4==0; v=mem[ad]
                r[a]=v&M
            elif o==2:
                x=src(b); y=src(c)
                if w>>25&1: s.wr(x,y&M)
                else: assert not w>>22&7; ad=(x+si)&M; assert ad%4==0; mem[ad]=y
            elif o==3: assert c==3 and not w&0x1ff; r[a]=(r[b]>>1|r[b]<<31)&M
            else:
                x=src(b); y=src(c); imm=b in(61,63) or c in(61,63); f=(61 in(a,b,c)) if imm else w>>8&1
                if imm or s.cond(w&31):
                    k=s.C
                    if o==8: t=x+y; v=t&M; C=t>>32; V=(~(x^y)&(x^v))>>31&1
                    elif o==10: t=x-y; v=t&M; C=int(t<0); V=((x^y)&(x^v))>>31&1
                    else: v={12:x&y,13:x|y,14:x&~y&M,15:x^y,16:(x<<(y&31))&M,17:x>>(y&31)}[o]; C,V=k,s.V
                    if a<61: r[a]=v
                    if f: s.Z=int(v==0); s.N=v>>31; s.C=C; s.V=V
            pc=nx+(4 if use[0] else 0)
        return pc
