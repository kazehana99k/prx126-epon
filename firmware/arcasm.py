# Tiny ARCtangent-A4 assembler (subset). Field layout taken from arctangent_a4_dis.py and checked against the real firmware (roundtrip()).
import struct
REG={**{'r%d'%i:i for i in range(26)},'gp':26,'fp':27,'sp':28,'blink':31}
OPS=dict(add=8,adc=9,sub=10,sbc=11,and_=12,or_=13,bic=14,xor=15,asl=16,lsr=17,asr=18,ror=19)
CC=dict(al=0,eq=1,ne=2,pl=3,mi=4,lo=5,hs=6,gt=9,ge=10,lt=11,le=12,hi=13,ls=14)
class Asm:
    def __init__(s,base): s.base=base; s.w=[]; s.lab={}; s.fix=[]
    def pc(s): return s.base+4*len(s.w)
    def L(s,n): assert n not in s.lab; s.lab[n]=s.pc()
    @staticmethod
    def _src(x,flag):   # -> (field, short imm or None, limm or None)
        if isinstance(x,str): return REG[x],None,None
        if -256<=x<256: return (61 if flag else 63),x&511,None
        return 62,None,x&0xffffffff
    def alu(s,op,a,b,c,f=False,cc='al'):
        fb,ib,lb=s._src(b,f); fc,ic,lc=s._src(c,f); assert ib is None or ic is None or ib==ic; assert lb is None or lc is None or lb==lc
        short=ib is not None or ic is not None
        if short: assert cc=='al','short imm cannot be conditional'
        a_=63 if a is None else REG[a]
        if a is None and short: a_=61 if f and (fb==61 or fc==61) else 63
        low=(ib if ib is not None else ic) if short else ((0x100 if f else 0)|CC[cc])
        s.w.append(OPS[op]<<27|a_<<21|fb<<15|fc<<9|low)
        l=lb if lb is not None else lc
        if l is not None: s.w.append(l)
    def mov(s,a,b,cc='al'):
        s.alu('and_',a,b,b,False,cc)
    def cmp(s,b,c):
        fb,ib,lb=s._src(b,True); fc,ic,lc=s._src(c,True); short=ib is not None or ic is not None
        s.w.append(10<<27|63<<21|fb<<15|fc<<9|((ib if ib is not None else ic) if short else 0x100))
        l=lb if lb is not None else lc
        if l is not None: s.w.append(l)
    def ror1(s,a,b): s.w.append(3<<27|REG[a]<<21|REG[b]<<15|3<<9)
    def ld(s,a,b,off=0): assert -256<=off<256; s.w.append(1<<27|REG[a]<<21|REG[b]<<15|(off&511))
    def st(s,c,b,off=0):
        assert -256<=off<256; s.w.append(2<<27|REG[b]<<15|REG[c]<<9|(off&511))
    def lr(s,a,b):
        if isinstance(b,str): s.w.append(1<<27|REG[a]<<21|REG[b]<<15|0x2000)
        else: s.w+= [1<<27|REG[a]<<21|62<<15|0x2000,b]
    def sr(s,c,b):
        fb,_,lb=(REG[b],None,None) if isinstance(b,str) else (62,None,b)
        if isinstance(c,str): s.w.append(2<<27|1<<25|fb<<15|REG[c]<<9)
        else: assert 0<=c<256 and lb is not None; s.w.append(2<<27|1<<25|fb<<15|63<<9|c)
        if lb is not None: s.w.append(lb)
    def b(s,lab,cc='al',link=False): s.fix.append((len(s.w),lab)); s.w.append((5 if link else 4)<<27|CC[cc])
    def bl(s,lab): s.b(lab,link=True)
    def ret(s): s.w.append(7<<27|31<<15)
    def link(s,ext={}):
        for k,lab in s.fix:
            t=lab if isinstance(lab,int) else s.lab.get(lab,ext.get(lab)); d=(t-(s.base+4*k)-4)>>2; assert -(1<<19)<=d<(1<<19)
            s.w[k]|=(d&0xfffff)<<7
        return s.w
