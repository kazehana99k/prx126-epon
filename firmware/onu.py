# On-chip 10G-EPON registration responder that uses the chip's own EPON upstream path (reg.py is the older way: bursts encoded in software).
#   The chip's own EPON upstream engine does preamble, LLID, FCS and line coding. This program only feeds it:
#   one MAC-control SDU (64-bit entries: high half to MQH, low half to MQL; first entry {octets<<18 | gid<<12, link<<16 | 0x8a37})
#   and one grant (four words to GQ: {valid|source|gid<<16|start>>16, link<<16|start&0xffff, 0, 0}). Link table: entry 0 = broadcast LLID 7ffe (discovery), entry 1 = our LLID.
#   discovery GATE -> REGISTER_REQ (random start in the window) ; REGISTER to our MAC -> store LLID, fill REGISTER_ACK
#   first GATE to our LLID -> REGISTER_ACK ; later GATEs -> REPORT, or once the host frame in DATF
#   (the hardware sends one frame per grant, dt105: the host frame goes out instead of the REPORT; DKIND 2: with the MPCP time stamp written into octets 16..19, else as is)
#   The hardware writes the FCS into octets 60..63 whatever the length (dt102, dt119): a frame is declared as 64 octets, 60 of content and four that the FCS replaces.
#   Host frame: DLEN counts the four FCS octets too (64). Bits XG of DKIND are or-ed into the first grant word of that one burst: grant bit 27 is the only bit
#   that reaches the per-frame marker word in front of the stage that writes the FCS (dt96, dt102, dt106: marker 80xx -> c0xx); DKIND 0x08000001 = host frame with bit 27.
# ST: 0 not registered, 1 LLID known and ACK pending, 2 registered. Every grant costs one SHOT; at 0 the program stops itself.
# The hardware does not fill the MPCP time stamp: it is start + TSOFF, written here.
# Never touches laser, SerDes or clock registers. Aux writes: MQH, MQL, GQ, LINK and LINK+1 (0x2a480, 0x2a481), ECLR (0x2a024, write 1 to clear),
# ATAB+AIX (0x10a00, set to "unused" on deregistration), and whatever the host put into the table WT (see below).
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from arcasm import Asm
FW=16; DW=254; REQF=0x96010; ACKF=REQF+4*FW; REPF=ACKF+4*FW; DATF=REPF+4*FW; FB=0x97510; RS=FB+64
FIFO,LEVEL,TPTR,TIMER=0x10c0b,0x10c0a,0x3fc8,0x29
MQH,MQL,MQFREE,GQ,GQFREE,LINK,ESTAT,ECLR,LOCK=0x2a440,0x2a441,0x2a442,0x2a420,0x2a421,0x2a480,0x2a025,0x2a024,0x10404; ALEV,ALOC,ATAB=0x10c02,0x10c03,0x10a00; AIX=0; MAGIC=0x8a37; XG=0x78fc0000
S={n:4*i for i,n in enumerate('''MODE SHOTS CLK HDR LNK GIDM BLEN TSOFF OFFS LEADMIN MAXAGE MAXREM MAXT RMASK SIMLEAD SEED LOGF
 MACH MACL SYNC LASER GTMO ST LLID REQOUT LASTG DATRDY DKIND DLEN DNEED GID ERRS
 C_FRAME C_OTHER C_FOREIGN C_1G C_OLD C_RANGE C_LATE C_TMO C_REQ C_ACK C_REP C_REG C_DEREG C_NACK C_BADREG C_IDLE C_LOST C_DATA C_SMALL C_FULL C_BADLEN C_HWERR
 T_IN M TS T_GRANT P0 T1 REM KIND FREE BEAT'''.split())}
END=RS+4*len(S); assert DATF+4*DW<=FB and max(S.values())<256 and END<=0x97800 and S['MODE']==0 and S['SHOTS']==4
# pin sampler (LOGF = 2): after the grant is written, read aux register SREG in a tight loop until the MPCP clock is SDUR past the start;
# S_N = reads, S_CNT = reads with (value & SMASK) == 0, S_FIRST / S_LAST = clock at the first / last such read, S_V0 = first value read
EXT=END; X={n:4*i for i,n in enumerate('SREG SMASK SDUR S_CNT S_N S_FIRST S_LAST S_V0 R_N XSHOT LKV C_LK'.split())}; XEND=EXT+4*len(X); assert XEND<=0x97680
# ring of the last 16 received records that are not MAC control (word 0 = 0x55 LLID 0x80, then 60 octets), only for our LLID or the broadcast LLID;
# R_N = number stored so far, slot = R_N mod 16
# LKV = expected value of the block lock word 0x10404 (0 = no check): on any other value, or on any hardware error flag, the program sets MODE 0 at once and counts C_LK
# LOGF != 2: S_CNT = unicast grants seen, S_V0 last / S_FIRST shortest / S_LAST longest grant length
# XSHOT = added to SHOTS when a REGISTER is accepted, so that the first grants after it do not wait for the host
RING=0x96500; NRING=16; assert DATF+4*DW<=RING and RING+64*NRING<=FB
# WT = 8 sets of 4 aux writes; the pass that accepts REGISTER number n does set n mod 8: {address (0 = end of set), base, shift}: value = base | LLID<<shift, shift >= 32: base alone.
# The upstream link table entry 1 gets the LLID in the same pass.
# LLOG = first 64 records after the first request, discovery GATEs left out: {LLID<<16 | free places in the grant queue, record words 4 and 6, arrival time}
# LGN = number, LASTL = last assigned LLID, REGW = its REGISTER words 6, 7, DHOLD != 0: discovery GATEs are not answered (counted late)
WT=0x97680; NSET=8; NWT=4; LLOG=0x96900; NLOG=64; LLIM=24; MISC=LLOG+16*NLOG; LGN,LASTL,REGW,DHOLD=MISC,MISC+4,MISC+8,MISC+16; WEND=WT+12*NWT*NSET; assert XEND<=WT and WEND<=0x97800 and RING+64*NRING<=LLOG and MISC+20<=0x97350
# Line watcher (SCN != 0): with the tap 0x10001 = 0x4000 the trace buffer holds the plain XGMII words in front of the receive MAC (dt230). At the end of every pass the
# program follows the writer for SCN core ticks, looks at every 16th word and classifies each frame it meets by ethertype.
# SCN, then counters: +4 8808, +8 8809, +12 other, +16 frames kept in CAP, +20 no start found; CAP = first 12 other frames, 32 words each, from the word before the start word. The two 32-bit words of each 64-bit pair come second one first (dt236); the first octet on the line is in bits 7:0 of a word (dt233): start = 55 d5 55 fb, ethertype 88e5 = low half e588
# TAP = which point the watcher is built for (ONUTAP=4000 or 2000, default 2000 = the image on the stick; 0x2000 is in front of the XGMII stage, so frames the chip drops there are still seen)
TAP=int(os.environ.get('ONUTAP','2000'),16); assert TAP in (0x4000,0x2000)
SCN=MISC+20; CAP=0x96d40; NCAP=12; TBUF=0x8000; assert SCN+24<=CAP and CAP+128*NCAP<=0x97350
# ALLOC_FIFO (firmware name; level in words 0x10c02, data 0x10c03): the hardware puts the grants of unicast GATEs here, not into 0x10c0b (dt202, real light):
# two words per grant {start time, length<<16 | index in the table 0x10a00 <<8 | 01} (dt202: 009a0101 with entry 1, dt219: 009a0001 with entry 0). The LLID must be in that table (0x10a00+AIX = LLID, bit 31 = unused); the index is also the sub-interface number the hardware puts into the special tag of received frames (dt213): 0 = gem-omci.
# One grant is answered per pass; without a registration, or with another index, up to 8 are thrown away. The first LLIM log places may go to grants: {0xaf000000 | level, word, word, MPCP time}
def build(code,nxt):
    a=Asm(code); SV=['r%d'%i for i in range(13,26)]; g=lambda r,n:a.ld(r,'r13',S[n]); p=lambda r,n:a.st(r,'r13',S[n]); al=a.alu
    def lr(r,x): a.lr(r,x); a.mov('r0','r0') if r!='r0' else a.mov('r1','r1'); a.mov('r2','r2') if r!='r2' else a.mov('r1','r1')
    def cnt(n): g('r0',n); al('add','r0','r0',1); p('r0',n)
    def setv(n,v): a.mov('r0',v); p('r0',n)
    def clk(r):   # the first read after a register switch can be stale: read twice
        g('r3','CLK')
        for _ in range(2): a.lr(r,'r3'); a.mov('r1','r1'); a.mov('r2','r2')
    def ifeq(r,v,l): a.cmp(r,v); a.b(l,'eq')
    def ifne(r,v,l): a.cmp(r,v); a.b(l,'ne')
    al('sub','sp','sp',72); a.st('blink','sp',8)
    for i,r in enumerate(SV): a.st(r,'sp',12+4*i)
    a.mov('r13',RS); cnt('BEAT'); g('r0','MODE'); ifeq('r0',0,'out'); ifeq('r0',2,'sim'); ifne('r0',1,'out')
    # --- hardware error status: collect, count, clear
    lr('r4',ESTAT); lr('r4',ESTAT); ifeq('r4',0,'sup'); g('r5','ERRS'); al('or_','r5','r5','r4'); p('r5','ERRS'); cnt('C_HWERR'); a.sr('r4',ECLR); a.mov('r7',EXT); a.ld('r5','r7',X['LKV']); ifne('r5',0,'lkbad')
    # --- link supervision: no GATE for our LLID for GTMO ticks
    a.L('sup'); a.mov('r7',EXT); a.ld('r5','r7',X['LKV']); ifeq('r5',0,'nolk'); lr('r4',LOCK); lr('r4',LOCK); a.cmp('r4','r5'); a.b('nolk','eq')
    a.L('lkbad'); a.ld('r4','r7',X['C_LK']); al('add','r4','r4',1); a.st('r4','r7',X['C_LK']); setv('MODE',0); a.b('out')
    a.L('nolk'); a.mov('r9',8)
    a.L('al'); lr('r4',ALEV); lr('r4',ALEV); al('and_','r4','r4',0xff); a.cmp('r4',2); a.b('alx','lo'); lr('r10',ALOC); lr('r11',ALOC); a.mov('r7',LGN); a.ld('r5','r7',0); a.cmp('r5',LLIM); a.b('aln','hs')
    al('asl','r8','r5',4); al('add','r8','r8',LLOG); al('add','r5','r5',1); a.st('r5','r7',0); al('or_','r4','r4',0xaf000000); a.st('r4','r8',0); a.st('r10','r8',4); a.st('r11','r8',8); clk('r4'); a.st('r4','r8',12)
    a.L('aln'); g('r4','ST'); ifeq('r4',0,'alz'); al('lsr','r4','r11',8); al('and_','r4','r4',0xff); ifne('r4',AIX,'alz')
    al('lsr','r6','r11',16); al('asl','r12','r10',24); al('asl','r6','r6',8); al('or_','r12','r12','r6'); al('lsr','r11','r10',8); al('or_','r11','r11',0x01000000); clk('r20'); g('r9','LLID'); a.mov('r5',1); a.b('ugate')
    a.L('alz'); al('sub','r9','r9',1,True); a.b('al','ne')
    a.L('alx'); g('r4','ST'); ifeq('r4',0,'rx'); clk('r5'); g('r6','LASTG'); al('sub','r5','r5','r6'); g('r6','GTMO'); a.cmp('r5','r6'); a.b('rx','ls'); cnt('C_LOST'); a.b('drop')
    # --- one frame from the receive queue
    a.L('rx'); lr('r4',LEVEL); lr('r4',LEVEL); al('and_','r4','r4',0x1ff); a.cmp('r4',16); a.b('out','lo')
    lr('r4',FIFO); al('lsr','r5','r4',24); ifne('r5',0x55,'other')
    a.mov('r6',FB); a.st('r4','r6',0); a.mov('r7',15)
    a.L('pop'); al('add','r6','r6',4); lr('r4',FIFO); a.st('r4','r6',0); al('sub','r7','r7',1,True); a.b('pop','ne')
    clk('r20'); a.b('parse')
    # --- simulated frame: the host fills FB; time stamp and (GATE only) start are set here
    a.L('sim'); setv('MODE',0); a.mov('r6',FB); clk('r20'); a.st('r20','r6',20); a.ld('r4','r6',16); ifne('r4',0x88080002,'parse'); g('r5','SIMLEAD'); al('add','r5','r5','r20')
    a.ld('r4','r6',24); al('and_','r4','r4',0xff000000); al('lsr','r7','r5',8); al('or_','r4','r4','r7'); a.st('r4','r6',24)
    a.ld('r4','r6',28); al('and_','r4','r4',0x00ffffff); al('asl','r7','r5',24); al('or_','r4','r4','r7'); a.st('r4','r6',28)
    # --- which frame is it.  r9 LLID, r11 word 6, r12 word 7, r20 arrival time
    a.L('parse'); p('r20','T_IN'); cnt('C_FRAME'); a.mov('r6',FB); a.ld('r9','r6',0); al('lsr','r9','r9',8); al('and_','r9','r9',0x7fff)
    a.ld('r11','r6',24); a.ld('r12','r6',28); a.ld('r10','r6',16)
    g('r4','C_REQ'); ifeq('r4',0,'nolg'); ifne('r9',0x7ffe,'lgk'); ifeq('r10',0x88080002,'nolg'); a.L('lgk'); a.mov('r7',LGN); a.ld('r5','r7',0); a.cmp('r5',NLOG); a.b('nolg','hs'); al('asl','r8','r5',4); al('add','r8','r8',LLOG); al('add','r5','r5',1); a.st('r5','r7',0)
    lr('r4',GQFREE); lr('r4',GQFREE); al('lsr','r4','r4',16); al('asl','r5','r9',16); al('or_','r4','r4','r5'); a.st('r4','r8',0); a.st('r10','r8',4); a.st('r11','r8',8); a.st('r20','r8',12); a.L('nolg')
    al('lsr','r4','r10',16); ifeq('r4',0x8808,'mac'); ifeq('r9',0x7ffe,'keep'); g('r5','ST'); ifeq('r5',0,'other'); g('r5','LLID'); a.cmp('r9','r5'); a.b('other','ne')
    a.L('keep'); a.mov('r7',EXT); a.ld('r5','r7',X['R_N']); al('and_','r8','r5',NRING-1); al('asl','r8','r8',6); al('add','r8','r8',RING); a.mov('r7',16)
    a.L('kc'); a.ld('r4','r6',0); a.st('r4','r8',0); al('add','r6','r6',4); al('add','r8','r8',4); al('sub','r7','r7',1,True); a.b('kc','ne')
    a.mov('r7',EXT); al('add','r5','r5',1); a.st('r5','r7',X['R_N']); a.b('other')
    a.L('mac'); ifeq('r10',0x88080002,'known'); ifne('r10',0x88080005,'other')
    a.L('known'); a.ld('r5','r6',20); al('sub','r5','r20','r5'); g('r7','MAXAGE'); a.cmp('r5','r7'); a.b('old','hi')
    ifeq('r10',0x88080005,'register')
    al('lsr','r5','r11',24); al('and_','r7','r5',8); ifeq('r7',0,'ugate')
    # --- discovery GATE.  Frame to send: r10 address, r8 octets, r16 1 = time stamped; r15 LLID and r17 index for the link table
    ifne('r5',9,'other'); ifne('r9',0x7ffe,'other'); a.ld('r4','r6',4); ifne('r4',0x0180c200,'other')
    a.ld('r7','r6',32); al('and_','r7','r7',0x2200); ifne('r7',0x2200,'oneg')          # 10G window open and 10G receiver present
    g('r4','ST'); ifne('r4',0,'out'); a.mov('r4',DHOLD); a.ld('r4','r4',0); ifne('r4',0,'late'); a.mov('r18',0); a.mov('r10',REQF); a.mov('r15',0x7ffe); a.mov('r17',0); a.b('one')
    # --- GATE for one LLID: only ours counts, only the first grant is used
    a.L('ugate'); g('r4','ST'); ifeq('r4',0,'foreign'); g('r7','LLID'); a.cmp('r9','r7'); a.b('foreign','ne'); p('r20','LASTG')
    al('and_','r5','r5',7); ifeq('r5',0,'idle'); a.mov('r15','r7'); a.mov('r17',1); al('lsr','r24','r12',8); al('and_','r24','r24',0xffff)      # r24 grant length
    a.mov('r3',EXT); a.st('r24','r3',X['S_V0']); a.ld('r0','r3',X['S_CNT']); al('add','r0','r0',1); a.st('r0','r3',X['S_CNT']); ifeq('r0',1,'gm0'); a.ld('r0','r3',X['S_FIRST']); a.cmp('r24','r0'); a.b('gm1','hs')
    a.L('gm0'); a.st('r24','r3',X['S_FIRST']); a.L('gm1'); a.ld('r0','r3',X['S_LAST']); a.cmp('r0','r24'); a.b('gm2','hs'); a.st('r24','r3',X['S_LAST']); a.L('gm2')
    a.mov('r18','r4'); a.mov('r10',ACKF); ifeq('r4',1,'one')
    a.mov('r10',REPF); g('r4','DATRDY'); a.cmp('r4','r7'); a.b('one','ne')
    g('r19','DLEN'); al('sub','r5','r19',64); a.cmp('r5',4*DW-8-64); a.b('badlen','hi')                # host frame: 64..1008 octets (127 entries of 8 after the first)
    g('r5','DNEED'); a.cmp('r24','r5'); a.b('fits','hs'); cnt('C_SMALL'); a.b('one')                    # grant too short for the host frame: plain REPORT, the frame waits
    a.L('fits'); a.mov('r18',3); a.mov('r10',DATF); a.mov('r8','r19'); g('r4','DKIND'); al('and_','r4','r4',0xff); a.mov('r16',0); ifne('r4',2,'al1'); a.mov('r16',1); a.L('al1'); g('r23','DNEED'); a.b('grant')
    a.L('one'); a.mov('r8',64); a.mov('r16',1); g('r23','BLEN')
    # --- grant window -> start r21.  r23 = ticks this burst needs
    a.L('grant'); p('r18','KIND'); al('asl','r4','r11',8); al('lsr','r5','r12',24); al('or_','r21','r4','r5')
    al('lsr','r7','r12',8); al('and_','r7','r7',0xffff); al('sub','r22','r7','r23'); a.cmp('r22',0); a.b('range','lt'); ifne('r18',0,'pos')
    a.cmp('r22',32); a.b('range','lt'); lr('r4',TIMER); g('r5','SEED'); al('add','r4','r4','r5'); al('lsr','r5','r4',7); al('xor','r4','r4','r5'); al('add','r5','r4','r20'); p('r5','SEED')
    g('r5','RMASK'); al('and_','r4','r4','r5'); al('and_','r4','r4',0x7ff); a.L('mod'); a.cmp('r4','r22'); a.b('modx','lo'); al('sub','r4','r4','r22'); a.b('mod'); a.L('modx'); al('add','r21','r21','r4')
    a.L('pos'); g('r5','OFFS'); al('add','r21','r21','r5'); p('r21','M'); g('r5','TSOFF'); al('add','r14','r21','r5'); p('r14','TS')
    clk('r4'); p('r4','T_GRANT'); al('sub','r5','r21','r4'); p('r5','REM'); g('r7','LEADMIN'); a.cmp('r5','r7'); a.b('late','lt'); g('r7','MAXREM'); a.cmp('r5','r7'); a.b('range','gt')
    g('r0','SHOTS'); ifeq('r0',0,'stop')
    # --- room in both queues: 1 + ceil(octets/8) entries per frame, four words per grant
    al('add','r4','r8',15); al('lsr','r4','r4',3); lr('r5',MQFREE); lr('r5',MQFREE); al('lsr','r5','r5',16); al('and_','r5','r5',0x1ff); p('r5','FREE'); a.cmp('r5','r4'); a.b('full','lo')
    lr('r5',GQFREE); lr('r5',GQFREE); al('lsr','r5','r5',16); al('and_','r5','r5',0x1ff); a.cmp('r5',4); a.b('full','lo')
    # --- link table, then the frames, then the grant
    g('r4','LNK'); al('or_','r4','r4','r15'); al('add','r5','r17',LINK); a.sr('r4','r5'); g('r25','GID'); lr('r6',TPTR); lr('r6',TPTR); p('r6','P0')
    al('asl','r4','r8',18); al('asl','r5','r25',12); al('or_','r4','r4','r5'); a.sr('r4',MQH); al('asl','r4','r17',16); al('or_','r4','r4',MAGIC); a.sr('r4',MQL)
    al('add','r7','r8',7); al('lsr','r7','r7',3); a.mov('r6',0)
    a.L('pe'); a.ld('r4','r10',0); a.ld('r5','r10',4); ifeq('r16',0,'ps'); ifne('r6',2,'ps'); a.mov('r4','r14')
    a.L('ps'); a.sr('r4',MQH); a.sr('r5',MQL); al('add','r10','r10',8); al('add','r6','r6',1); a.cmp('r6','r7'); a.b('pe','lo')
    g('r4','HDR'); ifne('r18',3,'nx'); g('r5','DKIND'); al('and_','r5','r5',XG); al('or_','r4','r4','r5'); a.L('nx'); al('asl','r5','r25',16); al('or_','r4','r4','r5'); al('lsr','r5','r21',16); al('or_','r4','r4','r5'); a.sr('r4',GQ)
    al('and_','r5','r21',0xffff); al('asl','r6','r17',16); al('or_','r5','r5','r6'); a.sr('r5',GQ); a.sr(0,GQ); a.sr(0,GQ)
    al('add','r25','r25',1); g('r4','GIDM'); al('and_','r25','r25','r4'); p('r25','GID')
    g('r0','SHOTS'); al('sub','r0','r0',1); p('r0','SHOTS'); ifne('r0',0,'more'); p('r0','MODE')
    a.L('more'); ifeq('r18',0,'was0'); ifeq('r18',1,'was1'); ifeq('r18',3,'was3'); cnt('C_REP'); a.b('lg')
    a.L('was3'); cnt('C_DATA'); setv('DATRDY',0); a.b('lg')
    a.L('was0'); cnt('C_REQ'); setv('REQOUT',1); a.b('lg')
    a.L('was1'); cnt('C_ACK'); setv('ST',2)
    # --- optional self check: when does the trace pointer move (the host arms the trace on an upstream tap)
    a.L('lg'); g('r0','LOGF'); ifeq('r0',0,'out'); ifeq('r0',2,'smp'); g('r6','P0'); g('r25','MAXT'); al('and_','r25','r25',0xfffff); lr('r19',TIMER)
    a.L('lw'); lr('r5',TPTR); lr('r5',TPTR); clk('r4'); a.cmp('r5','r6'); a.b('lgx','ne'); lr('r7',TIMER); al('sub','r7','r7','r19'); a.cmp('r7','r25'); a.b('lw','lo'); a.b('tmo')
    a.L('lgx'); p('r4','T1'); a.b('out')
    # --- pin sampler
    a.L('smp'); a.mov('r22',EXT); a.ld('r17','r22',X['SREG']); a.ld('r24','r22',X['SMASK']); a.ld('r23','r22',X['SDUR']); g('r25','MAXT'); al('and_','r25','r25',0xfffff); lr('r19',TIMER)
    a.mov('r14',0); a.mov('r15',0); a.mov('r16',0); a.mov('r18',0); a.mov('r9',0)
    a.L('sl'); a.lr('r5','r17'); a.mov('r1','r1'); a.mov('r2','r2'); a.lr('r5','r17'); a.mov('r1','r1'); a.mov('r2','r2'); clk('r4'); ifne('r15',0,'s1'); a.st('r5','r22',X['S_V0'])
    a.L('s1'); al('add','r15','r15',1); al('and_','r6','r5','r24'); ifne('r6',0,'sn'); al('add','r14','r14',1); ifne('r14',1,'s2'); a.mov('r16','r4'); a.L('s2'); a.mov('r18','r4')
    a.L('sn'); al('sub','r6','r4','r21'); a.cmp('r6','r23'); a.b('sx','ge'); lr('r7',TIMER); al('sub','r7','r7','r19'); a.cmp('r7','r25'); a.b('sl','lo'); a.mov('r9',1)
    a.L('sx'); a.st('r14','r22',X['S_CNT']); a.st('r15','r22',X['S_N']); a.st('r16','r22',X['S_FIRST']); a.st('r18','r22',X['S_LAST']); ifne('r9',0,'tmo'); a.b('out')
    # --- REGISTER: LLID(16) flags(8) sync(16) echoed grants(8) laser on(8) laser off(8)
    a.L('register'); ifeq('r9',0x7ffe,'regb'); g('r4','LLID'); a.cmp('r9','r4'); a.b('foreign','ne'); al('lsr','r5','r11',8); al('and_','r5','r5',0xff); ifeq('r5',3,'badreg'); a.L('regb'); a.ld('r4','r6',4); g('r5','MACH'); a.cmp('r4','r5'); a.b('foreign','ne'); a.ld('r4','r6',8); al('lsr','r4','r4',16); g('r5','MACL'); a.cmp('r4','r5'); a.b('foreign','ne')
    al('lsr','r5','r11',8); al('and_','r5','r5',0xff); ifeq('r5',1,'dereg'); ifeq('r5',2,'dereg'); ifeq('r5',4,'nack'); ifne('r5',3,'badreg')
    g('r4','ST'); ifeq('r4',2,'other'); g('r4','REQOUT'); ifne('r4',1,'badreg')                    # an answer we did not ask for
    al('and_','r4','r11',0xff); al('asl','r4','r4',8); al('lsr','r5','r12',24); al('or_','r14','r4','r5'); g('r5','SYNC'); a.cmp('r14','r5'); a.b('badreg','ne')
    g('r7','LASER'); al('lsr','r4','r12',8); al('and_','r4','r4',0xff); a.cmp('r4','r7'); a.b('badreg','hi'); al('and_','r4','r12',0xff); a.cmp('r4','r7'); a.b('badreg','hi')
    al('lsr','r21','r11',16); al('and_','r21','r21',0x7fff); ifeq('r21',0,'badreg'); a.cmp('r21',0x7ffe); a.b('badreg','hs')
    # REGISTER_ACK octets 20..24: flags 1, echoed LLID, echoed sync time
    a.mov('r7',ACKF); al('asl','r4','r21',8); al('lsr','r5','r14',8); al('or_','r4','r4','r5'); al('or_','r4','r4',0x01000000); a.st('r4','r7',20); al('asl','r4','r14',24); a.st('r4','r7',24)
    a.mov('r7',LASTL); a.st('r21','r7',0); a.st('r11','r7',4); a.st('r12','r7',8); al('or_','r4','r21',0x10000); a.sr('r4',LINK+1)
    g('r5','C_REG'); al('and_','r5','r5',NSET-1); al('asl','r7','r5',5); al('asl','r5','r5',4); al('add','r7','r7','r5'); al('add','r7','r7',WT); a.mov('r8',NWT)
    a.L('wt'); a.ld('r5','r7',0); ifeq('r5',0,'wtx'); a.ld('r4','r7',4); a.ld('r6','r7',8); a.cmp('r6',32); a.b('wts','hs'); al('asl','r6','r21','r6'); al('or_','r4','r4','r6')
    a.L('wts'); a.sr('r4','r5'); al('add','r7','r7',12); al('sub','r8','r8',1,True); a.b('wt','ne'); a.L('wtx')
    p('r21','LLID'); setv('DATRDY',0); p('r20','LASTG'); setv('ST',1); cnt('C_REG'); a.mov('r7',EXT); a.ld('r5','r7',X['XSHOT']); g('r4','SHOTS'); al('add','r4','r4','r5'); p('r4','SHOTS'); a.b('out')
    a.L('nack'); cnt('C_NACK'); setv('MODE',0); a.b('drop')                                          # refused: do not keep asking, let the host decide
    a.L('dereg'); cnt('C_DEREG')
    a.L('drop'); a.mov('r4',0x80000000); a.sr('r4',ATAB+AIX); a.sr(0,LINK+1); setv('ST',0); setv('DATRDY',0); setv('LLID',0); setv('REQOUT',0); a.b('out')
    for l,c in (('other','C_OTHER'),('foreign','C_FOREIGN'),('oneg','C_1G'),('old','C_OLD'),('range','C_RANGE'),('late','C_LATE'),('tmo','C_TMO'),('badreg','C_BADREG'),('idle','C_IDLE'),('full','C_FULL')): a.L(l); cnt(c); a.b('out')
    a.L('stop'); setv('MODE',0); a.b('out')
    a.L('badlen'); cnt('C_BADLEN'); setv('DATRDY',0); a.b('one')                                       # the grant still carries a REPORT
    a.L('out'); a.mov('r13',RS); g('r4','MODE'); ifne('r4',1,'fin'); a.mov('r14',SCN); a.ld('r15','r14',0); ifeq('r15',0,'fin')
    if TAP==0x4000:
        a.mov('r16',TBUF); a.mov('r17',0x07070707); lr('r18',TIMER); lr('r19',TPTR); lr('r19',TPTR); al('and_','r19','r19',0x1fff)
        def tb(r,p): al('add','r6',p,'r16'); a.lr(r,'r6'); a.mov('r1','r1'); a.mov('r2','r2')
        a.L('so'); lr('r4',TIMER); al('sub','r4','r4','r18'); a.cmp('r4','r15'); a.b('fin','hs'); lr('r5',TPTR); al('sub','r5','r5','r19'); al('and_','r5','r5',0x1fff); al('lsr','r5','r5',5); ifeq('r5',0,'so')
        a.mov('r4',8192); al('sub','r4','r4','r19'); al('lsr','r4','r4',5); ifeq('r4',0,'sw'); a.cmp('r5','r4'); a.b('sq','ls'); a.mov('r5','r4')      # pairs up to the end of the buffer
        a.L('sq'); al('add','r6','r19','r16')
        a.L('si'); a.lr('r7','r6'); al('add','r6','r6',16); a.lr('r8','r6'); al('add','r6','r6',16); a.cmp('r7','r17'); a.b('h1','ne'); a.cmp('r8','r17'); a.b('h2','ne'); al('sub','r5','r5',1,True); a.b('si','ne')
        al('sub','r19','r6','r16'); al('and_','r19','r19',0x1fff); a.b('so')
        a.L('sw'); tb('r7','r19'); a.cmp('r7','r17'); a.b('hit','ne'); al('add','r19','r19',16); al('and_','r19','r19',0x1fff); a.b('so')                      # fewer than 32 words left before the wrap
        a.L('h1'); al('sub','r6','r6',16)
        a.L('h2'); al('sub','r19','r6','r16'); al('sub','r19','r19',16); al('and_','r19','r19',0x1fff)
        a.L('hit'); a.mov('r8',42); al('add','r19','r19',1); al('and_','r19','r19',0x1fff)      # the word in front of the start word belongs to the frame too
        a.L('hb'); tb('r7','r19'); al('and_','r9','r7',0xffff); ifeq('r9',0x55fb,'hs'); al('sub','r19','r19',1); al('and_','r19','r19',0x1fff); al('sub','r8','r8',1,True); a.b('hb','ne')
        al('add','r19','r19',56); al('and_','r19','r19',0x1fff); a.mov('r9',20); a.b('hc')
        a.L('hs'); lr('r5',TPTR); al('sub','r5','r5','r19'); al('and_','r5','r5',0x1fff); a.cmp('r5',48); a.b('hs','lo')
        al('add','r8','r19',1); al('and_','r8','r8',0x1fff); tb('r7','r8'); al('add','r8','r8',2); a.cmp('r7','r17'); a.b('ht','ne'); al('add','r8','r8',4)          # start in the first half of a pair: ethertype word at +7, else +3
        a.L('ht'); al('and_','r8','r8',0x1fff); tb('r7','r8'); al('and_','r7','r7',0xffff); a.mov('r9',4); ifeq('r7',0x0888,'hn'); a.mov('r9',8); ifeq('r7',0x0988,'hn'); a.mov('r9',12)
        a.ld('r5','r14',16); a.cmp('r5',NCAP); a.b('hn','hs'); al('add','r4','r5',1); a.st('r4','r14',16); al('asl','r5','r5',7); al('add','r5','r5',CAP); al('sub','r8','r19',1); al('and_','r8','r8',0x1fff); a.mov('r4',32)
        a.L('hy'); tb('r7','r8'); a.st('r7','r5',0); al('add','r5','r5',4); al('add','r8','r8',1); al('and_','r8','r8',0x1fff); al('sub','r4','r4',1,True); a.b('hy','ne')
        a.L('hn'); al('add','r8','r14','r9'); a.ld('r4','r8',0); al('add','r4','r4',1); a.st('r4','r8',0); al('add','r19','r19',18); a.mov('r8',400)                    # then on to the end of this frame
        a.L('he'); al('and_','r19','r19',0x1fff); tb('r7','r19'); a.cmp('r7','r17'); a.b('hz','eq'); al('and_','r9','r7',0xffff); ifeq('r9',0x55fb,'hs'); al('add','r19','r19',1); al('sub','r8','r8',1,True); a.b('he','ne'); a.b('so')
        a.L('hz'); al('add','r19','r19',2); al('and_','r19','r19',0x1fff); a.b('so')      # an idle word can come before the last data word of its pair
        a.L('hc'); al('add','r8','r14','r9'); a.ld('r4','r8',0); al('add','r4','r4',1); a.st('r4','r8',0); a.b('so')
    else:          # TAP 0x2000: descrambled 64b/66b blocks, two words each: {payload[29:0], sync[1:0]} and payload[61:30] (the last two payload bits are not shown). Idle = 79 0, start = low ten bits 1e1 (type 78) or 0cd (type 33)
        a.mov('r16',TBUF); a.mov('r17',0x79); lr('r18',TIMER); lr('r19',TPTR); lr('r19',TPTR); al('and_','r19','r19',0x1ffe)
        def tb(r,p): al('add','r6',p,'r16'); a.lr(r,'r6'); a.mov('r1','r1'); a.mov('r2','r2')
        al('add','r4','r19',1); tb('r7','r4'); a.cmp('r7','r17'); a.b('so','ne'); a.mov('r19','r4')        # the low words may be the odd ones
        a.L('so'); lr('r4',TIMER); al('sub','r4','r4','r18'); a.cmp('r4','r15'); a.b('fin','hs'); lr('r5',TPTR); al('sub','r5','r5','r19'); al('and_','r5','r5',0x1fff); al('lsr','r5','r5',5); ifeq('r5',0,'so')
        a.mov('r4',8192); al('sub','r4','r4','r19'); al('lsr','r4','r4',5); ifeq('r4',0,'sw'); a.cmp('r5','r4'); a.b('sq','ls'); a.mov('r5','r4')
        a.L('sq'); al('add','r6','r19','r16')
        a.L('si'); a.lr('r7','r6'); al('add','r6','r6',16); a.lr('r8','r6'); al('add','r6','r6',16); a.cmp('r7','r17'); a.b('h1','ne'); a.cmp('r8','r17'); a.b('h2','ne'); al('sub','r5','r5',1,True); a.b('si','ne')
        al('sub','r19','r6','r16'); al('and_','r19','r19',0x1fff); a.b('so')
        a.L('sw'); tb('r7','r19'); a.cmp('r7','r17'); a.b('hit','ne'); al('add','r19','r19',16); al('and_','r19','r19',0x1fff); a.b('so')
        a.L('h1'); al('sub','r6','r6',16)
        a.L('h2'); al('sub','r19','r6','r16'); al('sub','r19','r19',16); al('and_','r19','r19',0x1fff)
        a.L('hit'); a.mov('r8',21)
        a.L('hb'); tb('r7','r19'); al('and_','r9','r7',0x3ff); ifeq('r9',0x1e1,'hs'); ifeq('r9',0xcd,'hs'); al('sub','r19','r19',2); al('and_','r19','r19',0x1fff); al('sub','r8','r8',1,True); a.b('hb','ne')
        al('add','r19','r19',32); al('and_','r19','r19',0x1fff); a.mov('r9',20); a.b('hk')        # no start: kept too, from 11 words in front of the word that was not idle
        a.L('hs'); lr('r5',TPTR); al('sub','r5','r5','r19'); al('and_','r5','r5',0x1fff); a.cmp('r5',48); a.b('hs','lo'); a.mov('r4',3)
        # ethertype: octets 4, 5 of the second block after a type 78 start (high word, before or after the low one), octets 0, 1 of the third block after a type 33 start: words +3, +5, +6
        a.L('ht'); al('add','r8','r19','r4'); al('and_','r8','r8',0x1fff); tb('r7','r8'); al('lsr','r7','r7',2); al('and_','r7','r7',0xffff); a.mov('r9',4); ifeq('r7',0x0888,'hn'); a.mov('r9',8); ifeq('r7',0x0988,'hn'); al('add','r4','r4',1); a.cmp('r4',7); a.b('ht','lo'); a.mov('r9',12)
        a.L('hk'); a.ld('r5','r14',16); a.cmp('r5',NCAP); a.b('hn','hs'); al('add','r4','r5',1); a.st('r4','r14',16); al('asl','r5','r5',7); al('add','r5','r5',CAP); al('sub','r8','r19',1); al('and_','r8','r8',0x1fff); a.mov('r4',32)
        a.L('hy'); tb('r7','r8'); a.st('r7','r5',0); al('add','r5','r5',4); al('add','r8','r8',1); al('and_','r8','r8',0x1fff); al('sub','r4','r4',1,True); a.b('hy','ne')
        a.L('hn'); al('add','r8','r14','r9'); a.ld('r4','r8',0); al('add','r4','r4',1); a.st('r4','r8',0); al('add','r19','r19',18); a.mov('r8',400)
        a.L('he'); al('and_','r19','r19',0x1fff); tb('r7','r19'); a.cmp('r7','r17'); a.b('so','eq'); al('and_','r9','r7',0x3ff); ifeq('r9',0x1e1,'hs'); ifeq('r9',0xcd,'hs'); al('add','r19','r19',2); al('sub','r8','r8',1,True); a.b('he','ne'); a.b('so')
    a.L('fin')
    for i,r in enumerate(SV): a.ld(r,'sp',12+4*i)
    a.ld('blink','sp',8); al('add','sp','sp',72); a.b(nxt)
    return a.link(),a.lab
if __name__=='__main__': w,_=build(0x4a880,0x4fb14); print('code words',len(w),'end %x'%(0x4a880+4*len(w)),'limit 4ba00  state words',len(S),'ram end %x'%XEND)
