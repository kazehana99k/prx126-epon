# timeout=110
. /tmp/as.lib
LBT=1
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
[ "$(cat /tmp/tabw.sh /tmp/tabx.sh | md5sum | cut -c1-32)" = 6bfc4d4ea50e0bb3ef2655d0b34a48ea ] && [ "$(md5sum /tmp/wb | cut -c1-32)" = f368bd1811ec213722db23895a5defdc ] || { echo "CF STOP table files"; exit 1; }
OV=""; for a in 20001 20002 20003 20009 20011 20012 20013 20024 20026 23014 10011 237f0; do x=$(g 0x$a,1); OV="$OV $a:${x%% *}"; done; echo "SV$OV"
ra() { timeout 3 /tmp/fwm r $(printf %x $1) $(printf %x $2) | cut -d= -f2; }
rg() { ra $((0x97350)) 38 | tr '\n' ' '; }
ws() { timeout 3 /tmp/fwp $1 $2 || { echo "CF STOP state write"; exit 1; }; }
gd() { lk; f=$(g 0x3fe0,1); o=$(osg); echo "GD $1 fe0=$f 3f80=$(g 0x3f80,1)mux=$(/tmp/mmr 0x16310060 | cut -d= -f2) $o upc=$(g 0x3ff8,1)t=$(el)"
 case "$f" in 80010000*|80000000*) ;; *) echo "CF STOP fe0"; exit 1;; esac; case "$o" in *bias=0\ *) ;; *) echo "CF STOP bias"; exit 1;; esac; case "$o" in *rx_los=1*) ;; *) echo "CF STOP rx_los"; exit 1;; esac; }
# 退出：程序停 -> 先确认回到本地时钟 -> 停上行 -> 其余恢复。时钟没回来就什么都不再碰
fin8() { trap - EXIT; trap '' INT TERM HUP; timeout 3 /tmp/fwp 97350 0; uk=0
 for u in 1 2 3 4 5 6 7 8 9 10; do timeout 3 pon rs 0x3ff8 1 >/dev/null; usleep 100000; uv=$(timeout 3 /tmp/rr -a 0x3ff8,1 | cut -d= -f2); [ "$uv" = 00000001 ] && { uk=1; break; }; sleep 1; done; echo "CF upc back=$uv ok=$uk"
 [ $uk = 1 ] || { echo "CF STOP upc not back, rest left untouched"; return; }
 $W 0x18c40000 0x04000000 $sd0 >/dev/null; p 0x3f80 0; p 0x20000 0; p 0x41 0x4000; usleep 5000; p 0x107a1 0; for z in $OV; do p 0x${z%%:*} 0x${z##*:}; done; p 0x44 0x6d7fc; p 0x45 0x12000; p 0x41 0x12000; p 0x3fc0 0; p 0x10001 0; p 0x3fc2 0x2000
 [ -z "$LBT" ] || { gen 0; lb 0; rxr; }; p 0x3f8f 0; p 0x3f81 0x00275110; start
 echo "CF end t=$(el) mode=$(ra $((0x97350)) 1) boots=$(boots) $(osg) hw=$(hw) lock=$(cat /sys/class/gpio/gpio504/value) 3f80=$(g 0x3f80,2)3f8f=$(g 0x3f8f,1)44=$(g 0x44,2)us=$(g 0x20000,4)upc=$(g 0x3ff8,1)"; }
sd0=0; trap fin8 EXIT; trap 'exit 1' INT TERM HUP; gd start
sd0=$(( 0x$(/tmp/mmr 0x18c40000 | cut -d= -f2) & 0x04000000 )); echo "CF rxen before=$sd0"; [ -z "$LBT" ] || { $W 0x18c40000 0x04000000 0x04000000 >/dev/null; usleep 300000; }
# 上行准备，本地时钟下做完。发送使能 0x3f80 bit30 全程为 0；发送速率字段 [5:4]=0（10G）
p 0x3f81 0x00275100
p 0x20000 0; p 0x3f80 0; p 0x10000 0; p 0x41 0x476c; usleep 2000; p 0x20001 2; p 0x20003 0; p 0x20009 0x210; p 0x20011 0x00480050; p 0x20013 0xa06; p 0x20026 0; p 0x20024 0x1ff; p 0x10011 4; p 0x10000 1; p 0x3f80 0x80000000
p 0x45 0; p 0x41 0x7f000; usleep 3000; p 0x45 0x12000; p 0x20001 2; p 0x20013 0xa06; p 0x20000 0x11; p 0x23014 1; p 0x10011 6; usleep 20000; p 0x237f0 0x1cc
sh /tmp/tabw.sh; sh /tmp/tabx.sh
/tmp/fwp 96e00 200000 4000 8000020 0 c0000200 600008 1000 20000a0 0 70000a00 e00002 1731 2f3002b 98800a90 780102bc c03ca982 f990d198 c2b65044 a88808a4 931404f
/tmp/fwp 96e50 c092cb20 b4f44d99 c845508d 83a0fb34 df524a91 a0601a68 be64695c 325e94bf 482228e5 3a4d5ae0 f0d614eb 44adc505 78c8153f 2060345d 1311939a a08acd18 fc482c30 1312f599 dc8b66ea 7011c2e
/tmp/fwp 96ea0 bdb5ec98 2d33181d 974857b2 e8e825f2 adf10f65 6bd21ce0 c8c780a5 5af6875d 93941d94 dd0ac01a d73c398f f12344d2 8523f64f 1cb3800 100000 2000 4000010 0 60000100 300004
/tmp/fwp 96ef0 800 1000050 0 38000500 700001 89f8 fa20054 fc0f4e80 53d802e8 80dd0400 ec81000a da6008e dc0b4ca0 9d0e0d4a 818ef40f 75a013d2 60403ce b3023f21 9d263bd0 a0ed6104
/tmp/fwp 96f40 3b2267e8 8ccb8170 473fe9a1 349b88f0 a317ad0c c1e904dc b71902c5 c0cbc14a 1371bbde a4b5ac7c d848d6b2 9436e3a6 ddc706ee d9ee ab706f53 dd6026dd 1ee84570 6c3419f3 56b24d35 25eb0e3f
/tmp/fwp 96f90 d1d4d450 604d4c0a ef077cf0 ee114055 95372119 4d0fd483 ae3eb24 40e30400 80000 1000 800008 0 30000080 180002 400 800028 0 1c000280 380000 800044fc
/tmp/fwp 96fe0 7d1002a 7e07a740 29ec0174 406e8200 76408005 6d30047 6e05a4d0 4e8706a5 40c77a07 bad009e9 30201cf 59811f90 ce931de2 5076b082 1d9133f4 4665c0b8 239ff4d0 3a4dc478 518bd686 48f4826e
/tmp/fwp 97030 5b8c8162 e065e0a5 9b8ddef 50dad63e 6c246b59 4a1b71d3 6ee38377 6cf7 55b837a9 eeb0136e 8f7422b8 36188cf9 ab59269a 92f5230f 3bd8a99a 9d58c338 973d656 3265609e 31b80c97 7f1cc81
/tmp/fwp 97080 ac1a994a e9d23900 40000 800 400004 0 18000040 c0001 200 400014 0 e000140 1c0000 4000a01e 8d330054 f4c9868 7b2e830c c0f411c1 ab6922c4 ef94a88f
/tmp/fwp 970d0 3f4d981a bed52e3f c1a42c3c f2b231ea 63a7ab47 de12cd73 95c69063 58e63471 6ad8cabc b6d62b73 f2e107bb 149bc7bc f3b94c3a 47c5a769 26bb48eb 20c92b36 1e251ce4 5c9da1ef 907ef506 38122183
/tmp/fwp 97120 84f37420 83806182 5f7682cb 3ca1a364 92f67ff5 34c4d76 d5e659ca d9783eae c9ad5fe3 bb59cccc 1728d751 1f6eb180 32b21472 fd42aca5 6a7bc4d0 90aa9900 24952804 457c78b3 3d743a78 e596347
/tmp/fwp 97170 2d448b31 4600bd64 b39bb34a d252012d af461dad b3f7b6e1 afe12100 4facd833 3d6abe28 e353364f 87692c95 12f0d061 5cb6c8d9 1fa35d74 79537247 40097eff 1bb70395 7f1a3470 118e012a 49ab8001
/tmp/fwp 971c0 8c734599 7a7e39ba dc0a52e 2e57bf2 4a0f9837 8972b8e8 bb6b6603 a4f63b38 b77f8c4f 4ad80c4d 505d74ec 2e50ea6f 73c1ef16 aa94600 b71ba3ec ab286dda 87efae11 718ca7f 76796884 8fdee343
/tmp/fwp 97210 25d1678e 7bb32deb 60859555 42443e86 7533b315 6d1e7d49 55747bb6 4766a4b2 f3057245 db910faa
/tmp/fwp 97310 55fffe80 180c200 1aabb ccddeeff 88080002 0 9000000 230000 4b002300 0 0 0 0 0 0 0
/tmp/fwp 97350 0 0 29 21 6978 0 0 1c0 180 0 7a12 1388 7a12 4c4b4 30000 1fff 28cb7 1357 1 0
/tmp/fwp 973a0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
ck() { m1=$(/tmp/rr -a 0x23a00,1512 | cut -d= -f2 | md5sum | cut -c1-32); b=$((0x96e00)); e=$((b+1080)); : > /tmp/rt; while [ $b -lt $e ]; do k=$(( (e-b)/4 )); [ $k -gt 64 ] && k=64; ra $b $k >> /tmp/rt; b=$((b+4*k)); done; m2=$(md5sum < /tmp/rt | cut -c1-32)
 echo "CF tables $1 aux=$m1 ram=$m2 t=$(el)"; [ "$m1$m2" = dcb51c96c0cab52b2a24d13232ff9c3e7fe48137bf14e0625f7771b2473b7ffd ] || { echo "CF STOP tables"; exit 1; }; }
ck before; p 0x20002 0xf; gd prepared; echo "CF 3ffd=$(g 0x3ffd,1)"
if [ -n "$LBT" ]; then gen 1; rxr; upc1; gen 8; usleep 50000; B3=0x00275108; else
p 0x3ff8 1; /tmp/mmw 0x18c40000 0x3 0 >/dev/null; usleep 200000; /tmp/mmw 0x18c40000 0x04000000 0 >/dev/null; sleep 1; /tmp/mmw 0x18c40000 0x04000000 0x04000000 >/dev/null; sleep 1; /tmp/mmw3 0x18c0c020 0x1800 0x1800 >/dev/null; sleep 1; /tmp/mmw3 0x18c0c020 0x1800 0x1000 >/dev/null; sleep 1
upc1; B3=0x00275108; fi; usleep 200000; lk; p 0x3f81 $B3; echo "CF up $(osg) sysr $(g 0x3ff8,8)"; tc line | cut -d" " -f1-4
lkd() { p 0x3f8f 0x10000000; for ltry in 1 2 3 4; do start; usleep 60000; lv=$(g 0x10404,1); [ -n "$LBT" ] && return 0; [ $((0x$lv & 1)) = 1 ] && return 0; done; echo "CF STOP NOLOCK $lv"; exit 1; }
lkd; p 0x107a1 4; usleep 250000; ck locked; sf=$(g 0x10018,1); sf=${sf%% *}; if [ $((0x$sf & 1)) = 1 ]; then HD=80000001; else HD=80000081; fi; ws 97368 $HD
echo "CF sfc=$sf HD=$HD lock=$(g 0x10404,2)mpcp=$(g 0x107a0,1)$(g 0x107a0,1)level=$(g 0x10c0a,1)us=$(g 0x20000,4)3f80=$(g 0x3f80,2)3ffd=$(g 0x3ffd,1)"; gd locked
w8() { x=$(g 0x3fc8,1); echo $((0x${x%% *})); }
frz() { p 0x3fc0 0; p 0x10001 $1; p 0x20002 $2; p 0x3fc2 0x80001fff; p 0x3fc3 0; p 0x3fc0 0x80000000; }
dump() { st=$(( ($1 + 8192) & 8191 )); echo "@@CAP $2"; : > /tmp/dw; k=0; while [ $k -lt $3 ]; do c=$(( $3-k )); [ $c -gt 96 ] && c=96; e=$((8192-((st+k)&8191))); [ $c -gt $e ] && c=$e; /tmp/rr -a $(printf 0x%x $((0x8000+((st+k)&8191)))),$c | cut -d= -f2 > /tmp/dl; cat /tmp/dl >> /tmp/dw; awk '{printf "%s", $1}' /tmp/dl; echo; k=$((k+c)); done; echo "@@CAPEND"; echo "MD $2 $(md5sum /tmp/dw | cut -c1-32)"; }
# 一次：名字 [保存突发]。武装后等程序自己处理一个 GATE；350 ms 没动静就撤下
sh1() { frz 0 0; x1=$(w8); ws 97354 ${SN:-1}; ws 97350 2; w=0; while [ $w -lt 10 ]; do usleep 25000; w=$((w+1)); [ "$(ra $((0x97350)) 1)" = 00000000 ] && break; done; ws 97350 0; usleep 1000; x2=$(w8); n=$((x2-x1))
 echo "RG $1 words=$n err=$(g 0x20025,1)free=0| $(rg)"; echo "GT $1 $(cut -d' ' -f1 /proc/uptime) $(ra $((0x97324)) 4 | tr '\n' ' ')lv=$(g 0x10c0a,1)lk=$(g 0x10404,1)$(osg)"; [ -n "$2" ] && [ $n -gt 0 ] && [ $n -lt 1100 ] && dump $((x1&8191)) $1 $n; lk; }
x6() { v=$(ra $((0x97350+4*$1)) 1); echo $(( 0x${v#??} )); }
# 校准：第一次发射量出字时钟计数和本机时间的差，写回 F0
cal() { pd=$(( ($(x6 36)-$(x6 34)) & 0xffffff )); [ $pd -ge 1 ] && [ $pd -le 462 ] || { echo "CF STOP cal reading pd=$pd"; exit 1; }; d=$(( ($(x6 35)-$(x6 28)) & 0xffffff )); [ $d -ge 8388608 ] && d=$((d-16777216)); [ $d -ge -31300 ] && [ $d -le 230000 ] || { echo "CF STOP cal range d=$d"; exit 1; }; d=$(( d*33/32 - pd )); F=$(( ($(x6 4)-d) & 0x1ffff )); echo "CF calib $1 error=$d words newF0=$F"; ws 97360 $(printf %x $F); }
sh1 cal0; [ $n = 462 ] && [ $(x6 26) = 1 ] && [ $(x6 25) = 0 ] || { echo "CF STOP cal0"; exit 1; }; cal a; gd cal
z=0; while [ $z -lt 12 ]; do z=$((z+1)); sh1 a$z 1; done; gd mid
z=0; while [ $z -lt 24 ]; do z=$((z+1)); sh1 r$z; done
# 对照：次数为 0；最小提前量调到不可能满足（应记 LATE）
SN=0; sh1 nshot; SN=1; ws 9737c 4c4b4; sh1 nlate; ws 9737c 1388; sh1 again 1; gd e
