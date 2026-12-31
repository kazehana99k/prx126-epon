# On-chip step executor ("VM") for the PON firmware main loop. Entry VM code runs first, then falls through to the scanner (scan.py), then the original call.
# STATE (VST): 0 EN(1 run,2 done,3 buffer full) 1 PC(program address) 2 OUT(next free buffer word) 3 OEND(buffer end) 4 NOPS(executed) 5 REFUSED(count) 6.. scratch counters
# Program: 4 words per step: op,a,b,c
#  0 END | 1 SR aux[a]=b (whitelisted) | 2 LR buf<-aux[a] | 3 SAMP aux[a] b times: buf<-(timer,value) | 4 WAIT a ticks
#  5 DJNZ ram[a]-=1, if nonzero goto b | 6 SET ram[a]=b (scratch only) | 7 POLL until (aux[a]&b)==c or ram[VST+7*4] ticks; buf<-(timer,value)
#  8 CHG record changes of aux[a]: up to b records of (timer,value), at most c ticks | 9 ACT when (aux[a]&b)==c continue, else skip next step
from arcasm import Asm
END,SR,LR,SAMP,WAIT,DJNZ,SET,POLL,CHG,IFEQ=range(10)
def build(code,vst,nxt):
    a=Asm(code); SAVE=['r%d'%i for i in range(13,21)]
    a.alu('sub','sp','sp',48); a.st('blink','sp',8)
    for i,r in enumerate(SAVE): a.st(r,'sp',12+4*i)
    a.mov('r13',vst); a.ld('r0','r13',0); a.cmp('r0',1); a.b('out','ne')
    a.ld('r14','r13',4); a.ld('r15','r13',8); a.ld('r16','r13',12)
    a.L('step'); a.ld('r0','r13',16); a.alu('add','r0','r0',1); a.st('r0','r13',16)
    a.ld('r17','r14',0); a.ld('r18','r14',4); a.ld('r19','r14',8); a.ld('r20','r14',12); a.alu('add','r14','r14',16)
    for i,n in enumerate(['done','sr','lr','samp','wait','djnz','set','poll','chg','ifeq']): a.cmp('r17',i); a.b('o_'+n,'eq')
    a.L('o_done'); a.mov('r0',2); a.b('fin')
    a.L('full'); a.mov('r0',3)
    a.L('fin'); a.st('r0','r13',0); a.st('r15','r13',8); a.st('r14','r13',4)
    a.L('out')
    for i,r in enumerate(SAVE): a.ld(r,'sp',12+4*i)
    a.ld('blink','sp',8); a.alu('add','sp','sp',48); a.b(nxt)
    # --- SR with whitelist
    a.L('o_sr'); a.cmp('r18',0x1000a); a.b('ref','eq')
    a.alu('sub','r0','r18',0x10000); a.cmp('r0',0x900); a.b('ok','lo')
    a.alu('sub','r0','r18',0x3fc0); a.cmp('r0',4); a.b('ok','lo')
    a.alu('sub','r0','r18',0x20c0); a.cmp('r0',2); a.b('ok','lo')
    a.cmp('r18',0x3f80); a.b('n1','ne'); a.alu('and_',None,'r19',0x7fffffff,True); a.b('ok','eq'); a.b('ref')
    a.L('n1'); a.mov('r1',0xfffff803); a.cmp('r18',0x41); a.b('n2','ne'); a.alu('and_',None,'r19','r1',True); a.b('ok','eq'); a.b('ref')
    a.L('n2'); a.cmp('r18',0x22410); a.b('ok','eq')   # v4: GPON allocation FIFO
    a.cmp('r18',0x20002); a.b('n3','ne'); a.cmp('r19',0x10); a.b('ok','lo'); a.b('ref'); a.L('n3')   # v5: upstream trace select, 0-15 only
    a.cmp('r18',0x45); a.b('ref','ne'); a.alu('and_','r0','r19','r1'); a.cmp('r0',0x12000); a.b('ref','ne')
    a.L('ok'); a.sr('r19','r18'); a.b('step')
    a.L('ref'); a.ld('r0','r13',20); a.alu('add','r0','r0',1); a.st('r0','r13',20); a.b('step')
    # --- reads
    a.L('o_lr'); a.cmp('r15','r16'); a.b('full','hs'); a.lr('r0','r18'); a.st('r0','r15',0); a.alu('add','r15','r15',4); a.b('step')
    a.L('o_samp'); a.alu('add','r0','r15',8); a.cmp('r0','r16'); a.b('full','hi')
    a.lr('r1',0x29); a.lr('r2','r18'); a.st('r1','r15',0); a.st('r2','r15',4); a.mov('r15','r0'); a.alu('sub','r19','r19',1,True); a.b('o_samp','ne'); a.b('step')
    a.L('o_wait'); a.lr('r1',0x29)
    a.L('wl'); a.lr('r0',0x29); a.alu('sub','r0','r0','r1'); a.cmp('r0','r18'); a.b('wl','lo'); a.b('step')
    a.L('o_djnz'); a.ld('r0','r18',0); a.alu('sub','r0','r0',1,True); a.st('r0','r18',0); a.b('step','eq'); a.mov('r14','r19'); a.b('step')
    a.L('o_set'); a.alu('sub','r0','r18',vst+24); a.cmp('r0',40); a.b('ref','hs'); a.st('r19','r18',0); a.b('step')
    a.L('o_poll'); a.ld('r3','r13',28); a.lr('r1',0x29)
    a.L('pl'); a.lr('r2','r18'); a.lr('r4',0x29); a.alu('and_','r0','r2','r19'); a.cmp('r0','r20'); a.b('pe','eq'); a.alu('sub','r0','r4','r1'); a.cmp('r0','r3'); a.b('pl','lo')
    a.L('pe'); a.alu('add','r0','r15',8); a.cmp('r0','r16'); a.b('full','hi'); a.st('r4','r15',0); a.st('r2','r15',4); a.mov('r15','r0'); a.b('step')
    a.L('o_chg'); a.lr('r1',0x29); a.lr('r5','r18')
    a.L('cl'); a.lr('r2','r18'); a.lr('r4',0x29); a.cmp('r2','r5'); a.b('cc','ne')
    a.L('ct'); a.alu('sub','r0','r4','r1'); a.cmp('r0','r20'); a.b('cl','lo'); a.b('step')
    a.L('cc'); a.alu('add','r0','r15',8); a.cmp('r0','r16'); a.b('full','hi'); a.st('r4','r15',0); a.st('r2','r15',4); a.mov('r15','r0'); a.mov('r5','r2'); a.alu('sub','r19','r19',1,True); a.b('ct','ne'); a.b('step')
    a.L('o_ifeq'); a.lr('r0','r18'); a.alu('and_','r0','r0','r19'); a.cmp('r0','r20'); a.b('step','eq'); a.alu('add','r14','r14',16); a.b('step')
    return a.link(),a.lab
