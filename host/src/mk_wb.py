#!/usr/bin/env python3
# wb = ww2 + 0x22410. Builds "ww2" (ww + trace capture 0x3fc0/2/3, 0x20c0/1 + downstream EPON reset pulse 0x45/0x41), a batch PON-core register writer (derived from mk_fwm.py).
import struct,sys,hashlib
REG={n:i for i,n in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}
TEXT=0x10100
class A:
    def __init__(s): s.w=[]; s.lab={}; s.fix=[]
    def pc(s): return TEXT+4*len(s.w)
    def L(s,n): assert n not in s.lab; s.lab[n]=s.pc()
    def r(s,rs,rt,rd,sh,fn): s.w.append(REG[rs]<<21|REG[rt]<<16|REG[rd]<<11|sh<<6|fn)
    def i(s,op,rs,rt,imm): s.w.append(op<<26|REG[rs]<<21|REG[rt]<<16|(imm&0xffff))
    def nop(s): s.w.append(0)
    def addu(s,d,a,b): s.r(a,b,d,0,0x21)
    def subu(s,d,a,b): s.r(a,b,d,0,0x23)
    def and_(s,d,a,b): s.r(a,b,d,0,0x24)
    def or_(s,d,a,b): s.r(a,b,d,0,0x25)
    def sltu(s,d,a,b): s.r(a,b,d,0,0x2b)
    def move(s,d,a): s.addu(d,a,'zero')
    def sll(s,d,t,sh): s.r('zero',t,d,sh,0)
    def srl(s,d,t,sh): s.r('zero',t,d,sh,2)
    def srlv(s,d,t,sreg): s.r(sreg,t,d,0,6)
    def jr(s,a): s.r(a,'zero','zero',0,8); s.nop()
    def syscall(s): s.w.append(0xc)
    def addiu(s,t,a,imm): assert -32768<=imm<32768; s.i(9,a,t,imm)
    def sltiu(s,t,a,imm): s.i(0xb,a,t,imm)
    def slti(s,t,a,imm): s.i(0xa,a,t,imm)
    def andi(s,t,a,imm): s.i(0xc,a,t,imm)
    def ori(s,t,a,imm): s.i(0xd,a,t,imm)
    def lui(s,t,imm): s.i(0xf,'zero',t,imm)
    def lw(s,t,off,b): s.i(0x23,b,t,off)
    def sw(s,t,off,b): s.i(0x2b,b,t,off)
    def lbu(s,t,off,b): s.i(0x24,b,t,off)
    def lhu(s,t,off,b): s.i(0x25,b,t,off)
    def sb(s,t,off,b): s.i(0x28,b,t,off)
    def sh(s,t,off,b): s.i(0x29,b,t,off)
    def li(s,t,v): v&=0xffffffff; s.lui(t,v>>16); s.ori(t,t,v&0xffff)
    def la(s,t,sym,off=0): s.fix.append((len(s.w),'la',sym,off)); s.lui(t,0); s.ori(t,t,0)
    def br(s,op,a,b,lab): s.fix.append((len(s.w),'br',lab,0)); s.i(op,a,b,0); s.nop()
    def beq(s,a,b,lab): s.br(4,a,b,lab)
    def bne(s,a,b,lab): s.br(5,a,b,lab)
    def j(s,lab): s.fix.append((len(s.w),'j',lab,0)); s.w.append(2<<26); s.nop()
    def jal(s,lab): s.fix.append((len(s.w),'j',lab,0)); s.w.append(3<<26); s.nop()
    def link(s,syms):
        for k,kind,sym,off in s.fix:
            v=(s.lab[sym] if sym in s.lab else syms[sym])+off
            if kind=='la': s.w[k]|=v>>16; s.w[k+1]|=v&0xffff
            elif kind=='br':
                d=(v-(TEXT+4*k+4))>>2; assert -32768<=d<32768; s.w[k]|=d&0xffff
            else: s.w[k]|=(v>>2)&0x3ffffff
        return struct.pack('>%dI'%len(s.w),*s.w)
a=A()
def sysc(n): a.addiu('v0','zero',n); a.syscall()
# ---- entry ----
a.L('start'); a.move('s7','sp')
a.addiu('a0','zero',16); a.addiu('a1','zero',3); a.addiu('a2','zero',16); sysc(4183)
a.bne('a3','zero','fail'); a.move('s0','v0')
a.la('a1','T_ctrl'); a.addiu('a2','zero',36); a.jal('xfer')
a.addiu('a0','zero',1); a.jal('find')
a.beq('v0','zero','fail'); a.lhu('s2',0,'v0')
a.la('t0','T_read'); a.sh('s2',4,'t0'); a.la('t0','T_write'); a.sh('s2',4,'t0')
# ww ADDR VAL [ADDR VAL ...] : batch PON-core aux register writes (DEBUG_DATA_ACCESS, selector 0). Hard whitelist:
#   0x10000-0x107ff except 0x1000a (reboots the FW); 0x3f80 only 0 / 0x80000000 (never TXEN); 0x3f81 only 0x0027511x.
a.lw('s6',0,'s7'); a.addiu('s6','s6',-1); a.andi('t1','s6',1); a.bne('t1','zero','usage'); a.beq('s6','zero','usage')
a.addiu('s5','s7',8)
a.addiu('a0','zero',10); sysc(4027)
a.L('wl'); a.beq('s6','zero','done')
a.lw('a0',0,'s5'); a.jal('num'); a.move('s3','v0')
a.lw('a0',4,'s5'); a.jal('num'); a.move('s4','v0')
a.addiu('t0','zero',0x3f80); a.beq('s3','t0','c80')
a.addiu('t0','zero',0x3f81); a.beq('s3','t0','c81')
for r in (0x3fc2,0x3fc3,0x20c1): a.addiu('t0','zero',r); a.beq('s3','t0','go')
a.srl('t0','s3',11); a.li('t1',0x23800>>11); a.beq('t0','t1','go')   # 0x23800-0x23fff burst pattern memory
a.li('t0',0x22410); a.beq('s3','t0','go')                 # wb: GPON allocation FIFO
a.addiu('t0','zero',0x3fc0); a.beq('s3','t0','c80')       # trace start/stop: 0 / 0x80000000
a.addiu('t0','zero',0x20c0); a.beq('s3','t0','c20')
a.addiu('t0','zero',0x45); a.beq('s3','t0','c45')
a.addiu('t0','zero',0x41); a.beq('s3','t0','c41')
a.li('t0',0x1000a); a.beq('s3','t0','refuse')
a.li('t0',0x10000); a.sltu('t1','s3','t0'); a.bne('t1','zero','refuse')
a.li('t0',0x10900); a.sltu('t1','s3','t0'); a.beq('t1','zero','refuse')
a.j('go')
a.L('c80'); a.beq('s4','zero','go'); a.lui('t0',0x8000); a.bne('s4','t0','refuse'); a.j('go')
a.L('c81'); a.srl('t0','s4',4); a.li('t1',0x27511); a.bne('t0','t1','refuse'); a.j('go')
a.L('c20'); a.andi('t0','s4',0xf); a.beq('t0','zero','go'); a.addiu('t1','zero',3); a.beq('t0','t1','go'); a.j('refuse')
a.L('c45'); a.li('t0',0x12000); a.beq('s4','t0','go'); a.li('t0',0x12120); a.beq('s4','t0','go'); a.j('refuse')   # downstream EPON reset only, upstream EPON stays in reset
a.L('c41'); a.addiu('t0','zero',0x120); a.beq('s4','t0','go'); a.j('refuse')
a.L('go'); a.la('t0','T_write'); a.sw('s3',52,'t0'); a.sw('s4',56,'t0')
a.la('a1','T_write'); a.addiu('a2','zero',60); a.jal('xfer')
a.la('t0','BUF'); a.lhu('t1',4,'t0'); a.addiu('t2','zero',2); a.beq('t1','t2','nlerr')
a.addiu('s5','s5',8); a.addiu('s6','s6',-2); a.j('wl')
a.L('done'); a.move('a0','zero'); sysc(4001)
a.L('refuse'); a.move('a0','s3'); a.jal('puthex'); a.addiu('a0','zero',10); a.jal('putc'); a.j('usage')
# ---- rd(a0=addr,a1=count) -> v0 = ptr to values ----
a.L('rd'); a.move('fp','ra'); a.move('t8','a1')
a.la('t0','T_read'); a.lui('t1',2); a.or_('t1','t1','a1'); a.sw('t1',48,'t0'); a.sw('a0',52,'t0')
a.move('a1','t0'); a.addiu('a2','zero',56)
a.move('s1','t8')                                        # keep count (s1 is rewritten by xfer; copy to gp first)
a.move('gp','t8'); a.jal('xfer')
a.la('t0','BUF'); a.lhu('t1',4,'t0'); a.addiu('t2','zero',2); a.beq('t1','t2','nlerr')
a.addiu('a0','zero',4); a.jal('find'); a.beq('v0','zero','fail')
a.sll('t0','gp',2); a.addiu('t0','t0',8); a.sltu('t1','v1','t0'); a.bne('t1','zero','short')
a.addiu('v0','v0',8); a.jr('fp')
# ---- xfer(a1=buf,a2=len): send, then recv into BUF, s1=n ----
a.L('xfer'); a.move('a0','s0'); sysc(4004); a.bne('a3','zero','fail')
a.move('a0','s0'); a.la('a1','BUF'); a.addiu('a2','zero',4096); sysc(4003); a.bne('a3','zero','fail')
a.move('s1','v0'); a.jr('ra')
# ---- find(a0=type) -> v0 ptr / 0, v1 len ----
a.L('find'); a.addiu('t0','zero',20); a.la('t4','BUF')
a.L('f1'); a.addiu('t1','t0',4); a.sltu('t2','s1','t1'); a.bne('t2','zero','f0')
a.addu('t3','t4','t0'); a.lhu('t5',0,'t3'); a.lhu('t6',2,'t3'); a.andi('t6','t6',0x3fff)
a.sltiu('t2','t5',4); a.bne('t2','zero','f0')
a.bne('t6','a0','f2'); a.addiu('v0','t3',4); a.addiu('v1','t5',-4); a.jr('ra')
a.L('f2'); a.addiu('t5','t5',3); a.srl('t5','t5',2); a.sll('t5','t5',2); a.addu('t0','t0','t5'); a.j('f1')
a.L('f0'); a.move('v0','zero'); a.jr('ra')
# ---- num(a0=str) hex ----
a.L('num'); a.move('v0','zero'); a.lbu('t0',0,'a0'); a.addiu('t1','zero',ord('0')); a.bne('t0','t1','n1')
a.lbu('t0',1,'a0'); a.addiu('t1','zero',ord('x')); a.bne('t0','t1','n1'); a.addiu('a0','a0',2)
a.L('n1'); a.lbu('t0',0,'a0')
a.addiu('t1','t0',-48); a.sltiu('t2','t1',10); a.bne('t2','zero','n2')
a.addiu('t1','t0',-97); a.sltiu('t2','t1',6); a.beq('t2','zero','n3'); a.addiu('t1','t1',10)
a.L('n2'); a.sll('v0','v0',4); a.or_('v0','v0','t1'); a.addiu('a0','a0',1); a.j('n1')
a.L('n3'); a.jr('ra')
# ---- puthex(a0), putc(a0) ----
a.L('puthex'); a.la('t4','OUT'); a.la('t5','HEX'); a.addiu('t0','zero',28); a.move('t6','t4')
a.L('h1'); a.srlv('t1','a0','t0'); a.andi('t1','t1',15); a.addu('t1','t5','t1'); a.lbu('t1',0,'t1'); a.sb('t1',0,'t6'); a.addiu('t6','t6',1)
a.beq('t0','zero','h2'); a.addiu('t0','t0',-4); a.j('h1')
a.L('h2'); a.addiu('a0','zero',1); a.move('a1','t4'); a.addiu('a2','zero',8); sysc(4004); a.jr('ra')
a.L('putc'); a.la('t4','OUT'); a.sb('a0',0,'t4'); a.addiu('a0','zero',1); a.move('a1','t4'); a.addiu('a2','zero',1); sysc(4004); a.jr('ra')
# ---- errors ----
def die(lab,msg,code):
    a.L(lab); a.addiu('a0','zero',1); a.la('a1',msg); a.addiu('a2','zero',MSG[msg][1]); sysc(4004); a.addiu('a0','zero',code); sysc(4001)
MSGS=[('M_fail',b'ww: netlink/socket failure\n'),('M_usage',b'ww: refused or usage: ww HEXADDR HEXVAL ...\n'),('M_short',b'ww: short reply\n'),('M_nlerr',b'ww: nlerr ')]
MSG={}
# data layout
def nlmsg(typ,cmd,attrs):
    b=struct.pack('>IHHII',0,typ,1,7,0)+bytes([cmd,1,0,0])
    for t,d in attrs:
        b+=struct.pack('>HH',4+len(d),t)+d; b+=b'\0'*(-len(b)%4)
    return struct.pack('>I',len(b))+b[4:]
T_ctrl=nlmsg(16,3,[(2,b'pon_mbox\0')])
T_read=nlmsg(0,1,[(1,b'\x01'),(2,struct.pack('>H',0xe1)),(3,b'\0'),(4,struct.pack('>II',0x20001,0))])
T_write=nlmsg(0,1,[(1,b'\x00'),(2,struct.pack('>H',0xe1)),(3,b'\0'),(4,struct.pack('>III',0x00001,0,0))])
assert (len(T_ctrl),len(T_read),len(T_write))==(36,56,60),(len(T_ctrl),len(T_read),len(T_write))
data=b''; off={}
for n,b in [('T_ctrl',T_ctrl),('T_read',T_read),('T_write',T_write),('HEX',b'0123456789abcdef')]+MSGS:
    off[n]=len(data); MSG[n]=(len(data),len(b)); data+=b+b'\0'*(-len(b)%4)
die('fail','M_fail',1); die('usage','M_usage',2); die('short','M_short',3)
a.L('nlerr'); a.addiu('a0','zero',1); a.la('a1','M_nlerr'); a.addiu('a2','zero',MSG['M_nlerr'][1]); sysc(4004)
a.la('t0','BUF'); a.lw('a0',16,'t0'); a.jal('puthex'); a.addiu('a0','zero',10); a.jal('putc'); a.addiu('a0','zero',4); sysc(4001)
ntext=4*len(a.w); doff=(0x100+ntext+15)&~15; DV=0x20000+doff
syms={n:DV+o for n,o in off.items()}; syms['OUT']=DV+len(data); syms['BUF']=DV+len(data)+16
text=a.link(syms)
ref=open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../prebuilt/rr.mips','rb').read(); abi=ref[0x118:0x130]
eh=ref[:16]+struct.pack('>HHIIIIIHHHHHH',2,8,1,a.lab['start'],0x34,0,0x70001001,0x34,0x20,4,0x28,0,0)
ph =struct.pack('>8I',1,0,0x10000,0x10000,0x100+ntext,0x100+ntext,5,0x1000)
ph+=struct.pack('>8I',1,doff,DV,DV,len(data),len(data)+16+4096+16,6,0x1000)
ph+=struct.pack('>8I',0x70000003,0xb8,0x100b8,0x100b8,0x18,0x18,4,8)
ph+=struct.pack('>8I',0x6474e551,0,0,0,0,0,6,0)
img=eh+ph; img+=b'\0'*(0xb8-len(img))+abi; img+=b'\0'*(0x100-len(img))+text; img+=b'\0'*(doff-len(img))+data
open(sys.argv[1],'wb').write(img); print(len(img),'bytes, text',ntext,'md5',hashlib.md5(img).hexdigest())
