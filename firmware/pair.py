# On-chip exhaustive single/pair/triple bit-flip scanner (replaces scan.py in the patched FW). Verdict: alignment search position 0x10404 stops moving.
# STATE words: 0 EN(1 run,0 idle,3 finished,4 log full) 1 N(tests) 2 NMAX 3 K(tests per main-loop call) 4 DW(ticks watched) 5 STUCK(ticks without a move = locked)
#  6 NREG 7/8 I(reg index, bit mask) 9/10 J 11/12 L 13 HITS 14 HEARTBEAT 15 magic 16 MODE(1,2,3 flips; 0 = defaults only) 17 log write pointer 18 log end 19 max pause seen
# Table: (addr,default,mask) x NREG, written in order after a downstream reset pulse; the CTRL entry 0x10000 must be last, RX opens after it.
# Log record: 8 words: ri, mi, rj, mj, rl, ml, position, 0x1000d
from arcasm import Asm
EN,N,NMAX,K,DW,STK,NREG,RI,MI,RJ,MJ,RL,ML,HITS,HB,MAGIC,MODE,LP,LE,MXP=[4*i for i in range(20)]
ORIG=0x4fb14; HOOK=0x453c0
def build(code,state,regt):
    a=Asm(code); SAVE=['r%d'%i for i in range(13,24)]
    a.alu('sub','sp','sp',64); a.st('blink','sp',8)
    for i,r in enumerate(SAVE): a.st(r,'sp',12+4*i)
    a.mov('r13',state); a.ld('r0','r13',HB); a.alu('add','r0','r0',1); a.st('r0','r13',HB)
    a.ld('r0','r13',EN); a.cmp('r0',1); a.b('out','ne'); a.ld('r20','r13',K); a.mov('r15',regt); a.ld('r19','r13',NREG)
    a.L('next'); a.ld('r0','r13',N); a.ld('r1','r13',NMAX); a.cmp('r0','r1'); a.b('fin','hs')
    # ---- next combination
    a.ld('r16','r13',MODE); a.cmp('r16',0); a.b('run','eq'); a.cmp('r16',1); a.b('a1','eq'); a.cmp('r16',2); a.b('a2','eq')
    a.ld('r4','r13',RL); a.ld('r5','r13',ML); a.bl('adv'); a.st('r4','r13',RL); a.st('r5','r13',ML); a.cmp('r4','r19'); a.b('run','lo')
    a.L('a2'); a.ld('r4','r13',RJ); a.ld('r5','r13',MJ); a.bl('adv'); a.st('r4','r13',RJ); a.st('r5','r13',MJ); a.cmp('r4','r19'); a.b('a1','hs')
    a.cmp('r16',3); a.b('run','ne'); a.bl('adv'); a.st('r4','r13',RL); a.st('r5','r13',ML); a.cmp('r4','r19'); a.b('run','lo')
    a.L('a1'); a.ld('r4','r13',RI); a.ld('r5','r13',MI); a.bl('adv'); a.st('r4','r13',RI); a.st('r5','r13',MI); a.cmp('r4','r19'); a.b('fin','hs')
    a.cmp('r16',1); a.b('run','eq'); a.bl('adv'); a.st('r4','r13',RJ); a.st('r5','r13',MJ); a.cmp('r4','r19'); a.b('fin','hs')
    a.cmp('r16',2); a.b('run','eq'); a.bl('adv'); a.st('r4','r13',RL); a.st('r5','r13',ML); a.cmp('r4','r19'); a.b('run','lo')
    a.L('fin'); a.mov('r0',3); a.st('r0','r13',EN); a.b('out')
    # ---- one test
    a.L('run'); a.sr(0,0x3f80); a.sr(0,0x10000); a.mov('r0',0x76c); a.sr('r0',0x41); a.mov('r1',2000)
    a.L('rw'); a.lr('r0',0x41); a.cmp('r0',0); a.b('rd','eq'); a.alu('sub','r1','r1',1,True); a.b('rw','ne')
    a.L('rd'); a.ld('r6','r13',RI); a.ld('r7','r13',MI); a.ld('r8','r13',RJ); a.ld('r9','r13',MJ); a.ld('r10','r13',RL); a.ld('r11','r13',ML)
    a.cmp('r16',0); a.b('md','ne'); a.mov('r7',0)
    a.L('md'); a.cmp('r16',1); a.b('m2','hi'); a.mov('r9',0)
    a.L('m2'); a.cmp('r16',2); a.b('m3','hi'); a.mov('r11',0)
    a.L('m3'); a.mov('r14','r15'); a.mov('r17',0)
    a.L('rl'); a.ld('r4','r14',0); a.ld('r5','r14',4)
    a.cmp('r17','r6'); a.b('x1','ne'); a.alu('xor','r5','r5','r7')
    a.L('x1'); a.cmp('r17','r8'); a.b('x2','ne'); a.alu('xor','r5','r5','r9')
    a.L('x2'); a.cmp('r17','r10'); a.b('x3','ne'); a.alu('xor','r5','r5','r11')
    a.L('x3'); a.cmp('r4',0x3f81); a.b('c81','eq'); a.cmp('r4',0x1000a); a.b('sk','eq'); a.alu('sub','r0','r4',0x10000); a.cmp('r0',0x800); a.b('sk','hs'); a.b('wr')
    a.L('c81'); a.alu('and_','r5','r5',0xc); a.alu('or_','r5','r5',0x00275110)      # pin-polarity field is hard-wired here
    a.L('wr'); a.sr('r5','r4')
    a.L('sk'); a.alu('add','r14','r14',12); a.alu('add','r17','r17',1); a.cmp('r17','r19'); a.b('rl','lo')
    a.mov('r0',0x80000000); a.sr('r0',0x3f80)
    a.lr('r1',0x29); a.mov('r2','r1'); a.lr('r3',0x10404); a.mov('r12',0); a.ld('r8','r13',DW); a.ld('r9','r13',STK); a.ld('r10','r13',MXP)
    a.L('wt'); a.lr('r4',0x10404); a.lr('r5',0x29); a.cmp('r4','r3'); a.b('mv','ne')
    a.alu('sub','r0','r5','r2'); a.cmp('r0','r9'); a.b('wd','lo'); a.cmp('r12',0); a.b('hit','ne'); a.b('wd')
    a.L('mv'); a.alu('sub','r0','r5','r2'); a.cmp('r0','r10'); a.b('m5','ls'); a.mov('r10','r0')
    a.L('m5'); a.mov('r3','r4'); a.mov('r2','r5'); a.alu('add','r12','r12',1)
    a.L('wd'); a.alu('sub','r0','r5','r1'); a.cmp('r0','r8'); a.b('wt','lo'); a.b('dn')
    a.L('hit'); a.ld('r0','r13',HITS); a.alu('add','r0','r0',1); a.st('r0','r13',HITS)
    a.ld('r1','r13',LP); a.ld('r2','r13',LE); a.alu('add','r0','r1',32); a.cmp('r0','r2'); a.b('lf','hi')
    for i,o in enumerate((RI,MI,RJ,MJ,RL,ML)): a.ld('r2','r13',o); a.st('r2','r1',4*i)
    a.st('r3','r1',24); a.lr('r2',0x1000d); a.st('r2','r1',28); a.st('r0','r13',LP); a.b('dn')
    a.L('lf'); a.mov('r0',4); a.st('r0','r13',EN); a.b('out')
    a.L('dn'); a.st('r10','r13',MXP); a.ld('r0','r13',N); a.alu('add','r0','r0',1); a.st('r0','r13',N); a.alu('sub','r20','r20',1,True); a.b('next','ne')
    a.L('out')
    for i,r in enumerate(SAVE): a.ld(r,'sp',12+4*i)
    a.ld('blink','sp',8); a.alu('add','sp','sp',64); a.b(ORIG)
    # ---- (r4,r5) -> next set bit of the mask table, r4=NREG when exhausted (uses r0,r1)
    a.L('adv'); a.cmp('r4','r19'); a.b('aend','eq'); a.alu('asl','r5','r5',1); a.cmp('r5',0); a.b('am','ne'); a.alu('add','r4','r4',1); a.mov('r5',1); a.cmp('r4','r19'); a.b('aend','hs')
    a.L('am'); a.alu('asl','r0','r4',3); a.alu('asl','r1','r4',2); a.alu('add','r0','r0','r1'); a.alu('add','r0','r0','r15'); a.ld('r0','r0',8); a.alu('and_',None,'r0','r5',True); a.b('adv','eq'); a.ret()
    a.L('aend'); a.mov('r4','r19'); a.ret()
    return a.link(),a.lab
