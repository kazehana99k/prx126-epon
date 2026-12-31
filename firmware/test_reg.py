import sys,os,random; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[ROOT+'/firmware',ROOT+'/epon']
import reg; from reg import *; from emu import CPU; import mkdelta
CODE=0x4b000; NXT=0x4a880; W,lab=reg.build(CODE,NXT); print('words',len(W))
B,lo,n,D=mkdelta.table(sync_blocks=188); assert (lo,n)==(400,N); R=random.Random(5); M32=0xffffffff
CFG=dict(MODE=1,SHOTS=3,CLK=0x107a0,MUL=165,F0=27000,M0=0x1000,HDR=0x80000081,BLEN=90,TSOFF=77,OFFS=0,LEADMAX=6250,LEADMIN=1000,MAXAGE=6250,MAXREM=62500,MAXT=0x60000,RMASK=0x7ff,SIMLEAD=33419,SEED=7,LOGF=0)
def gate(ts,start,ln=0x700,sync=0x4b,info=0x23,op=0x88080002,fl=9,da=0x0180c200,w0=0x55fffe80):
    return [w0,da,0x0001aabb,0xccddeeff,op,ts&M32,fl<<24|(start&M32)>>8,(start&0xff)<<24|ln<<8|sync>>8,(sync&255)<<24|info<<8]+[0]*7
class Sim:
    # core timer 312.5 MHz; about CPI ticks per instruction is unknown, so it is a parameter
    def __init__(s,cfg,mpcp0=0x2000,cpi=2,stopclk=False,tick0=None):
        s.cfg=dict(CFG,**cfg); s.mem={CODE+4*i:x for i,x in enumerate(W)}; s.mem.update({0x96800+4*i:0 for i in range(0x300)}); s.fifo=[]; s.log=[]; s.aux={}; s.cpi=cpi; s.stop=stopclk
        s.t0=R.getrandbits(32) if tick0 is None else tick0; s.mp0=mpcp0; s.off=0; s.ptr=[]
        for k,v in s.cfg.items(): s.mem[RS+S[k]]=v&M32
        for i in range(28):
            for j in range(N): s.aux[AUXT+N*i+j]=D[i][j]
        for i in range(4):
            for j in range(N): s.mem[HI+4*(N*i+j)]=D[28+i][j]
        for j in range(N): s.mem[BASE+4*j]=B[lo+j]
        s.c=CPU(s.mem,s.rd,s.wr)
    def ticks(s): return s.off+s.c.n*s.cpi
    def mp(s): return (s.mp0+(0 if s.stop else s.ticks()//5))&M32
    def rd(s,a):
        if a==0x29: return (s.t0+s.ticks())&M32
        if a==0x107a0: return s.mp()
        if a==LEVEL: return len(s.fifo)
        if a==FIFO: return s.fifo.pop(0)
        if a==TPTR: return 1000+(500 if s.log and s.ticks()>s.fire else 0)
        return s.aux[a]
    def wr(s,a,v):
        s.log.append((a,v,s.mp(),s.rd(0x29))); s.fire=s.ticks()+3000
        assert PAT<=a<PAT+N or a==GRANT,hex(a)
    def go(s):
        r=[R.getrandbits(32) for _ in range(64)]; r[28]=0x97f00; r[31]=0x453c4; s.c.r=r[:]; s.mem.update({0x97f00-4*i:0 for i in range(1,30)}); k0=set(s.mem)
        s.c.run(CODE,{NXT},s.c.n+3*10**6); assert s.c.r[13:29]==r[13:29] and s.c.r[31]==r[31]; assert set(s.mem)==k0
    def __getitem__(s,k): return s.mem[RS+S[k]]
def check(s,start,ln,mul,start_field=True):
    pat=[x for x in s.log if x[0]!=GRANT]; gr=[x for x in s.log if x[0]==GRANT]; assert len(pat)==N and len(gr)==3 and s.log[-3:]==gr
    M=s['M']; ts=(M+s.cfg['TSOFF'])&M32; r=(M-start-s.cfg['OFFS'])&M32; assert 0<=r<ln-s.cfg['BLEN'],r
    assert [x[1] for x in pat]==mkdelta.words(ts,sync_blocks=188)[400:454] and [x[0] for x in pat]==list(range(PAT,PAT+N)) and s['TS']==ts
    F=(s.cfg['F0']+(((M-s.cfg['M0'])&M32)*mul>>5))&0x1ffff
    assert gr[0][1]==s.cfg['HDR'] and gr[1][1]==F<<14 and gr[2][1]==0,(hex(gr[1][1]>>14),hex(F)); return r,(M-gr[0][2])&M32
# 1 random real-mode GATEs, all kinds of clock values incl. wrap
rs=[];ld=[];pt=[]
for k in range(150):
    m=R.choice([R.getrandbits(32),0xffffff00+R.getrandbits(8),0xffff8000+R.getrandbits(15)]); s=Sim(dict(M0=(m-R.getrandbits(R.choice([8,20,31])))&M32,F0=R.randrange(1<<17),MODE=1),mpcp0=m,cpi=R.choice([1,2,4,8])); ts=(m-R.randrange(0,3000))&M32; st=(ts+33419)&M32
    s.fifo=gate(ts,st,info=0x13,sync=0x1e)+gate(ts,st); s.go(); assert s['C_1G']==1 and not s.log; s.go(); r,l=check(s,st,0x700,165); assert s['C_FIRED']==1 and s['SHOTS']==2 and s['MODE']==1; rs.append(r); ld.append(l); pt.append((s['T_PATCH']-s['T_IN'])&M32)
print('real mode 150 ok; random offsets',min(rs),max(rs),len(set(rs)),'lead at grant (16 ns)',min(ld),max(ld),'patch time',min(pt),max(pt))
# 2 simulated frame with the core timer as clock
rs=[]
for k in range(60):
    s=Sim(dict(MODE=2,CLK=0x29,MUL=32,F0=R.randrange(1<<17),M0=R.getrandbits(32),BLEN=460,TSOFF=396,LEADMAX=31250,LEADMIN=5000,MAXAGE=31250,MAXREM=312500,SIMLEAD=167095,RMASK=0x1fff,LOGF=1),cpi=R.choice([1,3,6])); f=gate(0,0,ln=8960)
    for i,x in enumerate(f): s.mem[FB+4*i]=x
    s.go(); r,l=check(s,(s['T_IN']+167095)&M32,8960,32); rs.append(r); assert s['MODE']==0 and s['P1']!=s['P0'] and s['C_TMO']==0; b=len(s.log); s.go(); assert len(s.log)==b
print('sim mode 60 ok; one shot per arm; offsets',min(rs),max(rs))
# 3 refusals: nothing may be written to GRANT
def refuse(name,ctr,frame=None,**kw):
    c={k:kw.pop(k) for k in list(kw) if k in S}; m=5000000; s=Sim(c,mpcp0=m,**kw); s.fifo=frame(m) if frame else gate(m-100,m+33319); s.go(); ok=not [x for x in s.log if x[0]==GRANT] and (ctr is None or s[ctr]==1); print('refuse',name,ok)
refuse('mode 0',None,MODE=0); refuse('mode 7',None,MODE=7); refuse('no shots left',None,SHOTS=0); refuse('old',"C_OLD",lambda m:gate(m-7000,m+26419)); refuse('future time stamp','C_OLD',lambda m:gate(m+5000,m+33419)); refuse('1G','C_1G',lambda m:gate(m-9,m+33419,info=0x13))
refuse('not a gate','C_OTHER',lambda m:gate(m-9,m+33419,op=0x88080005)); refuse('normal gate','C_OTHER',lambda m:gate(m-9,m+33419,fl=1)); refuse('unicast','C_OTHER',lambda m:gate(m-9,m+33419,da=0x02000000)); refuse('misaligned','C_OTHER',lambda m:[1]+gate(m-9,m+33419))
refuse('short window','C_RANGE',lambda m:gate(m-9,m+33419,ln=100)); refuse('too far','C_RANGE',lambda m:gate(m-9,m+99999)); refuse('already past','C_LATE',lambda m:gate(m-9,m-3)); refuse('too close','C_LATE',lambda m:gate(m-9,m-1500)); refuse('slow patch','C_LATE',lambda m:gate(m-9,m+2000),cpi=40); refuse('clock stopped','C_TMO',stopclk=True); refuse('15 words only',None,lambda m:gate(m-9,m+33419)[:15])
# 4 shot limit
s=Sim(dict(SHOTS=2),mpcp0=9000000)
for k in range(5):
    m=s.mp(); s.fifo=gate(m-50,m+33369); s.go(); s.off+=31250000
print('shot limit: fired',s['C_FIRED'],'mode',s['MODE'],'grants',sum(x[0]==GRANT for x in s.log)//3)
# 5 alignment recovery after a stray word
s=Sim({},mpcp0=9000000); m=s.mp(); s.fifo=[5,6]+gate(m-50,m+33369); [s.go() for _ in range(3)]; print('recovers after stray words',s['C_FIRED']==1,s['C_OTHER'])
# control: a broken table must be caught
s=Sim({},mpcp0=9000000); s.aux={k:v^(k==AUXT+54*3+9) for k,v in s.aux.items()}; bad=0
want=0
for k in range(40):
    s.log=[]; s.mem[RS+S['SHOTS']]=3; m=s.mp(); s.fifo=gate(m-50,m+33369); s.go()
    try: check(s,m+33369,0x700,165)
    except AssertionError: bad+=1
    want+=s['TS']>>3&1
    s.off+=R.randrange(10**6)
print('control broken table: detected',bad,'expected (time stamp bit 3 set)',want,'of 40')
