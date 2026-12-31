# writes jobs/tim2.sh: loads tables, then runs reg.py in simulated-GATE mode in SerDes loopback and logs timing + burst contents
import sys,hashlib; import os; P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; sys.path[:0]=[P+'firmware',P+'epon']
import mkdelta; from reg import *
B,lo,n,D=mkdelta.table(sync_blocks=188); aux=[x for r in D[:28] for x in r]; ram=[x for r in D[28:] for x in r]+B[lo:lo+n]
md=lambda v:hashlib.md5(''.join('%08x\n'%x for x in v).encode()).hexdigest()
h=open(P+'jobs/raw11.sh').read(); h=h[:h.index('txd txq1; txd txq2')]; i=h.index('ldw() {\n'); j=h.index('\n}\n',i); ldw=h[i+8:j]; h=h[:i]+'ldw() { sh /tmp/tabw.sh; }'+h[j+2:]
k='trap fin EXIT; gd start'; assert h.count(k)==1; h=h.replace(k,"trap fin EXIT; trap 'exit 1' INT TERM HUP; gd start")
wb='\n'.join('/tmp/wb '+' '.join('%x %x'%(AUXT+i+j,x) for j,x in enumerate(aux[i:i+20])) for i in range(0,len(aux),20))
fp='\n'.join('/tmp/fwp %x '%(HI+4*i)+' '.join('%x'%x for x in ram[i:i+20]) for i in range(0,len(ram),20))
fb=[0x55fffe80,0x0180c200,0x0001aabb,0xccddeeff,0x88080002,0,0x09000000,0x230000,0x4b002300]+[0]*7
cfg=dict(MODE=0,SHOTS=0,CLK=0x29,MUL=32,F0=27000,M0=0,HDR='$HD',BLEN=460,TSOFF=396,OFFS=0,LEADMAX=31250,LEADMIN=5000,MAXAGE=31250,MAXREM=312500,MAXT=0x30000,RMASK=0x1fff,SIMLEAD=167095,SEED=0x1357,LOGF=1)
cf=['0']*len(S)
for k,v in cfg.items(): cf[S[k]//4]=v if isinstance(v,str) else '%x'%v
import gzip,base64,textwrap
tb=[ldw.strip('\n')+'\n',wb+'\n']; tm=hashlib.md5(''.join(tb).encode()).hexdigest()
open(P+'jobs/tim_tab.sh','w').write('# timeout=70\n# 突发内容和时间戳差值表，先存进 /tmp（内存盘）\n'+''.join("base64 -d > /tmp/t.gz <<'B64'\n%s\nB64\ngzip -dc /tmp/t.gz > /tmp/%s\n"%('\n'.join(textwrap.wrap(base64.b64encode(gzip.compress(x.encode(),9)).decode(),76)),n) for x,n in zip(tb,('tabw.sh','tabx.sh')))+'rm -f /tmp/t.gz; m=$(cat /tmp/tabw.sh /tmp/tabx.sh | md5sum | cut -c1-32); echo "TT $m"; [ "$m" = %s ] && echo "TT ok" || echo "TT BAD"\n'%tm)
A=lambda k:'%x'%(RS+S[k])
t=r'''# 片上定时程序：装差值表 -> 模拟 GATE -> 自动补时间戳、算起点、按时授权
[ "$(cat /tmp/tabw.sh /tmp/tabx.sh | md5sum | cut -c1-32)" = %s ] || { echo "CF STOP table files"; exit 1; }
ldy() {
%s
/tmp/fwp %x %s
/tmp/fwp %x %s
/tmp/fwp %x %s
}
ra() { timeout 3 /tmp/fwm r $(printf %%x $1) $(printf %%x $2) | cut -d= -f2; }
rg() { ra $((0x%x)) %d | tr '\n' ' '; }
ws() { timeout 3 /tmp/fwp $1 $2 || { echo "CF STOP state write"; exit 1; }; }
fin7() { trap - EXIT; timeout 3 /tmp/fwp %s 0; echo "CF mode0=$(ra $((0x%s)) 1)"; fin3; }
sh /tmp/tabx.sh; m=$(/tmp/rr -a 0x%x,%d | cut -d= -f2 | md5sum | cut -c1-32); echo "CF aux table $m"; [ "$m" = %s ] || { echo "CF STOP aux table"; exit 1; }
trap fin7 EXIT; ldy; b=$((0x%x)); e=$((b+%d)); : > /tmp/rt; while [ $b -lt $e ]; do k=$(( (e-b)/4 )); [ $k -gt 64 ] && k=64; ra $b $k >> /tmp/rt; b=$((b+4*k)); done
m=$(md5sum < /tmp/rt | cut -c1-32); echo "CF ram table $m t=$(el)"; [ "$m" = %s ] || { echo "CF STOP ram table"; exit 1; }
gd tables
# 一次模拟 GATE：名字 [保存突发]
sh1() { frz 0 0; p 0x20024 0x1ff; x1=$(w8); ws %s ${SN:-1}; ws %s 2; usleep 20000; x2=$(w8); n=$((x2-x1)); echo "RG $1 words=$n err=$(g 0x20025,1)free=$(fr)| $(rg)"; [ -n "$2" ] && [ $n -gt 0 ] && [ $n -lt 1100 ] && dump $((x1&8191)) $1 $n; lk; }
ex() { echo $(( 0x$(ra $((0x%x+4*$1)) 1) )); }
sh1 cal0; [ $n = 462 ] && [ $(ex %d) = 1 ] && [ $(ex %d) = 0 ] || { echo "CF STOP cal0"; exit 1; }; e=$(( ($(ex %d)-(($(ex %d)-$(ex %d))&0xffffff)-$(ex %d)) & 0x1ffff )); F=$(( (27000-e) & 0x1ffff )); echo "CF calib error=$e newF0=$F"; ws %s $(printf %%x $F); gd cal
sh1 a1 1; sh1 a2 1; sh1 a3 1; sh1 a4 1
z=0; while [ $z -lt 16 ]; do z=$((z+1)); case $z in 5) ws %s 13880;; 9) ws %s 30d40;; 13) ws %s 28cb7;; esac; sh1 r$z 1; done
# 对照：太近（应记 LATE）、1G 窗口（应记 1G）、次数为 0（应停）
ws %s fa0; ws %s 0; sh1 nlate; ws %s 1fff; ws %s 28cb7; ws %x 4b001300; sh1 n1g; ws %x 4b002300; SN=0; sh1 nshot; SN=1; sh1 again 1; gd e
# 发送使能 0x3f80 bit30 关掉时，核心里的跟踪口还看不看得到突发
p 0x3f80 0x80000000; echo "CF txen off $(g 0x3f80,1)"; sh1 xoff1 1; sh1 xoff2 1; p 0x3f80 0xc0000000; echo "CF txen on $(g 0x3f80,1)"; sh1 xon 1; gd f
'''%(tm,fp,FB,' '.join('%x'%x for x in fb),RS,' '.join(cf[:20]),RS+80,' '.join(cf[20:]),RS,len(S),A('MODE'),A('MODE'),AUXT,len(aux),md(aux),HI,4*len(ram),md(ram),A('SHOTS'),A('MODE'),RS,S['C_FIRED']//4,S['C_TMO']//4,S['T1']//4,S['P1']//4,S['P0']//4,S['M']//4,A('F0'),A('SIMLEAD'),A('SIMLEAD'),A('SIMLEAD'),A('SIMLEAD'),A('RMASK'),A('RMASK'),A('SIMLEAD'),FB+32,FB+32)
h=h.replace('# timeout=100','# timeout=118',1); open(P+'jobs/tim2.sh','w').write(h+t); print('job bytes',len(h+t),'longest line',max(map(len,(h+t).split('\n'))))
open(P+'tools/state_names.txt','w').write(' '.join(S))
