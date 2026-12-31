# writes jobs/gate_real.sh (fibre in, laser hard-locked, TX enable off) and jobs/gate_dry.sh (LBT=1: SerDes loopback, generator on, simulated GATE)
import sys,re,hashlib; import os; P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; sys.path[:0]=[P+'firmware',P+'epon']
import mkdelta; from reg import *
B,lo,n,D=mkdelta.table(sync_blocks=188); aux=[x for r in D[:28] for x in r]; ram=[x for r in D[28:] for x in r]+B[lo:lo+n]
md=lambda v:hashlib.md5(''.join('%08x\n'%x for x in v).encode()).hexdigest()
fp='\n'.join('/tmp/fwp %x '%(HI+4*i)+' '.join('%x'%x for x in ram[i:i+20]) for i in range(0,len(ram),20))
tm=re.search(r'want|"\$m" = (\w{32})',open(P+'jobs/tim_tab.sh').read())[1]
s=open(P+'jobs/lock_fifo.sh').read(); i=s.index('# 环回 + PRBS7 + UPC=1，逐位'); j=s.index('# 真光锁定测试'); k0=s.index('# comb NAME RUNS'); k1=s.index('start() {'); s=s.replace('B3=0x00275118; fi','B3=0x00275108; fi'); assert s.count('; wd line')==1; s=s.replace('; wd line','; tc line | cut -d" " -f1-4'); up=s.index('if [ -n "$LBT" ]; then gen 1; rxr; upc1'); up2=s.index('# 锁住后看下游')
head=s[:k0]+s[k1:i]; upl=s[up:up2]
A=lambda k:'%x'%(RS+S[k]); I=lambda k:S[k]//4
base=dict(MODE=0,SHOTS=0,F0=27000,M0=0,HDR=0,OFFS=0,MAXT=0x30000,SEED=0x1357,LOGF=1)
real=dict(base,CLK=0x107a0,MUL=165,BLEN=90,TSOFF=77,LEADMAX=6250,LEADMIN=1000,MAXAGE=20000,MAXREM=62500,RMASK=0x7ff,SIMLEAD=0)
sim=dict(base,CLK=0x29,MUL=33,BLEN=448,TSOFF=384,LEADMAX=31250,LEADMIN=5000,MAXAGE=31250,MAXREM=312500,RMASK=0x1fff,SIMLEAD=167095)
def cf(c):
    v=['0']*len(S)
    for k,x in c.items(): v[S[k]//4]='%x'%x
    return ' '.join(v[:20]),' '.join(v[20:])
fb=[0x55fffe80,0x0180c200,0x0001aabb,0xccddeeff,0x88080002,0,0x09000000,0x230000,0x4b002300]+[0]*7
SAVE='20001 20002 20003 20009 20011 20012 20013 20024 20026 23014 10011 237f0'
def job(dry):
    c=sim if dry else real; a,b=cf(c); arm=2 if dry else 1
    t=r'''[ "$(cat /tmp/tabw.sh /tmp/tabx.sh | md5sum | cut -c1-32)" = @TM@ ] && [ "$(md5sum /tmp/wb | cut -c1-32)" = f368bd1811ec213722db23895a5defdc ] || { echo "CF STOP table files"; exit 1; }
OV=""; for a in @SAVE@; do x=$(g 0x$a,1); OV="$OV $a:${x%% *}"; done; echo "SV$OV"
ra() { timeout 3 /tmp/fwm r $(printf %x $1) $(printf %x $2) | cut -d= -f2; }
rg() { ra $((@RS@)) @NS@ | tr '\n' ' '; }
ws() { timeout 3 /tmp/fwp $1 $2 || { echo "CF STOP state write"; exit 1; }; }
gd() { lk; f=$(g 0x3fe0,1); o=$(osg); echo "GD $1 fe0=$f 3f80=$(g 0x3f80,1)mux=$(/tmp/mmr 0x16310060 | cut -d= -f2) $o upc=$(g 0x3ff8,1)t=$(el)"
 case "$f" in 80010000*|80000000*) ;; *) echo "CF STOP fe0"; exit 1;; esac; case "$o" in *bias=0\ *) ;; *) echo "CF STOP bias"; exit 1;; esac; case "$o" in *rx_los=@LOS@*) ;; *) echo "CF STOP rx_los"; exit 1;; esac; }
# 退出：程序停 -> 先确认回到本地时钟 -> 停上行 -> 其余恢复。时钟没回来就什么都不再碰
fin8() { trap - EXIT; trap '' INT TERM HUP; timeout 3 /tmp/fwp @MODE@ 0; uk=0
 for u in 1 2 3 4 5 6 7 8 9 10; do timeout 3 pon rs 0x3ff8 1 >/dev/null; usleep 100000; uv=$(timeout 3 /tmp/rr -a 0x3ff8,1 | cut -d= -f2); [ "$uv" = 00000001 ] && { uk=1; break; }; sleep 1; done; echo "CF upc back=$uv ok=$uk"
 [ $uk = 1 ] || { echo "CF STOP upc not back, rest left untouched"; return; }
 $W 0x18c40000 0x04000000 $sd0 >/dev/null; p 0x3f80 0; p 0x20000 0; p 0x41 0x4000; usleep 5000; p 0x107a1 0; for z in $OV; do p 0x${z%%:*} 0x${z##*:}; done; p 0x44 0x6d7fc; p 0x45 0x12000; p 0x41 0x12000; p 0x3fc0 0; p 0x10001 0; p 0x3fc2 0x2000
 [ -z "$LBT" ] || { gen 0; lb 0; rxr; }; p 0x3f8f 0; p 0x3f81 0x00275110; start
 echo "CF end t=$(el) mode=$(ra $((@RS@)) 1) boots=$(boots) $(osg) hw=$(hw) lock=$(cat /sys/class/gpio/gpio504/value) 3f80=$(g 0x3f80,2)3f8f=$(g 0x3f8f,1)44=$(g 0x44,2)us=$(g 0x20000,4)upc=$(g 0x3ff8,1)"; }
sd0=0; trap fin8 EXIT; trap 'exit 1' INT TERM HUP; gd start
sd0=$(( 0x$(/tmp/mmr 0x18c40000 | cut -d= -f2) & 0x04000000 )); echo "CF rxen before=$sd0"; [ -z "$LBT" ] || { $W 0x18c40000 0x04000000 0x04000000 >/dev/null; usleep 300000; }
# 上行准备，本地时钟下做完。发送使能 0x3f80 bit30 全程为 0；发送速率字段 [5:4]=0（10G）
p 0x3f81 0x00275100
p 0x20000 0; p 0x3f80 0; p 0x10000 0; p 0x41 0x476c; usleep 2000; p 0x20001 2; p 0x20003 0; p 0x20009 0x210; p 0x20011 0x00480050; p 0x20013 0xa06; p 0x20026 0; p 0x20024 0x1ff; p 0x10011 4; p 0x10000 1; p 0x3f80 0x80000000
p 0x45 0; p 0x41 0x7f000; usleep 3000; p 0x45 0x12000; p 0x20001 2; p 0x20013 0xa06; p 0x20000 0x11; p 0x23014 1; p 0x10011 6; usleep 20000; p 0x237f0 0x1cc
sh /tmp/tabw.sh; sh /tmp/tabx.sh
@FP@
/tmp/fwp @FB@ @FBW@
/tmp/fwp @RS1@ @A@
/tmp/fwp @RS2@ @B@
ck() { m1=$(/tmp/rr -a 0x23a00,1512 | cut -d= -f2 | md5sum | cut -c1-32); b=$((@HI@)); e=$((b+@RL@)); : > /tmp/rt; while [ $b -lt $e ]; do k=$(( (e-b)/4 )); [ $k -gt 64 ] && k=64; ra $b $k >> /tmp/rt; b=$((b+4*k)); done; m2=$(md5sum < /tmp/rt | cut -c1-32)
 echo "CF tables $1 aux=$m1 ram=$m2 t=$(el)"; [ "$m1$m2" = @MD@ ] || { echo "CF STOP tables"; exit 1; }; }
ck before; p 0x20002 0xf; gd prepared; echo "CF 3ffd=$(g 0x3ffd,1)"
@UPL@
lkd() { p 0x3f8f 0x10000000; for ltry in 1 2 3 4; do start; usleep 60000; lv=$(g 0x10404,1); [ -n "$LBT" ] && return 0; [ $((0x$lv & 1)) = 1 ] && return 0; done; echo "CF STOP NOLOCK $lv"; exit 1; }
lkd; p 0x107a1 4; usleep 250000; ck locked; sf=$(g 0x10018,1); sf=${sf%% *}; if [ $((0x$sf & 1)) = 1 ]; then HD=80000001; else HD=80000081; fi; ws @HDR@ $HD
echo "CF sfc=$sf HD=$HD lock=$(g 0x10404,2)mpcp=$(g 0x107a0,1)$(g 0x107a0,1)level=$(g 0x10c0a,1)us=$(g 0x20000,4)3f80=$(g 0x3f80,2)3ffd=$(g 0x3ffd,1)"; gd locked
w8() { x=$(g 0x3fc8,1); echo $((0x${x%% *})); }
frz() { p 0x3fc0 0; p 0x10001 $1; p 0x20002 $2; p 0x3fc2 0x80001fff; p 0x3fc3 0; p 0x3fc0 0x80000000; }
dump() { st=$(( ($1 + 8192) & 8191 )); echo "@@CAP $2"; : > /tmp/dw; k=0; while [ $k -lt $3 ]; do c=$(( $3-k )); [ $c -gt 96 ] && c=96; e=$((8192-((st+k)&8191))); [ $c -gt $e ] && c=$e; /tmp/rr -a $(printf 0x%x $((0x8000+((st+k)&8191)))),$c | cut -d= -f2 > /tmp/dl; cat /tmp/dl >> /tmp/dw; awk '{printf "%s", $1}' /tmp/dl; echo; k=$((k+c)); done; echo "@@CAPEND"; echo "MD $2 $(md5sum /tmp/dw | cut -c1-32)"; }
# 一次：名字 [保存突发]。武装后等程序自己处理一个 GATE；350 ms 没动静就撤下
sh1() { frz 0 0; x1=$(w8); ws @SHOTS@ ${SN:-1}; ws @MODE@ @ARM@; w=0; while [ $w -lt 10 ]; do usleep 25000; w=$((w+1)); [ "$(ra $((@RS@)) 1)" = 00000000 ] && break; done; ws @MODE@ 0; usleep 1000; x2=$(w8); n=$((x2-x1))
 echo "RG $1 words=$n err=$(g 0x20025,1)free=0| $(rg)"; echo "GT $1 $(cut -d' ' -f1 /proc/uptime) $(ra $((@FB2@)) 4 | tr '\n' ' ')lv=$(g 0x10c0a,1)lk=$(g 0x10404,1)$(osg)"; [ -n "$2" ] && [ $n -gt 0 ] && [ $n -lt 1100 ] && dump $((x1&8191)) $1 $n; lk; }
x6() { v=$(ra $((@RS@+4*$1)) 1); echo $(( 0x${v#??} )); }
# 校准：第一次发射量出字时钟计数和本机时间的差，写回 F0
cal() { pd=$(( ($(x6 @iP1@)-$(x6 @iP0@)) & 0xffffff )); [ $pd -ge 1 ] && [ $pd -le 462 ] || { echo "CF STOP cal reading pd=$pd"; exit 1; }; d=$(( ($(x6 @iT1@)-$(x6 @iM@)) & 0xffffff )); [ $d -ge 8388608 ] && d=$((d-16777216)); [ $d -ge -@LMAX@ ] && [ $d -le @DMAX@ ] || { echo "CF STOP cal range d=$d"; exit 1; }; d=$(( d*@MUL@/32 - pd )); F=$(( ($(x6 @iF0@)-d) & 0x1ffff )); echo "CF calib $1 error=$d words newF0=$F"; ws @F0@ $(printf %x $F); }
sh1 cal0; [ $n = 462 ] && [ $(x6 @iFI@) = 1 ] && [ $(x6 @iTM@) = 0 ] || { echo "CF STOP cal0"; exit 1; }; cal a; gd cal
z=0; while [ $z -lt 12 ]; do z=$((z+1)); sh1 a$z 1; done; gd mid
z=0; while [ $z -lt 24 ]; do z=$((z+1)); sh1 r$z; done
# 对照：次数为 0；最小提前量调到不可能满足（应记 LATE）
SN=0; sh1 nshot; SN=1; ws @LEADMIN@ @BIG@; sh1 nlate; ws @LEADMIN@ @LMIN@; sh1 again 1; gd e
'''
    R=dict(TM=tm,SAVE=SAVE,RS='0x%x'%RS,NS=len(S),LOS='1' if dry else '0',MODE=A('MODE'),FP=fp,FB='%x'%FB,FBW=' '.join('%x'%x for x in fb),RS1='%x'%RS,RS2='%x'%(RS+80),A=a,B=b,HI='0x%x'%HI,RL=4*len(ram),MD=md(aux)+md(ram),UPL=upl.rstrip('\n'),HDR=A('HDR'),SHOTS=A('SHOTS'),ARM=arm,FB2='0x%x'%(FB+20),MUL=c['MUL'],F0=A('F0'),LEADMIN=A('LEADMIN'),BIG='%x'%(c['MAXREM']),LMIN='%x'%c['LEADMIN'],LMAX=c['LEADMAX']+50,DMAX=230000 if dry else 46000,iT1=I('T1'),iM=I('M'),iP1=I('P1'),iP0=I('P0'),iF0=I('F0'),iFI=I('C_FIRED'),iTM=I('C_TMO'))
    t=re.sub(r'@(\w+)@(?!@)',lambda m:str(R[m[1]]) if m[1] in R else m[0],t)
    h=head
    if dry: assert h.count('. /tmp/as.lib\n')==1; h=h.replace('. /tmp/as.lib\n','. /tmp/as.lib\nLBT=1\n',1)
    o=h+t; assert '0xc0000000' not in o and not re.search(r'3f80 0x?c',o) and '0x3fe0 ' not in t
    f=P+'jobs/gate_%s.sh'%('dry' if dry else 'real'); open(f,'w').write(o); print(f[-12:],'bytes',len(o),'longest',max(map(len,o.split('\n'))),'left',re.findall(r'@\w+@',o.replace('@@CAP','').replace('@@END','')))
job(True); job(False)
