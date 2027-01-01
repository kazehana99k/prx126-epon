# Emulator tests for onu.py with a small OLT model and a model of the hardware queues. python3 test_onu.py [SEED N | mut START STEP]
import os,sys,random,struct; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]
import zlib,onu; from onu import *; from emu import CPU
class mkonu:      # MAC control frames for the tests; the address is made up
    TEST_MAC=bytes.fromhex('020000000001')
    @staticmethod
    def frame(op,ts,body,mac): f=bytes.fromhex('0180c2000001')+mac+struct.pack('>HHI',0x8808,op,ts)+body; f+=bytes(60-len(f)); return f+struct.pack('<I',zlib.crc32(f))
M32=0xffffffff; MAC=mkonu.TEST_MAC; CODE=0x4a880; NXT=0x4fb14; W,_=onu.build(CODE,NXT)
CFG=dict(MODE=1,SHOTS=1000,CLK=0x107a0,HDR=0x82000000,LNK=0x10000,GIDM=3,BLEN=90,TSOFF=0,OFFS=0,LEADMIN=1000,MAXAGE=20000,MAXREM=62500,MAXT=0x60000,RMASK=0x7ff,SEED=7,
 MACH=int.from_bytes(MAC[:4],'big'),MACL=int.from_bytes(MAC[4:],'big'),SYNC=0x4b,LASER=32,GTMO=31250000)
def w16(b): b=b+bytes(64-len(b)); return list(struct.unpack('>16I',b))
def f64(b): return b+bytes(4)      # as queued: 60 octets of content and four that the hardware replaces by the FCS
REQ0=mkonu.frame(4,0,struct.pack('>BBHBB',1,16,0x22,32,32),MAC)[:60]; ACK0=mkonu.frame(6,0,b'',MAC)[:60]
def rep0(q=((0,)*4,(0,)*4)): return mkonu.frame(3,0,bytes([len(q)])+b''.join(b'\x0f'+struct.pack('>4H',*x) for x in q),MAC)[:60]
def stamp(f,ts): return f[:16]+struct.pack('>I',ts&M32)+f[20:]
def fr(llid,da,op,ts,body,bc=False):
    b=da+bytes.fromhex('0001aabbccdd')+struct.pack('>HHI',0x8808,op,ts&M32)+body; b+=bytes(60-len(b)); return [0x55<<24|(llid|(0x8000 if bc else 0))<<8|0x80]+list(struct.unpack('>15I',b))
MC=bytes.fromhex('0180c2000001')
def disc(ts,st,ln=0x700,sync=0x4b,info=0x23,fl=9,llid=0x7ffe,da=MC): return fr(llid,da,2,ts,struct.pack('>BIHHH',fl,st&M32,ln,sync,info),True)
def gate(ts,st,ln=100,llid=0x123,n=1,fl=None): return fr(llid,MC,2,ts,struct.pack('>BIH',n if fl is None else fl,st&M32,ln) if n else b'\0')
def reg(ts,llid=0x123,fl=3,sync=0x4b,on=32,off=32,da=MAC,hdr=0x7ffe): return fr(hdr,da,5,ts,struct.pack('>HBHBBB',llid,fl,sync,16,on,off),True)
PAR=[0,1]      # tap 0x2000: parity of the low words, and +1 / -1 = where the high word is
def IDLE(k): return 0x07070707 if TAP==0x4000 else 0x79 if k%2==PAR[0] else 0
class Sim:
    def __init__(s,R,mpcp0=9000000,cpi=2,code=None,**cfg):
        s.R=R; s.cfg=dict(CFG,**cfg); s.mem={CODE+4*i:x for i,x in enumerate(code or W)}; s.mem.update({a:0 for a in range(REQF,WEND,4)}); s.pin=None; s.aux={}; s.ring=None; s.alloc=[]; s.lock=0x3f; s.fifo=[]; s.cpi=cpi; s.t0=R.getrandbits(32); s.mp0=mpcp0; s.off=0
        s.mq=[]; s.gq=[]; s.hi=None; s.link={}; s.estat=0; s.log=[]; s.clr=[]; s.rep=rep0()
        for k,v in s.cfg.items(): s.mem[RS+S[k]]=v&M32
        s.put(REQF,w16(REQ0)); s.put(ACKF,w16(ACK0)); s.put(REPF,w16(s.rep)); s.c=CPU(s.mem,s.rd,s.wr)
    def put(s,b,v): s.mem.update({b+4*i:x for i,x in enumerate(v)})
    def ticks(s): return s.off+s.c.n*s.cpi
    def mp(s): return (s.mp0+s.ticks()//5)&M32
    def due(s): return any(((s.mp()-((g[0]&0xffff)<<16|g[1]&0xffff))&M32)<1<<31 for g in zip(*[iter(s.gq)]*4))
    def rd(s,a):
        if a==TIMER: return (s.t0+s.ticks())&M32
        if a==0x107a0: return s.mp()
        if a==LEVEL: return len(s.fifo)
        if a==FIFO: return s.fifo.pop(0)
        if a==ALEV: return 0x5a00|len(s.alloc)
        if a==ALOC: return s.alloc.pop(0)
        if s.ring is not None and a==TPTR: return s.ticks()&0xffffff
        if s.ring is not None and TBUF<=a<TBUF+8192:
            w=s.ticks(); k=w-((w-(a-TBUF))&8191); return s.ring.get(k,IDLE(k))      # last word written to this place
        if a==TPTR: return 1000+(500 if s.due() else 0)
        if a==ESTAT: return s.estat
        if a==MQFREE: return max(0,128-len(s.mq))<<16|0xfe00a5a5
        if a==GQFREE: return max(0,256-len(s.gq))<<16|0xfe005a5a
        if a==LOCK: return s.lock
        if a==0x3f81 and s.pin: return 0x00265108 if (s.mp()-s.pin[0])&M32<s.pin[1] else 0x00275108      # burst-enable pad: low while the burst is on
        raise AssertionError('read %x'%a)
    def wr(s,a,v):
        if a==ECLR: s.estat&=~v; s.clr.append(v); return
        s.log.append((a,v,s.mp()))
        if a==MQH: assert s.hi is None; s.hi=v
        elif a==MQL: assert s.hi is not None and len(s.mq)<128,'control frame queue overflow'; s.mq.append((s.hi,v)); s.hi=None
        elif a==GQ: assert len(s.gq)<256; s.gq.append(v)
        elif a in (LINK,LINK+1): s.link[a-LINK]=v
        elif 0x10600<=a<0x10c00: s.aux[a]=v
        else: raise AssertionError('write %x'%a)
    def go(s,f=None):
        if f: s.fifo+=f
        s.log=[]; s.clr=[]; R=s.R; r=[R.getrandbits(32) for _ in range(64)]; r[28]=0x97f00; r[31]=0x453c4; s.c.r=r[:]; [s.mem.pop(0x97f00-4*i,None) for i in range(1,30)]; s.mem.update({0x97f00-4*i:0 for i in range(1,19)});   # only the 18 words of the stack frame exist
        k0=len(s.mem); tab={a:s.mem[a] for a in list(range(REQF,ACKF,4))+list(range(REPF,FB,4))}
        s.c.run(CODE,{NXT},s.c.n+4*10**6); assert s.c.r[13:29]==r[13:29] and s.c.r[31]==r[31] and len(s.mem)==k0 and s.hi is None; assert all(s.mem[a]==v for a,v in tab.items() if not RING<=a<RING+64*NRING and not LLOG<=a<MISC+16 and not SCN<=a<CAP+128*NCAP),'host buffers changed'
        return s
    def adv(s,t): s.off+=5*t
    def host_report(s,q): s.rep=rep0(q); s.put(REPF,w16(s.rep))
    def host_data(s,l,b,kind,need=None): assert s['DATRDY']==0 or s['DATRDY']!=s['LLID']; s.put(DATF,list(struct.unpack('>%dI'%((len(b)+3)//4),b+bytes(-len(b)%4)))+[0]); s['DLEN']=len(b); s['DNEED']=need if need is not None else 90+len(b)//2; s['DKIND']=kind; s['DATRDY']=l
    def drain(s): s.mq=[]; s.gq=[]
    def __getitem__(s,k): return s.mem[RS+S[k]]
    def __setitem__(s,k,v): s.mem[RS+S[k]]=v&M32
def sdus(s):   # decode what was written to the control frame queue in this call: [(gid, link index, octets)]
    e=[(a,v) for a,v,_ in s.log if a in (MQH,MQL)]; assert len(e)%2==0 and all(e[i][0]==MQH and e[i+1][0]==MQL for i in range(0,len(e),2)); e=[(e[i][1],e[i+1][1]) for i in range(0,len(e),2)]; out=[]
    while e:
        hi,lo=e.pop(0); n=hi>>18; assert lo&0xfffeffff==MAGIC and hi&0x3cfff==0 and 64<=n<=1008,(hex(hi),hex(lo)); k=(n+7)//8; assert len(e)>=k; b=b''.join(struct.pack('>II',*x) for x in e[:k]); del e[:k]; out.append((hi>>12&3,lo>>16,b[:n]))
    return out
def fired(s,kind,start,ln,llid=0,data=None,dk=0,need=None):
    gr=[x for x in s.log if x[0]==GQ]; ix=0 if kind=='req' else 1; assert len(gr)==4 and s.log[-4:]==gr and s.log[0][0]==LINK+ix and len([x for x in s.log if x[0] in (LINK,LINK+1)])==1,(kind,[hex(x[0]) for x in s.log][:6])
    M=s['M']; ts=(M+s.cfg['TSOFF'])&M32; r=(M-s.cfg['OFFS']-start)&M32; assert (r<=ln-s.cfg['BLEN'] if kind=='req' else r==0),r
    gid=gr[0][1]>>16&3; assert [x[1] for x in gr]==[s.cfg['HDR']|dk&0x78fc0000|gid<<16|M>>16,ix<<16|M&0xffff,0,0],[hex(x[1]) for x in gr]; assert s['GID']==(gid+1)&s.cfg['GIDM'] and s.gidseen in (None,gid),'grant id sequence'; s.gidseen=s['GID']
    lead=(M-gr[0][2])&M32; assert 200<=lead<=s.cfg['MAXREM'],lead; assert s.link[ix]==s.cfg['LNK']|(0x7ffe if kind=='req' else llid),hex(s.link[ix])
    f=sdus(s); assert all(g==gid and i==ix for g,i,_ in f)
    want={'req':lambda:[f64(stamp(REQ0,ts))],'ack':lambda:[f64(stamp(mkonu.frame(6,0,struct.pack('>BHH',1,llid,s.cfg['SYNC']),MAC)[:60],ts))],'rep':lambda:[f64(stamp(s.rep,ts))],
          'data':lambda:[stamp(data,ts)] if dk&0xff==2 else [data]}[kind]()
    assert [b for _,_,b in f]==want,(kind,[b.hex() for _,_,b in f],[b.hex() for b in want]); s.drain()
Sim.gidseen=None
def silent(s): return not [x for x in s.log if x[0]!=LINK+1 and not 0x10600<=x[0]<0x10c00]   # nothing towards the transmitter
def register(R,llid,**k):
    smp=k.pop('LOGF',0) if k.get('LOGF')==2 else None; s=Sim(R,**k); m=s.mp(); s.go(disc(m-50,m+33400)); fired(s,'req',(m+33400)&M32,0x700); s.adv(40000); m=s.mp(); s.go(reg(m-30,llid)); assert silent(s) and s['ST']==1 and s['LLID']==llid and s['C_REG']==1
    if smp: s['LOGF']=smp      # the sampler is switched on only for the burst under test
    return s
def main(R,n=60,full=True):
    # 1 whole sessions: request, register, ack, reports, drop, second registration with another LLID
    for k in range(n):
        m0=R.choice([R.getrandbits(32),0xffff0000+R.getrandbits(16)]); l=R.choice([1,0x7ffd,0x4000,R.randrange(1,0x7ffe),R.randrange(1,0x7ffe)])
        s=register(R,l,mpcp0=m0,cpi=R.choice([1,2,3]),LOGF=R.randrange(2),TSOFF=R.choice([0,77,M32-5]),OFFS=R.choice([0,0,40,M32-30]),GIDM=R.choice([3,3,0,1]),SYNC=0x4b)
        s.adv(R.randrange(100,200000)); m=s.mp(); ln=R.choice([90,100,3000]); s.go(gate(m-20,m+20000,ln,l)); fired(s,'ack',(m+20000)&M32,ln,l); assert s['ST']==2
        if s.cfg['LOGF']: assert (s['T1']-s['M'])&M32<400,'self check: trace pointer seen moving at the start'
        q=tuple(tuple(R.choice([0,R.getrandbits(16)]) for _ in range(4)) for _ in range(2)); s.host_report(q)
        for z in range(3): s.adv(R.randrange(3000,10**6)); m=s.mp(); s.go(gate(m-20,m+20000,100,l,fl=R.choice([1,0x11,2]))); fired(s,'rep',(m+20000)&M32,100,l)
        assert (s['C_REQ'],s['C_ACK'],s['C_REP'],s['SHOTS'])==(1,1,3,995) and s['C_TMO']==0 and s['C_HWERR']==0
        l2=R.randrange(1,0x7ffe); m=s.mp(); s.go(reg(m-9,fl=R.choice([1,2]))); assert silent(s) and s['ST']==0 and s['C_DEREG']==1
        m=s.mp(); s.go(gate(m-20,m+20000,100,l)); assert silent(s) and s['C_FOREIGN']==1
        m=s.mp(); s.go(disc(m-50,m+33400)); fired(s,'req',(m+33400)&M32,0x700); s.adv(40000); m=s.mp(); s.go(reg(m-9,l2)); s.adv(500); m=s.mp(); s.go(gate(m-20,m+20000,100,l2)); fired(s,'ack',(m+20000)&M32,100,l2)
    if not full: return
    # 2 every LLID bit alone and all bits; other sync times are echoed
    for l in [1<<i for i in range(15)]+[0x7ffd]: s=register(R,l); m=s.mp(); s.go(gate(m-20,m+20000,100,l)); fired(s,'ack',m+20000,100,l)
    for sy in (0x1234,0xff00,0x00ff):
        s=Sim(R,SYNC=sy); m=s.mp(); s.go(disc(m-50,m+33400)); fired(s,'req',m+33400,0x700); s.adv(40000); m=s.mp(); s.go(reg(m-30,0x55,sync=sy)); m=s.mp(); s.go(gate(m-20,m+20000,100,0x55)); fired(s,'ack',m+20000,100,0x55)
    # 3 link lost after GTMO without a GATE for us; foreign GATEs must not keep it alive
    s=register(R,5); m=s.mp(); s.go(gate(m-20,m+20000,100,5)); s.drain(); s.adv(31000000); m=s.mp(); s.go(gate(m-20,m+20000,100,6)); assert silent(s) and s['C_FOREIGN']==1 and s['ST']==2; s.adv(300000); s.go(); assert s['C_LOST']==1 and s['ST']==0 and s['REQOUT']==0 and silent(s)
    s=register(R,5); s.adv(31000000); m=s.mp(); s.go(gate(m-20,0,100,5,n=0)); assert s['C_IDLE']==1; s.adv(31000000); s.go(); assert s['ST']==1,'idle GATE keeps the link'
    # 4 refusals
    def no(name,s,f,ctr,st=None):
        c0=s[ctr] if ctr else 0; a=s['ST']; m=s.mp(); s.go(f(m)); assert silent(s),name; assert ctr is None or s[ctr]==c0+1,(name,ctr); assert s['ST']==(a if st is None else st),name
    U=lambda **k:Sim(R,**k)
    def asked(): s=U(); m=s.mp(); s.go(disc(m-50,m+33400)); fired(s,'req',m+33400,0x700); s.adv(40000); return s
    no('mode 0',U(MODE=0),lambda m:disc(m-9,m+33400),None); no('no shots',U(SHOTS=0),lambda m:disc(m-9,m+33400),None); no('1G window',U(),lambda m:disc(m-9,m+33400,info=0x13),'C_1G'); no('no 10G receiver',U(),lambda m:disc(m-9,m+33400,info=0x21),'C_1G')
    no('old',U(),lambda m:disc(m-21000,m+33400),'C_OLD'); no('future stamp',U(),lambda m:disc(m+5000,m+33400),'C_OLD'); no('short window',U(),lambda m:disc(m-9,m+33400,ln=100),'C_RANGE'); no('too far',U(),lambda m:disc(m-9,m+99999),'C_RANGE'); no('past',U(),lambda m:disc(m-9,m-1800),'C_LATE'); no('too close',U(),lambda m:disc(m-9,m+900,ln=125),'C_LATE')
    no('discovery on unicast LLID',U(),lambda m:disc(m-9,m+33400,llid=0x123),'C_OTHER'); no('discovery to a unicast address',U(),lambda m:disc(m-9,m+33400,da=MAC),'C_OTHER'); no('misaligned',U(),lambda m:[1]+disc(m-9,m+33400),'C_OTHER'); no('15 words',U(),lambda m:disc(m-9,m+33400)[:15],None)
    no('GATE before registration',U(),lambda m:gate(m-9,m+20000),'C_FOREIGN'); no('unasked REGISTER',U(),lambda m:reg(m-9),'C_BADREG')
    no('REGISTER for another ONU',asked(),lambda m:reg(m-9,da=bytes.fromhex('020000000002')),'C_FOREIGN'); no('same MAC low half only',asked(),lambda m:reg(m-9,da=bytes.fromhex('030000000001')),'C_FOREIGN'); no('REGISTER on unicast LLID',asked(),lambda m:reg(m-9,hdr=0x123),'C_FOREIGN')
    no('LLID 0',asked(),lambda m:reg(m-9,llid=0),'C_BADREG'); no('LLID broadcast',asked(),lambda m:reg(m-9,llid=0x7ffe),'C_BADREG'); no('other sync time',asked(),lambda m:reg(m-9,sync=0x14b),'C_BADREG'); no('slow laser on',asked(),lambda m:reg(m-9,on=33),'C_BADREG'); no('slow laser off',asked(),lambda m:reg(m-9,off=64),'C_BADREG'); no('unknown flag',asked(),lambda m:reg(m-9,fl=7),'C_BADREG')
    s=asked(); no('NACK',s,lambda m:reg(m-9,fl=4),'C_NACK'); assert s['MODE']==0; no('silent after NACK',s,lambda m:disc(m-9,m+33400),None)
    no('stale REGISTER',asked(),lambda m:reg(m-30000),'C_OLD'); no('deregister of another ONU',register(R,9),lambda m:reg(m-9,fl=2,da=bytes.fromhex('020000000009')),'C_FOREIGN')
    s=register(R,9); no('GATE for another LLID',s,lambda m:gate(m-9,m+20000,llid=8),'C_FOREIGN'); no('discovery while linked',s,lambda m:disc(m-9,m+33400),None); no('small grant',s,lambda m:gate(m-9,m+20000,ln=89,llid=9),'C_RANGE'); no('grant too soon',s,lambda m:gate(m-9,m+900,llid=9),'C_LATE'); assert s['ST']==1; m=s.mp(); s.go(gate(m-9,m+20000,llid=9)); fired(s,'ack',m+20000,100,9); no('REGISTER while linked',s,lambda m:reg(m-9,llid=0x44),'C_OTHER'); assert s['LLID']==9
    s=register(R,9); s.mq=[(0,0)]*120; no('control frame queue full',s,lambda m:gate(m-9,m+20000,llid=9),'C_FULL'); assert s['ST']==1 and s['FREE']==8; s.mq=[]; s.gq=[0]*253; no('grant queue full',s,lambda m:gate(m-9,m+20000,llid=9),'C_FULL')
    s.gq=[0x80000000,0x7fff0000,0,0]*63; s.mq=[(0,0)]*119; m=s.mp(); s.go(gate(m-9,m+20000,llid=9)); assert len(s.gq)==256 and len(s.mq)==128 and s['C_ACK']==1,'exactly enough room in both queues'; s.drain()
    for fl in (0x0a,0x19,0x0b,0x08,0x0d): no('discovery flags %x'%fl,U(),lambda m:disc(m-9,m+33400,fl=fl),'C_OTHER')
    s=asked(); s.go(reg(s.mp()-9,0x66)); no('NACK after REGISTER',s,lambda m:reg(m-9,fl=4),'C_NACK',st=0); assert (s['MODE'],s['REQOUT'],s['LLID'])==(0,0,0)
    no('LLID 7fff',asked(),lambda m:reg(m-9,llid=0x7fff),'C_BADREG')
    # random delay in the discovery window: many different offsets, all inside the window; the seed moves on
    o=set(); sd=set()
    for k in range(40): s=U(SEED=R.getrandbits(32)); m=s.mp(); s.go(disc(m-50,m+33400)); fired(s,'req',m+33400,0x700); o.add((s['M']-(m+33400))&M32); sd.add(s['SEED']^s.cfg['SEED'])
    assert len(o)>20 and max(o)<=0x700-90 and 0 not in sd,(len(o),max(o))
    s=U(RMASK=M32); m=s.mp(); n0=s.c.n; s.go(disc(m-50,m+33400,ln=122)); assert s.c.n-n0<1500,'a wrong RMASK cannot stall the hook'
    # self check wait with a clock that stands still: it must give up after MAXT timer ticks
    s=U(LOGF=1,MAXT=0x3000,SIMLEAD=20000,MODE=0); rd0=s.rd; s.due=lambda:False; s.c.rd=lambda a:5 if a==0x107a0 else rd0(a); s.put(FB,disc(0,0,8960)); s['MODE']=2; n0=s.c.n; s.go(); assert s['C_TMO']==1 and s['C_REQ']==1 and len(s.gq)==4 and s.c.n-n0<20000
    s=U(LOGF=1,MAXT=M32,MODE=0); rd0=s.rd; s.due=lambda:False; s.c.rd=lambda a:5 if a==0x107a0 else rd0(a); s.put(FB,disc(0,0,8960)); s['MODE']=2; n0=s.c.n; s.go(); assert s['C_TMO']==1 and s.c.n-n0<1500000,'a wrong MAXT is capped'
    # 5 repeated REGISTER with a different LLID before the ACK went out: the ACK carries the new one
    s=register(R,0x155); m=s.mp(); s.go(reg(m-9,0x2aa)); assert silent(s) and s['LLID']==0x2aa; m=s.mp(); s.go(gate(m-9,m+20000,llid=0x2aa)); fired(s,'ack',m+20000,100,0x2aa)
    b=s['BEAT']; s['MODE']=0; s.go(); assert s['BEAT']==b+1,'heartbeat'; s['MODE']=1
    # 6 shot limit holds across the states
    s=register(R,7,SHOTS=2); m=s.mp(); s.go(gate(m-9,m+20000,llid=7)); fired(s,'ack',m+20000,100,7); assert s['MODE']==0 and s['SHOTS']==0; s['MODE']=1; m=s.mp(); s.go(gate(m-9,m+20000,llid=7)); assert silent(s) and s['MODE']==0
    # 8 two GATEs waiting: both are queued in order, each with its own start and grant id
    s=register(R,0x77); m=s.mp(); s.go(gate(m-9,m+20000,llid=0x77)); fired(s,'ack',m+20000,100,0x77); m=s.mp(); s.fifo=gate(m-9,m+8000,100,0x77)+gate(m-9,m+16000,100,0x77); s.go(); assert len(s.fifo)==16; fired(s,'rep',m+8000,100,0x77); s.go(); fired(s,'rep',m+16000,100,0x77)
    # 9 one-shot host frame: sent once, instead of the REPORT, in the next grant that is long enough; then plain REPORTs again
    s=register(R,0x31); m=s.mp(); s.go(gate(m-9,m+20000,llid=0x31)); fired(s,'ack',m+20000,100,0x31)
    for dk,n in ((0,64),(1,65),(2,64),(0,944),(1,1008),(2,1001),(0,67),(1,72),(0x08000001,97),(0x08000002,97),(0xffffff01,64),(0x78fc0002,200)):      # high bits: only the free bits of the first grant word pass, for this burst alone
        D=bytes(R.getrandbits(8) for _ in range(n)); s.host_data(0x31,D,dk); c=s['C_DATA']; m=s.mp(); s.go(gate(m-9,m+20000,llid=0x31,ln=3000)); fired(s,'data',m+20000,3000,0x31,data=D,dk=dk); assert s['C_DATA']==c+1 and s['DATRDY']==0 and s['KIND']==3
        m=s.mp(); s.go(gate(m-20,m+20000,llid=0x31)); fired(s,'rep',m+20000,100,0x31); assert s['C_DATA']==c+1 and s['KIND']==2
    D=bytes(range(100)); s.host_data(0x31,D,0,need=400); c=(s['C_SMALL'],s['C_REP']); m=s.mp(); s.go(gate(m-9,m+20000,llid=0x31,ln=399)); fired(s,'rep',m+20000,399,0x31); assert s['C_SMALL']==c[0]+1 and s['C_REP']==c[1]+1 and s['DATRDY']==0x31,'short grant: REPORT goes out, the frame waits'
    no('late grant keeps the frame',s,lambda m:gate(m-9,m+900,llid=0x31,ln=400),'C_LATE'); assert s['DATRDY']==0x31; no('idle grant keeps the frame',s,lambda m:gate(m-9,0,llid=0x31,n=0),'C_IDLE'); m=s.mp(); s.go(gate(m-9,m+20000,llid=0x31,ln=400)); fired(s,'data',m+20000,400,0x31,data=D,dk=0)
    s.host_data(0x30,D,0); c=s['C_DATA']; m=s.mp(); s.go(gate(m-9,m+20000,llid=0x31,ln=3000)); fired(s,'rep',m+20000,3000,0x31); assert s['C_DATA']==c,'frame made for another LLID'; s['DATRDY']=0
    for n,dk in ((0,1),(63,1),(1009,1),(5000,2),(0x80000000,0)):    # a frame the program cannot send is dropped; the grant still carries a REPORT and later grants work
        s.host_data(0x31,bytes(8),dk); s['DLEN']=n; c=s['C_BADLEN']; m=s.mp(); s.go(gate(m-9,m+20000,llid=0x31,ln=3000)); fired(s,'rep',m+20000,3000,0x31); assert s['C_BADLEN']==c+1 and s['DATRDY']==0 and s['KIND']==2,n
    m=s.mp(); s.go(gate(m-9,m+20000,llid=0x31)); fired(s,'rep',m+20000,100,0x31)
    s.host_data(0x31,D,0); m=s.mp(); s.go(reg(m-9,fl=2)); assert s['DATRDY']==0 and s['ST']==0,'deregistration drops the pending frame'
    s=register(R,0x31); s.host_data(0x31,D,0); m=s.mp(); s.go(gate(m-9,m+20000,llid=0x31,ln=3000)); fired(s,'ack',m+20000,3000,0x31); assert s['DATRDY']==0x31,'the first grant carries the ACK, the frame waits'
    s=register(R,0x31); s.host_data(0x31,D,0); s.go(reg(s.mp()-9,0x32)); assert s['DATRDY']==0 and s['LLID']==0x32,'a new LLID drops a frame made for the old one'
    # 10 hardware error status is collected and cleared, whatever else happens in the call
    s=register(R,0x31); s.estat=0x401; s.go(); assert s['ERRS']==0x401 and s['C_HWERR']==1 and s.clr==[0x401] and s.estat==0; s.estat=0x10; m=s.mp(); s.go(gate(m-9,m+20000,llid=0x31)); fired(s,'ack',m+20000,100,0x31); assert s['ERRS']==0x411 and s['C_HWERR']==2
    s.go(); assert s.clr==[] and s['C_HWERR']==2
    # 14 guard: a changed lock word or a hardware error flag stops the program in the same pass, before anything is queued; off when LKV is 0
    ex=lambda s,k:s.mem[EXT+X[k]]
    for bad in ('lock','estat'):
        s=register(R,0x55); s.mem[EXT+X['LKV']]=0x3f; m=s.mp(); s.go(gate(m-9,m+20000,llid=0x55)); fired(s,'ack',m+20000,100,0x55); assert s['MODE']==1 and ex(s,'C_LK')==0
        if bad=='lock': s.lock=0x41
        else: s.estat=0x8000
        m=s.mp(); s.go(gate(m-9,m+20000,llid=0x55)); assert silent(s) and s['MODE']==0 and ex(s,'C_LK')==1 and s['C_HWERR']==(bad=='estat')
    s=register(R,0x55); s.lock=0x41; s.go(gate(s.mp()-9,s.mp()+20000,llid=0x55)); assert s['MODE']==1 and s['ST']==2; s.drain()
    # 16 set n mod 8 of the receive table goes out in the pass that accepts REGISTER n, not for a refused one; link entry 1 too; log of the records; deregister on our own LLID
    L=lambda n:0x2a5+n; tb=[[(0x10800+8*k+i,0x80000000|k<<4|i,(16,0,32,4)[(i+k)%4]) for i in range((4,0,1,3,4,2,4,4)[k])] for k in range(8)]
    s=Sim(R); [s.put(WT+48*k,[x for e in t for x in e]) for k,t in enumerate(tb)]
    for n in range(18):
        s.drain(); s.adv(40000); m=s.mp(); s.go(disc(m-50,m+33400)); assert s['C_REQ']==n+1; s.adv(40000); g0=s.mem[LGN]; s.aux={}
        s.go(reg(s.mp()-30,L(n),da=bytes.fromhex('020000000002'))); assert s.aux=={} and s['ST']==0
        s.go(reg(s.mp()-30,L(n))); assert s['ST']==1 and s.aux=={a:(b|(L(n)<<k if k<32 else 0))&M32 for a,b,k in tb[n%8]},(n,s.aux); assert s.link[1]==0x10000|L(n) and s.mem[LASTL]==L(n)
        fr=gate(s.mp()-9,s.mp()+20000,llid=0x777); s.go(list(fr)); f0=s['C_FOREIGN']
        if g0+3<=NLOG: assert s.mem[LGN]==g0+3 and [s.mem[LLOG+16*(g0+2)+4*i] for i in range(3)]==[0x777<<16|s.rd(GQFREE)>>16,fr[4],fr[6]]
        s.go(reg(s.mp()-30,L(n),fl=2,hdr=0x777)); assert s['ST']==1 and s['C_FOREIGN']==f0+1
        s.go(reg(s.mp()-30,L(n),fl=2,hdr=L(n))); assert s['ST']==0 and s['C_DEREG']==n+1 and s['MODE']==1,(n,s['ST'],s['C_DEREG'])
    # grant queue: thrown away without a registration, answered one per pass with it, exactly like a unicast GATE
    al=lambda st,ln,ix=AIX:[st&M32,ln<<16|ix<<8|1]
    s=Sim(R); s.alloc=al(1,154)*10; s.go(); assert len(s.alloc)==4 and s.mem[LGN]==8 and [s.mem[LLOG+4*i] for i in range(3)]==[0xaf000014,1,154<<16|AIX<<8|1] and silent(s); s.go(); assert s.alloc==[]
    s=register(R,0x31); a0=s.mem[LGN]
    for k,(ln,kind) in enumerate(((154,'ack'),(100,'rep'),(154,'rep'),(80,None),(154,'rep'))):
        m=s.mp(); st=m+28000; s.alloc=al(st,ln)+al(st+9000,154)*(k==2); s.adv(3000); s.go(); fired(s,kind,st&M32,ln,0x31) if kind else None; assert kind or (silent(s) and s['C_RANGE']==1); assert len(s.alloc)==2*(k==2)
        if k==2: s.go(); fired(s,'rep',(st+9000)&M32,154,0x31)
        s.drain(); s.adv(30000)
    assert s['C_ACK']==1 and s['C_REP']==4 and s['ST']==2 and s['C_LOST']==0; m=s.mp(); s.alloc=al(m+28000,154,2); s.go(); assert silent(s) and s.alloc==[]
    s.aux={}; s.go(reg(s.mp()-30,0x31,fl=2,hdr=0x31)); assert s['ST']==0 and s.aux=={ATAB+AIX:0x80000000} and s.link[1]==0; s.alloc=al(s.mp()+28000,154); s.go(); assert silent(s) and s.alloc==[]
    s=register(R,0x31); s.alloc=[1]; s.go(); assert s.alloc==[1]
    # line watcher: every frame that passes while it looks is counted once, others are kept from the start word on; long frames and idle do no harm
    def frame(et,n,ll=0x31):      # low octet first, the two words of a pair swapped, as on the stick; the start is in either half of a pair
        b=bytes.fromhex('07070707')*R.randrange(2)+bytes.fromhex('fb55d5555555')+struct.pack('>H',ll)+bytes(R.randrange(1,7) for _ in range(12))+struct.pack('>H',et)+bytes(R.randrange(8,250) for _ in range(n-14))+b'\xfd'; b+=b'\x07'*(-len(b)%8)
        if TAP==0x2000:
            o=[]
            for q in range(0,len(b),8):
                c=b[q:q+8]; nc=[x in (7,0xfb,0xfd) and ctl(b,q+i) for i,x in enumerate(c)]
                if not any(nc): v=int.from_bytes(c,'little')<<2|2
                elif c[0]==0xfb and nc[0]: v=int.from_bytes(b'\x78'+c[1:],'little')<<2|1
                elif c[4]==0xfb and nc[4]: v=int.from_bytes(b'\x33'+bytes(4)+c[5:],'little')<<2|1
                elif 0xfd in c and nc[c.index(0xfd)]: j=c.index(0xfd); v=int.from_bytes(bytes([(0x87,0x99,0xaa,0xb4,0xcc,0xd2,0xe1,0xff)[j]])+c[:j]+bytes(7-j),'little')<<2|1
                else: v=0x79
                lo,hi=v&M32,v>>32&M32; o+=[lo,hi] if PAR[1]==1 else [hi,lo]
            return o
        w=list(struct.unpack('<%dI'%(len(b)//4),b)); return [x for q in range(0,len(w),2) for x in (w[q+1],w[q])]
    def ctl(b,i): s0=b.index(0xfb); return i<=s0 or i>=len(b.rstrip(b'\x07'))-1      # control octets: idle and start in front, terminate and idle behind
    s=register(R,0x31); dur=200000; s.mem[SCN]=dur; s.ring={}; t0=s.ticks(); k=(t0+9000)&~1; want=[]; k+=TAP==0x2000 and PAR[0]!=(0 if PAR[1]==1 else 1)
    for i in range(24):
        et,n=[(0x8808,64),(0x8809,64),(0x88e5,88),(0x888e,64),(0x0800,130)][R.randrange(5)]; f=frame(et,n); s.ring.update({k+j:x for j,x in enumerate(f)}); want.append((et,k+([x&0xffff for x in f].index(0x55fb) if TAP==0x4000 else [x&0x3ff in (0x1e1,0xcd) for x in f].index(True))-1)); k+=len(f)+(4 if i%4==1 else R.choice((4500,6000,9000)))      # the line carries a frame or two per 300000 words; pairs do occur
    s.go(); c=[s.mem[SCN+4*i] for i in range(1,6)]; assert s.ticks()-t0>=dur and k+12000<t0+dur
    assert c[0]==sum(e==0x8808 for e,_ in want) and c[1]==sum(e==0x8809 for e,_ in want) and c[2]==sum(e not in (0x8808,0x8809) for e,_ in want) and c[4]==0,(c,[hex(e) for e,_ in want])
    for q,p in enumerate([p for e,p in want if e not in (0x8808,0x8809)][:NCAP]): assert [s.mem[CAP+128*q+4*j] for j in range(32)]==[s.ring.get(p+j,IDLE(p+j)) for j in range(32)]
    assert c[3]==min(NCAP,c[2]); s.ring={}; m=s.mp(); s.alloc=al(m+28000,154); s.go(); assert s['C_ACK']==1; s.drain(); s['MODE']=0; n0=s.c.n; s.go(); assert s.c.n-n0<200
    # discovery hold: silent, REGISTER still accepted, the grants after it are used at once
    s=Sim(R); m=s.mp(); s.go(disc(m-50,m+33400)); s.drain(); s.mem[DHOLD]=1; s.adv(40000); m=s.mp(); s.go(disc(m-50,m+33400)); assert silent(s) and s['C_LATE']==1; s.go(reg(s.mp()-30,0x31)); assert s['ST']==1; s.go(gate(s.mp()-9,s.mp()+20000,llid=0x31)); assert s['C_ACK']==1; s.drain()
    # 15 lengths of the unicast grants, refused ones included
    s=register(R,0x55); assert ex(s,'S_CNT')==0
    for ln in (300,60,900,120): m=s.mp(); s.go(gate(m-9,m+20000,ln,0x55)); s.drain(); s.adv(30000)
    s.go(gate(s.mp()-9,s.mp()+20000,5000,0x56)); s.go(gate(s.mp()-9,0,100,0x55,n=0)); assert [ex(s,k) for k in ('S_CNT','S_V0','S_FIRST','S_LAST')]==[4,120,60,900],[ex(s,k) for k in ('S_CNT','S_V0','S_FIRST','S_LAST')]
    # 13 extra shots at the moment of registration, once per accepted REGISTER; without them the limit is as before
    s=Sim(R,SHOTS=2); s.mem[EXT+X['XSHOT']]=7; m=s.mp(); s.go(disc(m-50,m+33400)); fired(s,'req',m+33400,0x700); assert s['SHOTS']==1; s.adv(40000); s.go(reg(s.mp()-9,0x55,da=bytes.fromhex('020000000002'))); assert s['SHOTS']==1; s.go(reg(s.mp()-9,0x55)); assert s['ST']==1 and s['SHOTS']==8
    m=s.mp(); s.go(gate(m-9,m+20000,llid=0x55)); fired(s,'ack',m+20000,100,0x55); assert s['SHOTS']==7; s.go(reg(s.mp()-9,0x55)); assert s['SHOTS']==7,'a REGISTER while linked adds nothing'
    # 12 receive ring: records that are not MAC control are kept for our LLID and the broadcast LLID only
    s=Sim(R); rec=lambda l,t:[0x55<<24|l<<8|0x80]+[R.getrandbits(32) for _ in range(3)]+[t<<16|3]+[R.getrandbits(32) for _ in range(11)]; ring=lambda s,k:[s.mem[RING+64*(k%NRING)+4*i] for i in range(16)]; rn=lambda s:s.mem[EXT+X['R_N']]
    s.go(rec(0x155,0x8809)); assert rn(s)==0 and s['C_OTHER']==1,'not registered: unicast records are not ours'; f=rec(0xfffe,0x8809); s.go(f); assert rn(s)==1 and ring(s,0)==f and silent(s)
    s=register(R,0x155); s.go(rec(0x156,0x8809)); assert rn(s)==0,'another LLID is never stored'; keep=[]
    for k in range(20): f=rec(0x155,R.choice([0x8809,0x888e,0x88e5])); keep.append(f); c=s['C_OTHER']; s.go(f); assert rn(s)==k+1 and s['C_OTHER']==c+1 and silent(s)
    assert all(ring(s,k)==keep[k] for k in range(4,20)); m=s.mp(); s.go(gate(m-9,m+20000,llid=0x155)); fired(s,'ack',m+20000,100,0x155); assert rn(s)==20
    # 11 pin sampler (LOGF 2): counts the reads that find the pad low and stores when the first and the last one happened
    for ln,dur in ((124,600),(26000,30000),(40,300)):
        s=register(R,0x61,LOGF=2,MAXT=M32,cpi=1); s.put(EXT,[0x3f81,0x10000,dur,7,7,7,7,7]); m=s.mp(); s.pin=((m+20000+9)&M32,ln); s.go(gate(m-9,m+20000,llid=0x61)); fired(s,'ack',m+20000,100,0x61)
        x={k:s.mem[EXT+X[k]] for k in X}; step=(dur+20000)/x['S_N']; assert x['S_V0']==0x00275108 and x['S_N']>50 and 0.85*ln-3*step<=x['S_CNT']*step<=1.15*ln+3*step,(x,step)
        assert 0<=(x['S_FIRST']-(m+20000+9))&M32<2*step+2 and 0<=(m+20000+9+ln+int(step)+1-x['S_LAST'])&M32<3*step+3 and s['C_TMO']==0,(ln,x,step)
    s=register(R,0x61,LOGF=2,MAXT=M32,cpi=1); s.put(EXT,[0x3f81,0x10000,500,7,7,7,7,7]); m=s.mp(); s.pin=((m+20000)&M32,1<<30); s.go(gate(m-9,m+20000,llid=0x61)); assert s.mem[EXT+X['S_V0']]==0x00275108 and s.mem[EXT+X['S_CNT']]>50,'the first value is kept even if the pad ends low'
    s=register(R,0x61,LOGF=2,MAXT=0x400); s.put(EXT,[0x107a0,0,0x7fffffff,7,7,7,7,7]); m=s.mp(); n0=s.c.n; s.go(gate(m-9,m+20000,llid=0x61)); assert s['C_TMO']==1 and s.mem[EXT+X['S_N']]>3 and s.c.n-n0<20000,'the sampler gives up after MAXT'
    # 7 simulated frames (loopback without fibre: the MPCP clock stands still, the grants stay queued)
    s=Sim(R,MODE=0,SIMLEAD=20000,GTMO=0x70000000)
    def sim(f): s.put(FB,f); s['MODE']=2; s.go(); return s
    sim(disc(0,0,8960)); fired(s,'req',(s['T_IN']+20000)&M32,8960); assert s['C_REQ']==1 and s['MODE']==0; sim(reg(0,0x321)); assert s['C_REG']==1 and s['MODE']==0
    sim(gate(0,0,460,0x321)); fired(s,'ack',(s['T_IN']+20000)&M32,460,0x321); sim(gate(0,0,460,0x321)); fired(s,'rep',(s['T_IN']+20000)&M32,460,0x321); assert s['C_REP']==1
# mutations: each changes the program text; the tests must notice every one
MUT=[("al('and_','r5','r5',XG)","pass"),("ifne('r18',3,'nx')","pass"),("al('or_','r4','r4','r5'); a.L('nx')","a.L('nx')"),("al('and_','r4','r4',0xff); a.mov('r16',0)","a.mov('r16',0)"),
 ("ifeq('r9',0x7ffe,'regb')","a.b('regb')"),("a.ld('r4','r6',8); al('lsr','r4','r4',16); g('r5','MACL'); a.cmp('r4','r5'); a.b('foreign','ne')","pass"),("g('r5','MACH'); a.cmp('r4','r5'); a.b('foreign','ne')","pass"),
 ("a.cmp('r9','r7'); a.b('foreign','ne')","pass"),("; p('r20','LASTG')\n","\n"),("setv('ST',2)","pass"),("a.cmp('r5','r7'); a.b('old','hi')","pass"),("cnt('BEAT'); ",""),("cnt('C_DATA'); setv('DATRDY',0)","cnt('C_DATA')"),
 ("g('r4','REQOUT'); ifne('r4',1,'badreg')","pass"),("a.cmp('r14','r5'); a.b('badreg','ne')","pass"),("al('sub','r0','r0',1); p('r0','SHOTS')","p('r0','SHOTS')"),("a.L('nack'); cnt('C_NACK'); setv('MODE',0)","a.L('nack'); cnt('C_NACK')"),
 ("a.b('rx','ls')","a.b('rx','hi')"),("ifne('r18',0,'pos')","pass"),("g('r4','ST'); ifne('r4',0,'out'); a.mov('r4',DHOLD)","a.mov('r4',DHOLD)"),("a.L('dereg'); cnt('C_DEREG')\n    a.L('drop'); a.mov('r4',0x80000000)","a.L('dereg'); cnt('C_DEREG')\n    a.L('drop')"),("ifeq('r21',0,'badreg')","pass"),
 ("a.cmp('r4','r7'); a.b('badreg','hi'); al('and_','r4','r12',0xff)","al('and_','r4','r12',0xff)"),("a.cmp('r5','r7'); a.b('late','lt'); g('r7','MAXREM')","g('r7','MAXREM')"),("0x2200,'oneg'","0x2200,'one'"),("setv('DATRDY',0); p('r20','LASTG')","p('r20','LASTG')"),
 ("ifne('r6',2,'ps')","ifne('r6',1,'ps')"),("al('or_','r4','r4',MAGIC)","al('or_','r4','r4',MAGIC+1)"),("al('asl','r4','r8',18)","al('asl','r4','r8',16)"),("al('add','r7','r8',7)","al('add','r7','r8',8)"),("al('and_','r5','r21',0xffff); al('asl','r6','r17',16)","al('and_','r5','r21',0xfffe); al('asl','r6','r17',16)"),
 ("a.sr(0,GQ); a.sr(0,GQ)","a.sr(0,GQ)"),("al('add','r25','r25',1); g('r4','GIDM')","g('r4','GIDM')"),("al('or_','r4','r4','r15'); al('add','r5','r17',LINK)","al('add','r5','r17',LINK)"),("a.mov('r15','r7'); ",""),("a.cmp('r5','r4'); a.b('full','lo')","pass"),("a.cmp('r5',4); a.b('full','lo')","pass"),
 ("a.cmp('r24','r5'); a.b('fits','hs')","a.b('fits')"),("a.cmp('r5',4*DW-8-64); a.b('badlen','hi')","pass"),("a.mov('r17',1); ",""),("ifne('r4',2,'al1'); a.mov('r16',1)","ifne('r4',2,'al1')"),("al('or_','r4','r4',0x01000000); a.st('r4','r7',20)","a.st('r4','r7',20)"),
 ("al('asl','r4','r14',24); a.st('r4','r7',24)","pass"),("g('r5','ERRS'); al('or_','r5','r5','r4'); p('r5','ERRS')","p('r4','ERRS')"),("cnt('C_HWERR'); a.sr('r4',ECLR)","cnt('C_HWERR')"),("g('r5','TSOFF'); al('add','r14','r21','r5')","a.mov('r14','r21')"),("g('r5','OFFS'); al('add','r21','r21','r5')","pass"),
 ("al('asl','r5','r25',12); al('or_','r4','r4','r5'); a.sr('r4',MQH)","a.sr('r4',MQH)"),("al('asl','r5','r25',16); al('or_','r4','r4','r5'); al('lsr','r5','r21',16)","al('lsr','r5','r21',16)"),("a.L('lgx'); p('r4','T1')","a.L('lgx')"),("a.cmp('r22',0); a.b('range','lt')","pass"),("al('sub','r22','r7','r23')","al('sub','r22','r7',0)"),
 ("a.cmp('r7','r25'); a.b('lw','lo'); a.b('tmo')","a.b('lw')"),("a.L('modx'); al('add','r21','r21','r4')","a.L('modx')"),("ifne('r5',9,'other'); ",""),("a.cmp('r5',4); a.b('full','lo')","a.cmp('r5',200); a.b('full','lo')"),("a.L('nack'); cnt('C_NACK'); setv('MODE',0); a.b('drop')","a.L('nack'); cnt('C_NACK'); setv('MODE',0); a.b('out')"),
 ("a.cmp('r21',0x7ffe); a.b('badreg','hs')","a.cmp('r21',0x7ffe); a.b('badreg','eq')"),("al('add','r5','r4','r20'); p('r5','SEED')","al('add','r5','r4','r20')"),("al('asl','r6','r17',16); al('or_','r5','r5','r6'); a.sr('r5',GQ)","a.sr('r5',GQ)"),("setv('DATRDY',0); a.b('one')","setv('DATRDY',0); a.b('out')"),("al('and_','r4','r4',0x7ff); a.L('mod')","a.L('mod')"),("al('and_','r25','r25',0xfffff); ",""),("al('asl','r4','r17',16); al('or_','r4','r4',MAGIC)","a.mov('r4',MAGIC)"),("al('add','r5','r17',LINK)","a.mov('r5',LINK)"),("a.mov('r15',0x7ffe); a.mov('r17',0)","a.mov('r15',0x7ffe); a.mov('r17',1)"),("a.mov('r8','r19'); g('r4','DKIND')","a.mov('r8',64); g('r4','DKIND')"),("a.L('one'); a.mov('r8',64)","a.L('one'); a.mov('r8',60)"),("al('sub','r5','r19',64); a.cmp('r5',4*DW-8-64)","al('sub','r5','r19',60); a.cmp('r5',4*DW-8-60)"),
 ("ifne('r14',1,'s2'); a.mov('r16','r4')","a.mov('r16','r4')"),("a.L('s2'); a.mov('r18','r4')","a.L('s2')"),("ifne('r6',0,'sn'); al('add','r14','r14',1)","al('add','r14','r14',1)"),("a.cmp('r6','r23'); a.b('sx','ge')","a.cmp('r6','r23'); a.b('sx','lt')"),("a.b('sl','lo'); a.mov('r9',1)","a.b('sl'); a.mov('r9',1)"),("ifne('r15',0,'s1'); a.st('r5','r22',X['S_V0'])","a.st('r5','r22',X['S_V0'])"),("ifeq('r0',2,'smp'); ",""),("a.cmp('r9','r5'); a.b('other','ne')\n    a.L('keep')","a.L('keep')"),("g('r5','ST'); ifeq('r5',0,'other'); g('r5','LLID')","g('r5','LLID')") if False else ("a.b('wts','hs'); al('asl','r6','r21','r6'); al('or_','r4','r4','r6')","al('or_','r4','r4','r21')"),("al('and_','r5','r5',NSET-1)","pass"),("a.cmp('r4',2); a.b('alx','lo')","a.cmp('r4',1); a.b('alx','lo')"),("al('lsr','r4','r11',8); al('and_','r4','r4',0xff); ifne('r4',AIX,'alz')","pass"),("al('lsr','r4','r11',8); al('and_','r4','r4',0xff)","al('and_','r4','r11',0xff)"),("a.sr('r4',ATAB+AIX); a.sr(0,LINK+1)","a.sr(0,LINK+1)"),("g('r4','ST'); ifeq('r4',0,'alz')","pass"),("ifne('r4',0,'late'); a.mov('r18',0)","a.mov('r18',0)"),("al('or_','r4','r21',0x10000); a.sr('r4',LINK+1)","pass"),("ifeq('r9',0x7ffe,'regb'); g('r4','LLID')","ifne('r9',0x7ffe,'foreign'); g('r4','LLID')"),("a.cmp('r5',NLOG); a.b('nolg','hs')","pass"),("ifeq('r5',0,'wtx')","pass"),("a.cmp('r4','r5'); a.b('nolk','eq')","a.b('nolk')"),("a.ld('r5','r7',X['LKV']); ifne('r5',0,'lkbad')","pass"),("a.st('r4','r7',X['C_LK']); setv('MODE',0)","a.st('r4','r7',X['C_LK'])"),("ifeq('r5',0,'nolk')","pass"),("a.cmp('r24','r0'); a.b('gm1','hs')","a.b('gm1')"),("a.cmp('r0','r24'); a.b('gm2','hs')","pass"),("al('add','r4','r4','r5'); p('r4','SHOTS')","p('r5','SHOTS')"),("al('and_','r8','r5',NRING-1)","al('and_','r8','r5',NRING-2)"),("al('add','r5','r5',1); a.st('r5','r7',X['R_N'])","a.st('r5','r7',X['R_N'])")]
def mutate(k):
    global W
    src=open(H+'/onu.py').read(); o,n=MUT[k]; assert src.count(o)>=1,(k,o); d={'__file__':H+'/onu.py','__name__':'m'}; exec(compile(src.replace(o,n,1),'mutant','exec'),d); W=d['build'](CODE,NXT)[0]
    try: main(random.Random(3),3); return False
    except (AssertionError,KeyError,IndexError): return True
if __name__=='__main__':
    a=sys.argv[1:]
    if a and a[0]=='mut': main(random.Random(3),3); r=[(k,mutate(k)) for k in range(int(a[1]),len(MUT),int(a[2]))]; print('mutants',len(r),'missed',[(k,MUT[k][0][:60]) for k,x in r if not x])
    elif a: main(random.Random(int(a[0])),int(a[1]),False); print('sessions ok',a[1],'seed',a[0])
    else: main(random.Random(11),4); print('all scenarios ok, code words',len(W))
