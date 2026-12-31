# timeout=110
. /tmp/as.lib
# 切 UPC=1 前的硬检查：SerDes 接收不在复位、数据使能开着、DSTIN 上的字在变。线路时钟停着时切 UPC 会让整机重启
upc1() { ug=$(( 0x$(/tmp/mmr 0x18c40000 | cut -d= -f2) )); [ $(( ug & 0x04000003 )) -eq $((0x04000000)) ] || { echo "CF STOP upc guard serdes"; exit 1; }
 for uz in "0x3fc0 0" "0x10001 1" "0x3fc2 0xc0001fff" "0x3fc3 0" "0x3fc0 0x80000000"; do pon rs $uz >/dev/null; done; usleep 30000; pon rs 0x3fc0 0 >/dev/null; un=$(/tmp/rr -a 0x8000,64 | cut -d= -f2 | sort -u | wc -l); [ $un -ge 32 ] || { echo "CF STOP upc guard data distinct=$un"; exit 1; }; pon rs 0x3ff8 3 >/dev/null; }
vmbuf() { e=$((0x$(vs 2))); n=$(((e-0x96800)/4)); echo "VMSTAT en=$(vs 0) steps=$(vs 4) refused=$(vs 5) words=$n"; b=$((0x96800)); while [ $n -gt 0 ]; do k=$n; [ $k -gt 64 ] && k=64; timeout 3 /tmp/fwm r $(printf %x $b) $(printf %x $k) | cut -d= -f2 | tr '\n' ' '; b=$((b+4*k)); n=$((n-k)); done; echo; }
s() { echo "VMRUN $1"; vmbuf; }
lockok || { echo "CF STOP lock"; exit 1; }
W=/tmp/mmw; T0=$(cut -d. -f1 /proc/uptime); el() { echo $(( $(cut -d. -f1 /proc/uptime)-T0 )); }
rate() { $W 0x18c40000 0x04000000 0 >/dev/null; $W 0x18c40000 0x3 0x3 >/dev/null; $W 0x162000cc 0xfff $1 >/dev/null; $W 0x162000c4 0x03fffffc $2 >/dev/null
 $W 0x162000c4 0x80000000 0 >/dev/null; $W 0x162000c4 0x80000000 0x80000000 >/dev/null; usleep 600000; $W 0x18c40000 0x3 0 >/dev/null; usleep 600000; $W 0x18c40000 0x04000000 0x04000000 >/dev/null; usleep 700000; }
idl() { pon rs 0x3fc0 0 >/dev/null; pon rs 0x10001 1 >/dev/null; pon rs 0x3fc2 0xc0001fff >/dev/null; pon rs 0x3fc3 0 >/dev/null; pon rs 0x3fc0 0x80000000 >/dev/null; usleep 50000; pon rs 0x3fc0 0 >/dev/null; echo "@@CAP $1"; /tmp/rr -a 0x8000,512 | cut -d= -f2 | awk '{printf "%s", $1} NR%16==0{print ""}'; echo "@@CAPEND"; }
fold() { lockok || { echo "CF STOP lock"; exit 1; }; zz=0; while [ $zz -lt ${NR:-12} ]; do vmrun 8 10404 180 80000  0 0 0 0; s "$1 $zz"; zz=$((zz+1)); done; idl "$1"; echo "CF $1 t=$(el) $(osg) boots=$(boots) ifclk=$(/tmp/mmr 0x16200140 | cut -d= -f2) sd0=$(/tmp/mmr 0x18c40000 | cut -d= -f2)"; }
g() { /tmp/rr -a "$@" | cut -d= -f2 | tr '\n' ' '; }
p() { pon rs $1 $2 >/dev/null; }
# comb NAME RUNS : 输出 段数 平均谐波强度 最长停顿 速度 0x1000d
comb() { rr=0; while [ $rr -lt $2 ]; do vmrun 8 10404 180 80000  0 0 0 0; e=$((0x$(vs 2))); n=$(((e-0x96800)/4)); b=$((0x96800)); while [ $n -gt 0 ]; do kk=$n; [ $kk -gt 64 ] && kk=64; timeout 3 /tmp/fwm r $(printf %x $b) $(printf %x $kk) | cut -d= -f2; b=$((b+4*kk)); n=$((n-kk)); done; echo NEW; rr=$((rr+1)); done | awk -v nm="$1" -v st="$(g 0x1000d,1)" '
function hx(s, i,v){v=0;for(i=1;i<=length(s);i++)v=v*16+index("0123456789abcdef",substr(s,i,1))-1;return v}
function fl( h,i,m,q,z,w,j){ if(c0>60){m=0;for(i=1;i<=c0;i++)m+=V[i];m/=c0;q=0;for(i=1;i<=c0;i++){V[i]-=m;q+=V[i]*V[i]} for(h=1;h<=4;h++){z=0;w=0;for(i=1;i<=c0;i++){j=(X[i]*h)%132;z+=V[i]*C[j];w+=V[i]*S[j]} P+=(z*z+w*w)/q} sg++; ms+=m} c0=0}
BEGIN{for(i=0;i<132;i++){C[i]=cos(i*0.0475998887);S[i]=sin(i*0.0475998887)}}
/NEW/{fl();have=0;l=0;next} {l++} l%2==1{t=hx(substr($1,3));next} {x=hx(substr($1,6))%2048; np++; if(have){d=t-lt; if(d>0&&d<1000000){ if(d>mx)mx=d; if(x<lx) fl(); else {c0++;X[c0]=x+lx;V[c0]=(x-lx)/d}}} have=1;lt=t;lx=x}
END{printf "CM %s | seg=%d comb=%.2f long=%d rate=%.4f n=%d 1000d=%s\n",nm,sg,sg?P/sg/4:0,mx,sg?ms/sg:0,np,st}'; }
start() { /tmp/ww2 3f80 0 10000 0; p 0x41 0x76c; usleep 2000; /tmp/ww2 10020 ${FEC:-1} 10000 ${CT:-2} 3f80 80000000; usleep 10000; }
lk() { lockok || { echo "CF STOP lock"; exit 1; }; [ "$(boots)" = "$B0" ] || { echo "CF STOP fw reboot"; exit 1; }; }
# 无光纤：环回全 0 出在哪一段。UPC=0；发送端覆盖只在激光硬锁下用
Y=/tmp/mmw6; X=/tmp/crw; B0=$(boots); lk; case "$(osg)" in *rx_los=1*) ;; *rx_los=0*) [ -z "$LBT" ] || { echo "CF STOP fibre in"; exit 1; };; *) echo "CF STOP osg"; exit 1;; esac; [ -n "$LBT" ] || case "$(osg)" in *rx_los=1*) echo "CF STOP no light"; exit 1;; esac
p 0x3ff8 1; p 0x3f81 0x00275110; start
tc() { p 0x3fc0 0; p 0x10001 1; p 0x3fc2 0xc0001fff; p 0x3fc3 0; p 0x3fc0 0x80000000; usleep 50000; p 0x3fc0 0; tn=$(/tmp/rr -a 0x8000,128 | cut -d= -f2 | sort -u | wc -l); echo "TC $1 | n=$tn $(/tmp/rr -a 0x8000,4 | cut -d= -f2 | tr '\n' ' ')| fed=$(g 0x3fed,1) txin=$(/tmp/mmr 0x18c04004 0x18c04030 0x18c04034 0x18c0405c 0x18c04164 | cut -d= -f2 | tr '\n' ' ')"; }
er() { /tmp/mmr 0x18c04148 >/dev/null; usleep 20000; echo "ER $1 | $(for q in 1 2 3; do /tmp/mmr 0x18c04148 | cut -d= -f2; usleep 5000; done | tr '\n' ' ')"; }
gen() { $Y 0x18c040a0 0x7fff $1 >/dev/null; }; lb() { $Y 0x18c40004 0x3 $1 >/dev/null; usleep 200000; }; chkr() { $Y 0x18c04144 0x1f $1 >/dev/null; usleep 20000; }
rxr() { $W 0x18c40000 0x2 2 >/dev/null; usleep 50000; $W 0x18c40000 0x2 0 >/dev/null; usleep 300000; }
echo "CF pre 3ff9=$(g 0x3ff9,1) c8=$(/tmp/mmr 0x162000c8 | cut -d= -f2)"; if [ -n "$LBT" ]; then p 0x3f81 0x00275100; lb 1; fi
wd() { tc "$1"; echo "WD $1 $(/tmp/rr -a 0x8000,48 | cut -d= -f2 | tr '\n' ' ')"; }
ps() { echo "PS $1 $(g 0x10404,1 0x10404,1 0x10404,1 0x10404,1 0x1040f,1 0x1040f,1 0x1040f,1 0x1000d,1)"; }
# 环回 + PRBS7 + UPC=1，逐位翻转寄存器，用 0x10404 滑位率判读字序：对调 0.351、正确 0.261、bit3=0 0.431。变量：BS SK TT MAXS
sr() { vmrun 8 10404 ${NS:-180} 80000  0 0 0 0; e=$((0x$(vs 2))); n=$(((e-0x96800)/4)); b=$((0x96800)); while [ $n -gt 0 ]; do kk=$n; [ $kk -gt 64 ] && kk=64; timeout 3 /tmp/fwm r $(printf %x $b) $(printf %x $kk) | cut -d= -f2; b=$((b+4*kk)); n=$((n-kk)); done | awk -v nm="$1" 'function hx(s, i,v){v=0;for(i=1;i<=length(s);i++)v=v*16+index("0123456789abcdef",substr(s,i,1))-1;return v}
NR%2==1{t=hx(substr($1,3));next}{x=hx(substr($1,6))%2048;if(h){d=t-lt;if(d<0)d+=16777216;y=x-lx;if(y<0)y+=2048;T+=d;X+=y;if(d>mx)mx=d;if(y==0)z++};h=1;lt=t;lx=x;c++}END{printf "SR %s | %.4f n=%d gap=%d zero=%d\n",nm,T?X/T:0,c,mx,z}'; }
# 真光锁定测试（激光硬锁）：0x3f8f bit28 = 0 / 1 对照，看 EPON 检测电路是否停止滑位。LBT=1 时改在环回里空跑
fin() { trap - EXIT; p 0x3fc0 0; p 0x10001 0; p 0x20c0 0; p 0x3fc2 0x2000; p 0x3ff8 1; usleep 100000; [ -z "$LBT" ] || { gen 0; lb 0; rxr; }; p 0x3f8f 0; p 0x3f81 0x00275110; start; echo "CF end t=$(el) upc=$(g 0x3ff8,1)boots=$(boots) $(osg) hw=$(hw) lock=$(cat /sys/class/gpio/gpio504/value) 3f8f=$(g 0x3f8f,1)3f81=$(g 0x3f81,1)"; }
trap fin EXIT
if [ -n "$LBT" ]; then gen 1; rxr; upc1; gen 8; usleep 50000; B3=0x00275108; else
p 0x3ff8 1; /tmp/mmw 0x18c40000 0x3 0 >/dev/null; usleep 200000; /tmp/mmw 0x18c40000 0x04000000 0 >/dev/null; sleep 1; /tmp/mmw 0x18c40000 0x04000000 0x04000000 >/dev/null; sleep 1; /tmp/mmw3 0x18c0c020 0x1800 0x1800 >/dev/null; sleep 1; /tmp/mmw3 0x18c0c020 0x1800 0x1000 >/dev/null; sleep 1
upc1; B3=0x00275118; fi; usleep 200000; lk; p 0x3f81 $B3; echo "CF up $(osg) sysr $(g 0x3ff8,8)"; wd line
# 锁住后看下游：寄存器快照、FEC / XGMII 跟踪探测点、XGMAC2 收包计数
xg() { echo "XG $1 $(timeout 8 switch_cli xgmac 2 get rmon </dev/null 2>&1 | grep -E 'Rx_|rror' | tr -s ' \t' ' ' | grep -v ' 0$' | tr '\n' ';')"; }
snap() { echo "REG $1"; /tmp/rr -a 0x10000,64 0x10400,64 0x10500,48 0x10600,64 0x10700,192 | grep -v "=00000000" | tr '\n' ' ' | awk '{n=split($0,a," ");for(i=1;i<=n;i++)printf "%s%s",a[i],(i%20==0||i==n)?"\n":" "}'; }
off() { p 0x3fc0 0; p 0x10001 0; p 0x20c0 0; }; run() { p 0x3fc2 $1; p 0x3fc0 0x80000000; usleep 15000; p 0x3fc0 0; }
pr() { L="PB $1"; for av in 0xc0001fff 0x80001fff; do off; run 0xc0001fff; p $2 $3; run $av; /tmp/rr -a 0x8000,512 | cut -d= -f2 > /tmp/tq; L="$L | av=$av distinct=$(sort -u /tmp/tq | wc -l) nz=$(grep -vc '^00000000$' /tmp/tq) $(sed -n '1,4p' /tmp/tq | tr '\n' ' ')"; done; echo "$L"; }
# 锁住后：0x107a0 时间序列、FEC 探测点大抓包、MPCP 控制簇逐值试
lkd() { p 0x3f8f 0x10000000; for ltry in 1 2 3 4; do start; usleep 60000; lv=$(g 0x10404,1); [ $((0x$lv & 1)) = 1 ] && return 0; done; echo "CF NOLOCK $1 $lv"; return 1; }
# 连续排空 0x10c0b 帧 FIFO，约 25 秒；FL = 读前填充量
F64=""; n=0; while [ $n -lt 32 ]; do F64="$F64 0x10c0b,1"; n=$((n+1)); done
lkd fifo; echo "CF regs $(g 0x10c00,12)"; n=0; cn=0; T1=$(el); while [ $(el) -lt $((T1+${DUR:-25})) ]; do l=$((0x$(g 0x10c0a,1))); if [ $l -ge 32 ]; then echo "FF $(cut -d' ' -f1 /proc/uptime) $l $(/tmp/rr -a $F64 | cut -d= -f2 | tr '\n' ' ')"; n=$((n+1)); else usleep 20000; fi; done
echo "CF fifo batches=$n level=$(g 0x10c0a,1)regs=$(g 0x10c00,11)pos=$(g 0x10404,2)"; lk
