# On-chip discovery responder: 10G discovery GATE -> patch time stamp into the raw REGISTER_REQ burst -> timed grant.
# Entered from the main-loop hook before vm.py. Does nothing while MODE=0. Never touches laser, SerDes or clock registers:
# the only aux writes are the 54 pattern words (0x23990..), and 0x22410 (three words per burst).
from arcasm import Asm
HI,BASE,ACC,FB,RS,END=0x96e00,0x97160,0x97238,0x97310,0x97350,0x97400   # rows 28-31, base words, work copy, frame, state
AUXT=0x23a00; N=54; PAT=0x23800+400; FIFO,LEVEL,GRANT,TPTR,TIMER=0x10c0b,0x10c0a,0x22410,0x3fc8,0x29
S={n:4*i for i,n in enumerate('''MODE SHOTS CLK MUL F0 M0 HDR BLEN TSOFF OFFS LEADMAX LEADMIN MAXAGE MAXREM MAXT RMASK SIMLEAD SEED LOGF
 C_FRAME C_OTHER C_1G C_OLD C_RANGE C_LATE C_TMO C_FIRED T_IN M F TS T_PATCH T_GRANT AGE P0 T1 P1 REM'''.split())}
assert RS+4*len(S)<=END and HI+4*4*N==BASE and BASE+4*N==ACC and ACC+4*N==FB and FB+64==RS
def build(code,nxt):
    a=Asm(code); SV=['r%d'%i for i in range(13,26)]; g=lambda r,n:a.ld(r,'r13',S[n]); p=lambda r,n:a.st(r,'r13',S[n])
    def lr(r,x): a.lr(r,x); a.mov('r0','r0') if r!='r0' else a.mov('r1','r1'); a.mov('r2','r2') if r!='r2' else a.mov('r1','r1')   # spacing after aux reads
    def cnt(n): g('r0',n); a.alu('add','r0','r0',1); p('r0',n)
    def clk(r):   # first read after a register switch can be stale: read twice
        g('r3','CLK')
        for _ in range(2): a.lr(r,'r3'); a.mov('r1','r1'); a.mov('r2','r2')
    a.alu('sub','sp','sp',72); a.st('blink','sp',8)
    for i,r in enumerate(SV): a.st(r,'sp',12+4*i)
    a.mov('r13',RS); g('r0','MODE'); a.cmp('r0',0); a.b('out','eq'); a.cmp('r0',2); a.b('sim','eq'); a.cmp('r0',1); a.b('out','ne')
    # --- one frame from the receive queue
    lr('r4',LEVEL); lr('r4',LEVEL); a.alu('and_','r4','r4',0x1ff); a.cmp('r4',16); a.b('out','lo')
    lr('r4',FIFO); a.alu('lsr','r5','r4',24); a.cmp('r5',0x55); a.b('other','ne')
    a.mov('r6',FB); a.st('r4','r6',0); a.mov('r7',15)
    a.L('pop'); a.alu('add','r6','r6',4); lr('r4',FIFO); a.st('r4','r6',0); a.alu('sub','r7','r7',1,True); a.b('pop','ne')
    clk('r20'); a.b('parse')
    # --- simulated frame: host fills FB, time stamp and start are set here
    a.L('sim'); a.mov('r6',FB); clk('r20'); a.st('r20','r6',20); g('r5','SIMLEAD'); a.alu('add','r5','r5','r20')
    a.ld('r4','r6',24); a.alu('and_','r4','r4',0xff000000); a.alu('lsr','r7','r5',8); a.alu('or_','r4','r4','r7'); a.st('r4','r6',24)
    a.ld('r4','r6',28); a.alu('and_','r4','r4',0x00ffffff); a.alu('asl','r7','r5',24); a.alu('or_','r4','r4','r7'); a.st('r4','r6',28)
    a.mov('r0',0); p('r0','MODE')
    a.L('parse'); p('r20','T_IN'); cnt('C_FRAME'); a.mov('r6',FB)
    a.ld('r4','r6',4); a.cmp('r4',0x0180c200); a.b('other','ne'); a.ld('r4','r6',16); a.cmp('r4',0x88080002); a.b('other','ne')
    a.ld('r4','r6',24); a.alu('lsr','r5','r4',24); a.cmp('r5',9); a.b('other','ne')
    a.ld('r7','r6',32); a.alu('and_','r7','r7',0x2000); a.cmp('r7',0); a.b('oneg','eq')          # discovery info bit 5: 10G window
    a.ld('r5','r6',20); a.alu('sub','r5','r20','r5'); p('r5','AGE'); g('r7','MAXAGE'); a.cmp('r5','r7'); a.b('old','hi')
    a.ld('r7','r6',28); a.alu('asl','r4','r4',8); a.alu('lsr','r5','r7',24); a.alu('or_','r21','r4','r5')   # r21 grant start
    a.alu('lsr','r7','r7',8); a.alu('and_','r7','r7',0xffff); g('r5','BLEN'); a.alu('sub','r22','r7','r5'); a.cmp('r22',32); a.b('range','lt')
    lr('r4',TIMER); g('r5','SEED'); a.alu('add','r4','r4','r5'); a.alu('lsr','r5','r4',7); a.alu('xor','r4','r4','r5'); a.alu('add','r5','r4','r20'); p('r5','SEED')
    g('r5','RMASK'); a.alu('and_','r4','r4','r5')
    a.L('mod'); a.cmp('r4','r22'); a.b('modx','lo'); a.alu('sub','r4','r4','r22'); a.b('mod'); a.L('modx')
    a.alu('add','r21','r21','r4'); g('r5','OFFS'); a.alu('add','r21','r21','r5'); p('r21','M'); g('r5','TSOFF'); a.alu('add','r14','r21','r5'); p('r14','TS')
    a.alu('sub','r5','r21','r20'); p('r5','REM'); g('r7','LEADMIN'); a.cmp('r5','r7'); a.b('late','lt'); g('r7','MAXREM'); a.cmp('r5','r7'); a.b('range','gt')
    g('r0','SHOTS'); a.cmp('r0',0); a.b('stop','eq')
    # --- time stamp patch
    a.mov('r6',BASE); a.mov('r7',ACC); a.mov('r8',N)
    a.L('cp'); a.ld('r4','r6',0); a.st('r4','r7',0); a.alu('add','r6','r6',4); a.alu('add','r7','r7',4); a.alu('sub','r8','r8',1,True); a.b('cp','ne')
    a.mov('r15',0); a.mov('r16',AUXT); a.mov('r17',HI)
    a.L('bit'); a.alu('and_','r4','r14',1); a.cmp('r4',0); a.b('nbit','eq'); a.mov('r7',ACC); a.mov('r8',N); a.cmp('r15',28); a.b('ram','hs')
    a.mov('r9','r16'); a.L('xa'); a.lr('r4','r9'); a.alu('add','r9','r9',1); a.ld('r5','r7',0); a.mov('r1','r1'); a.alu('xor','r5','r5','r4'); a.st('r5','r7',0)
    a.alu('add','r7','r7',4); a.alu('sub','r8','r8',1,True); a.b('xa','ne'); a.b('nbit')
    a.L('ram'); a.mov('r9','r17'); a.L('xr'); a.ld('r4','r9',0); a.alu('add','r9','r9',4); a.ld('r5','r7',0); a.alu('xor','r5','r5','r4'); a.st('r5','r7',0)
    a.alu('add','r7','r7',4); a.alu('sub','r8','r8',1,True); a.b('xr','ne')
    a.L('nbit'); a.alu('lsr','r14','r14',1); a.cmp('r15',28); a.b('n1','lo'); a.alu('add','r17','r17',4*N); a.L('n1'); a.alu('add','r16','r16',N)
    a.alu('add','r15','r15',1); a.cmp('r15',32); a.b('bit','ne')
    a.mov('r6',PAT); a.mov('r7',ACC); a.mov('r8',N)
    a.L('wr'); a.ld('r4','r7',0); a.sr('r4','r6'); a.alu('add','r6','r6',1); a.alu('add','r7','r7',4); a.alu('sub','r8','r8',1,True); a.b('wr','ne')
    # --- F = F0 + (M-M0)*MUL/32
    g('r4','M0'); a.alu('sub','r4','r21','r4'); g('r5','MUL'); a.mov('r6',0)
    a.L('mu'); a.cmp('r5',0); a.b('mux','eq'); a.alu('and_','r7','r5',1); a.cmp('r7',0); a.b('mu0','eq'); a.alu('add','r6','r6','r4'); a.L('mu0')
    a.alu('asl','r4','r4',1); a.alu('lsr','r5','r5',1); a.b('mu'); a.L('mux')
    a.alu('lsr','r6','r6',5); g('r5','F0'); a.alu('add','r6','r6','r5'); a.alu('and_','r23','r6',0x1ffff); p('r23','F'); a.alu('asl','r23','r23',14)
    # --- wait until the start is less than LEADMAX away; the core timer bounds the wait
    g('r24','LEADMAX'); g('r25','MAXT'); lr('r19',TIMER); clk('r4'); p('r4','T_PATCH'); a.alu('sub','r5','r21','r4'); g('r7','LEADMIN'); a.cmp('r5','r7'); a.b('late','lt')
    a.L('wt'); clk('r4'); a.alu('sub','r5','r21','r4'); a.cmp('r5','r24'); a.b('go','lt'); lr('r6',TIMER); a.alu('sub','r6','r6','r19'); a.cmp('r6','r25'); a.b('wt','lo'); a.b('tmo')
    a.L('go'); g('r7','LEADMIN'); a.cmp('r5','r7'); a.b('late','lt'); p('r4','T_GRANT'); lr('r6',TPTR); lr('r6',TPTR); p('r6','P0')
    g('r4','HDR'); a.sr('r4',GRANT); a.sr('r23',GRANT); a.sr(0,GRANT); cnt('C_FIRED')
    g('r0','SHOTS'); a.alu('sub','r0','r0',1); p('r0','SHOTS'); a.cmp('r0',0); a.b('lg','ne'); p('r0','MODE')
    # --- optional self check: when does the transmit tap pointer move
    a.L('lg'); g('r0','LOGF'); a.cmp('r0',0); a.b('out','eq'); lr('r19',TIMER); lr('r5',TPTR)   # dummy: a PON aux read right after the timer can be stale
    a.L('lw'); lr('r5',TPTR); lr('r5',TPTR); clk('r4'); a.cmp('r5','r6'); a.b('lgx','ne'); lr('r7',TIMER); a.alu('sub','r7','r7','r19'); a.cmp('r7','r25'); a.b('lw','lo'); a.b('tmo')
    a.L('lgx'); p('r4','T1'); p('r5','P1'); a.b('out')
    for l,c in (('other','C_OTHER'),('oneg','C_1G'),('old','C_OLD'),('range','C_RANGE'),('late','C_LATE'),('tmo','C_TMO')): a.L(l); cnt(c); a.b('out')
    a.L('stop'); a.mov('r0',0); p('r0','MODE')
    a.L('out')
    for i,r in enumerate(SV): a.ld(r,'sp',12+4*i)
    a.ld('blink','sp',8); a.alu('add','sp','sp',72); a.b(nxt)
    return a.link(),a.lab
