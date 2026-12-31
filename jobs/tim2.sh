# timeout=118
base64 -d > /tmp/wb.gz <<'B64'
H4sIAAAAAAAC/51VTWwbVRD+3u5mvbYSZe3aUIVI7Eq7VZy2IQl2GyqrsUNSjKgorQT0BCSN01RN
bcs/SuHCgnrwoVQgiMQhEomaHkDyEVSJiykc2kvFiVOFwoE7FzhVmHk/65jI4sBKb/ebmW/emzcz
+96HS+fPMY2h92iw6M3AhC7DX1XYjJADAxOKxXpvgcyGHBgCbGUxA2hqgA0D8ROcyO1VQCd8n1hy
AEfVMGhYq43fL2LwYx5Ah0et99kY/sej79x3PQO2NwTdM+mr2W+Teji5zyYFIR+4uSFomXtmQHZv
GIUIV5MPbarwLMd2nj3Pv19cAnIWtKxl7t1LwFD4Ccd3/gKO/dLtzj4CSzlsnPMTHTbGv8f+hEXz
xTxt9Hu+dqKDJtff2SMBhYyM40uXZONA3nE9az5IrGNWxGPNf0T4lMIPCF9U+EfCr0vs/ED4NeF/
ZOFBLgpk03glHsU5rpLxejZxFpRvh/CY8uXYlxhLhCcVLhCeUf4sayFGcrFPhrZePJ5y8PKBLip0
cQdnuc5C/qHIRwBPcgI808LpfhuSBY3i1bLpZjwVxXS/bbaF0TiQEvFEodN+Esr+68GaDhItSmdP
dh2SrX6eZzGu0w/5ihq2jyDTTmJO9cIT6oVc2AuSE9neisLwYtDik/hO1PVbWFTzv2mukupZl2q8
y2usvee45H9B9VKM8FW5buED0Zf7f7jY6bhhP/G9M7/ot2nvbQMZhgmXYpjT0XJ17Lv/Ecvnag3j
oF9RF+GM5wPfoiVlfQLBW4Cld2ReNBnvnvwfsBbqZA4i255pg+x3lf0d2ZcUz770p95IUpK07O3I
tk/xaOk3jqfySIqftXXZ3boBbJWhzTye7578BgbZRrgt9RM/RwB/BYZ/t/s0nM9vU21G1j+mEbCR
vEu5GpN5tXtrcvxpS/TBNPWJOC9IZiTfJFkTcd2Cxjl+tPvzyUnEaF3BI/krks14HiKXfho8g8Cr
tk8+jNY7K2sj11J7u50boW87cpT2O86CqsuMojmTxij7uuh+lgZ2H9Fcj8Hi8nyDb3Wf0lxvhucI
C0QtrTDXh+ffvfUvHjvM4zZVkwmyPxfauT7stz7OInFO9HG0AZyqPAt7HH0Ah5+HsZAT9t0ndJYO
6mvef+Ech45gj64EfnaLnOscUT6rlfK7N1YqNxVnTp3vgiOupiF1Q5lU09+ELO+CYcqx1rsLcoP8
MMjPFrXp3SHTM7MvZrKnTs+9tLxyZbW0trl5ximXGhvXytdfqFeuXC81nLXlaxvNWikGbquV1pr1
0qpTqTnN+vLV0hlnc9MpLl0uLC5e4t+3CuedqampGOfW1yu1BnlUN94XcnmjVKs5wD/CtlMDjAcA
AA==
B64
gzip -dc /tmp/wb.gz > /tmp/wb; chmod +x /tmp/wb; rm -f /tmp/wb.gz
[ "$(md5sum /tmp/wb | cut -d' ' -f1)" = "f368bd1811ec213722db23895a5defdc" ] || { echo "CF STOP wb md5"; rm -f /tmp/wb; exit 1; }
. /tmp/as.lib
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
Y=/tmp/mmw6; X=/tmp/crw; B0=$(boots); lk; case "$(osg)" in *rx_los=1*) ;; *) echo "CF STOP fibre in"; exit 1;; esac
p 0x3ff8 1; p 0x3f81 0x00275110; start
tc() { p 0x3fc0 0; p 0x10001 1; p 0x3fc2 0xc0001fff; p 0x3fc3 0; p 0x3fc0 0x80000000; usleep 50000; p 0x3fc0 0; tn=$(/tmp/rr -a 0x8000,128 | cut -d= -f2 | sort -u | wc -l); echo "TC $1 | n=$tn $(/tmp/rr -a 0x8000,4 | cut -d= -f2 | tr '\n' ' ')| fed=$(g 0x3fed,1) txin=$(/tmp/mmr 0x18c04004 0x18c04030 0x18c04034 0x18c0405c 0x18c04164 | cut -d= -f2 | tr '\n' ' ')"; }
er() { /tmp/mmr 0x18c04148 >/dev/null; usleep 20000; echo "ER $1 | $(for q in 1 2 3; do /tmp/mmr 0x18c04148 | cut -d= -f2; usleep 5000; done | tr '\n' ' ')"; }
gen() { $Y 0x18c040a0 0x7fff $1 >/dev/null; }; lb() { $Y 0x18c40004 0x3 $1 >/dev/null; usleep 200000; }; chkr() { $Y 0x18c04144 0x1f $1 >/dev/null; usleep 20000; }
rxr() { $W 0x18c40000 0x2 2 >/dev/null; usleep 50000; $W 0x18c40000 0x2 0 >/dev/null; usleep 300000; }
echo "CF pre 3ff9=$(g 0x3ff9,1) c8=$(/tmp/mmr 0x162000c8 | cut -d= -f2)"; p 0x3f81 0x00275100; lb 1
wd() { tc "$1"; echo "WD $1 $(/tmp/rr -a 0x8000,48 | cut -d= -f2 | tr '\n' ' ')"; }
m68() { /tmp/mmw4 0x18c40068 $1 $2 >/dev/null; }; o68=0x$(/tmp/mmr 0x18c40068 | cut -d= -f2); echo "CF o68=$o68"
gd() { lk; m=$(timeout 5 /tmp/fwm r 83774 1 | cut -d= -f2); f=$(g 0x3fe0,1); f=${f%% *}; echo "GD $1 mask=$m fe0=$f mux=$(/tmp/mmr 0x16310060 | cut -d= -f2) $(osg)"
 case "$m" in *[02468ace]) ;; *) echo "CF STOP mask"; exit 1;; esac; case "$f" in 80010000|80000000) ;; *) echo "CF STOP fe0"; exit 1;; esac; case "$(osg)" in *bias=0\ *) ;; *) echo "CF STOP bias"; exit 1;; esac; }
SV="20001 20002 20003 20009 20011 20012 20013 20026 22201 22400 22401 22403 22409 2240a 2240b 237f0"; OV=""; for a in $SV; do x=$(g 0x$a,1); OV="$OV $a:${x%% *}"; done; echo "SV$OV"
/tmp/rr -a 0x23800,32 | cut -d= -f2 > /tmp/pre0; echo "SV pre $(sort /tmp/pre0 | uniq -c | head -3 | tr '\n' ' ')"
us() { echo "US $1 | 20000=$(g 0x20000,2)20013=$(g 0x20013,1)st=$(g 0x20021,1)err=$(g 0x20025,1)fifo=$(g 0x22410,4)cnt=$(g 0x22440,2)de=$(/tmp/mmr 0x18c04034 | cut -d= -f2)"; }
fin() { trap - EXIT; p 0x20000 0; p 0x41 0x4000; usleep 5000; for z in $OV; do p 0x${z%%:*} 0x${z##*:}; done
 if [ -n "$PRE" ]; then i=0; while read v; do p $(printf 0x%x $((0x23800+i))) 0x$v </dev/null; i=$((i+1)); done < /tmp/pre0; fi
 p 0x3f80 0x80000000; p 0x20000 0; p 0x44 0x6d7fc; p 0x45 0x12000; p 0x41 0x12000; p 0x10001 0; gen 0; lb 0; p 0x3f81 0x00275110; rxr; start
 echo "CF end t=$(el) boots=$(boots) $(osg) hw=$(hw) lock=$(cat /sys/class/gpio/gpio504/value) 3f80=$(g 0x3f80,2)44=$(g 0x44,2)us=$(g 0x20000,4)$(g 0x20009,1)$(g 0x20011,3)"; }
trap fin EXIT; trap 'exit 1' INT TERM HUP; gd start
# GPON 方式：先把突发授权排进 0x22410，再开上行，看队列会不会被硬件取走。激光硬锁、光纤拔着、不碰 0x3fe0/0x3fe2/0x3f88/0x3f89/SOTBE
p 0x20000 0; p 0x10000 1; p 0x41 0x4000; usleep 5000; p 0x3f80 0xc0000000; PRE=1
for c in "20026 0" "20024 0x1ff" "20001 2" "20003 0" "20009 0x210" "20011 0x00480050" "20012 0" "20013 0xa06" "22201 0x300" "22400 1" "2240a 0xffff" "2240b 0x299e" "22409 0" "22403 0" "237f0 0x20"; do p 0x${c% *} ${c#* }; done
i=0; while [ $i -lt 31 ]; do p $(printf 0x%x $((0x23800+i))) 0xaaaaaaaa; i=$((i+1)); done; p 0x2381f 0xb5983c1e; echo "PB $(g 0x23800,2)$(g 0x2381e,2)401=$(g 0x22401,1)"; lk; us "ready"
H1=0x0a978000; P=0
pu() { if [ $P = 0 ]; then p 0x22410 0x82103001; P=1; else p 0x22410 0x82103081; P=0; fi; p 0x22410 $H1; p 0x22410 0x00021030; }
fr() { x=$(g 0x22411,1); echo $(( (0x${x%% *}>>16)&0x1ff )); }
# 连续补授权队列，同时读环回接收口和上行跟踪口，看突发数据到没到 SerDes
d1=$(g 0x10011,1); d1=${d1%% *}; BG=""
fin2() { [ -n "$BG" ] && kill $BG 2>/dev/null; rm -f /tmp/wbrun; wait 2>/dev/null; p 0x3f80 0; p 0x10011 0x$d1; fin; echo "CF rest $(g 0x10010,2)"; }; trap fin2 EXIT
A=""; i=0; while [ $i -lt 20 ]; do A="$A 22410 82103001 22410 a978000 22410 21030 22410 82103081 22410 a978000 22410 21030"; i=$((i+1)); done
p 0x20000 0; p 0x3f80 0; p 0x10000 0; p 0x41 0x476c; usleep 2000; p 0x20001 2; p 0x20003 0; p 0x20011 0x00480050; p 0x20013 0xa06; p 0x20009 0x210; p 0x10011 4; p 0x10000 1; p 0x3f80 0xc0000000; p 0x20000 0x11; p 0x23014 1
fin3() { for a in 0 1 2 3 4 5 6 7; do p 0x3f9$a 0x0000ffff; done; fin2; echo "CF pat $(g 0x3f90,8)"; }; trap fin3 EXIT
cp4() { p 0x10001 $2; p 0x20002 $3; /tmp/rr -a 0x8000,1000 | cut -d= -f2 > /tmp/c.o; echo "BD $1 n=$(sort -u /tmp/c.o | wc -l) nz=$(grep -vc '^00000000$' /tmp/c.o) free=$(fr) top $(sort /tmp/c.o | uniq -c | sort -rn | head -5 | awk '{printf "%s*%s ",$2,$1}')"; [ -n "$4" ] && { echo "@@CAP $1"; awk '{printf "%s", $1} NR%16==0{print ""} END{print ""}' /tmp/c.o; echo "@@CAPEND"; }; }
# 空闲图案清零，按剩余空间补授权（不溢出），看突发内容。每组：突发字节数 / 授权头 / 起始字
p 0x3fc0 0; p 0x3fc2 0xc0001fff; p 0x3fc3 0; p 0x10001 1; for a in 0 1 2 3 4 5 6 7; do p 0x3f9$a 0; done; p 0x10011 6; p 0x3fc0 0x80000000; usleep 50000; cp4 nogrant 1 0xf
fl() { p 0x20000 0; p 0x3f80 0; p 0x10000 0; p 0x41 0x476c; usleep 2000; p 0x20001 2; p 0x20003 0; p 0x20009 0x210; p 0x20011 0x00480050; p 0x20013 0xa06; p 0x20026 0; p 0x20024 0x1ff; p 0x10011 4; p 0x10000 1; p 0x3f80 0xc0000000; for z in $V; do p 0x${z%%=*} 0x${z##*=}; done; [ -n "$R" ] && { p 0x45 0; p 0x41 0x7f000; usleep 3000; p 0x45 0x12000; p 0x20001 2; p 0x20013 0xa06; }; p 0x20000 0x${U:-11}; [ -n "$K" ] && p 0x23014 1; p 0x10011 $1; usleep 20000; }
# 上行全复位 0x41=0x7f000 后连发突发，在 SerDes 环回接收端看内容；带对照：不复位 / 不发授权 / 反相 / 换前导
w8() { x=$(g 0x3fc8,1); echo $((0x${x%% *})); }
sho() { /tmp/rr -a 0x8000,${3:-1000} | cut -d= -f2 > /tmp/c.o; echo "BD $1 n=$(sort -u /tmp/c.o | wc -l) nz=$(grep -vc '^00000000$' /tmp/c.o) free=$(fr) st=$(g 0x20021,1 0x20025,1)cnt=$(g 0x22440,1)top $(sort /tmp/c.o | uniq -c | sort -rn | head -5 | awk '{printf "%s*%s ",$2,$1}')"; [ -n "$2" ] && { echo "@@CAP $1"; awk '{printf "%s", $1} NR%16==0{print ""} END{print ""}' /tmp/c.o; echo "@@CAPEND"; }; }
tk() { p 0x3fc0 0; p 0x10001 $1; p 0x20002 $2; p 0x3fc2 0xc0001fff; p 0x3fc3 0; p 0x3fc0 0x80000000; }
for a in 0 1 2 3 4 5 6 7; do p 0x3f9$a 0; done
# 前导码存储区当原始数据：每个字写成 a5iiii5a 可辨认的序号；看长度能到多少、跨不跨模板、内容是否原样
ld() { i=$1; while [ $i -lt $2 ]; do B=""; k=0; while [ $k -lt 64 ] && [ $i -lt $2 ]; do B="$B $(printf '%x a5%04x5a' $((0x23800+i)) $i)"; i=$((i+1)); k=$((k+1)); done; /tmp/wb $B; done; }
ldw() { sh /tmp/tabw.sh; }
U=11; V=""; K=1; R=1; fl 6; R=""; ldw; echo "PB $(g 0x23800,2)$(g 0x239ff,2)$(g 0x23bff,2)$(g 0x23fff,1)prof $(g 0x237f0,4) t=$(el)"; lk
L=460; p 0x237f0 0x1cc; hh() { H=$(printf %x $(( (4*$1+0x2a7e-L)<<14 | $1 ))); }; hh 4000
SP=""; i=0; while [ $i -lt 64 ]; do SP="$SP $(printf '0x%x,1' $((0x8000+i*128)))"; i=$((i+1)); done
dump() { st=$(( ($1 + 8192) & 8191 )); echo "@@CAP $2"; k=0; while [ $k -lt $3 ]; do c=$(( $3-k )); [ $c -gt 96 ] && c=96; e=$((8192-((st+k)&8191))); [ $c -gt $e ] && c=$e; /tmp/rr -a $(printf 0x%x $((0x8000+((st+k)&8191)))),$c | cut -d= -f2 | awk '{printf "%s", $1}'; echo; k=$((k+c)); done; echo "@@CAPEND"; }
frz() { p 0x3fc0 0; p 0x10001 $1; p 0x20002 $2; p 0x3fc2 0x80001fff; p 0x3fc3 0; p 0x3fc0 0x80000000; }
# A) 核心最终输出：整个突发，CTRL=1 和 2 各一次
txd() { frz 0 0; p 0x20024 0x1ff; usleep 2000; x1=$(w8); /tmp/wb 22410 $HD 22410 $H 22410 0; usleep 5000; x2=$(w8); n=$((x2-x1)); echo "TX $1 ctrl=$(g 0x10000,1)words=$n err=$(g 0x20025,1)free=$(fr)"; [ $1 = txq1 ] && [ $n -gt 0 ] && [ $n -lt 1100 ] && dump $((x1&8191)) $1 $n; lk; }
p 0x10000 2; usleep 20000
# CTRL=2 下帧计数停住；授权头 bit7 要和它的最低位相反，授权才不会被判迟到
sf=$(g 0x10018,1); sf=${sf%% *}; if [ $((0x$sf & 1)) = 1 ]; then HD=80000001; HX=80000081; else HD=80000081; HX=80000001; fi; echo "CF sfc=$sf HD=$HD"
# 片上定时程序：装差值表 -> 模拟 GATE -> 自动补时间戳、算起点、按时授权
[ "$(cat /tmp/tabw.sh /tmp/tabx.sh | md5sum | cut -c1-32)" = 6bfc4d4ea50e0bb3ef2655d0b34a48ea ] || { echo "CF STOP table files"; exit 1; }
ldy() {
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
/tmp/fwp 97350 0 0 29 20 6978 0 $HD 1cc 18c 0 7a12 1388 7a12 4c4b4 30000 1fff 28cb7 1357 1 0
/tmp/fwp 973a0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
}
ra() { timeout 3 /tmp/fwm r $(printf %x $1) $(printf %x $2) | cut -d= -f2; }
rg() { ra $((0x97350)) 38 | tr '\n' ' '; }
ws() { timeout 3 /tmp/fwp $1 $2 || { echo "CF STOP state write"; exit 1; }; }
fin7() { trap - EXIT; timeout 3 /tmp/fwp 97350 0; echo "CF mode0=$(ra $((0x97350)) 1)"; fin3; }
sh /tmp/tabx.sh; m=$(/tmp/rr -a 0x23a00,1512 | cut -d= -f2 | md5sum | cut -c1-32); echo "CF aux table $m"; [ "$m" = dcb51c96c0cab52b2a24d13232ff9c3e ] || { echo "CF STOP aux table"; exit 1; }
trap fin7 EXIT; ldy; b=$((0x96e00)); e=$((b+1080)); : > /tmp/rt; while [ $b -lt $e ]; do k=$(( (e-b)/4 )); [ $k -gt 64 ] && k=64; ra $b $k >> /tmp/rt; b=$((b+4*k)); done
m=$(md5sum < /tmp/rt | cut -c1-32); echo "CF ram table $m t=$(el)"; [ "$m" = 7fe48137bf14e0625f7771b2473b7ffd ] || { echo "CF STOP ram table"; exit 1; }
gd tables
# 一次模拟 GATE：名字 [保存突发]
sh1() { frz 0 0; p 0x20024 0x1ff; x1=$(w8); ws 97354 ${SN:-1}; ws 97350 2; usleep 20000; x2=$(w8); n=$((x2-x1)); echo "RG $1 words=$n err=$(g 0x20025,1)free=$(fr)| $(rg)"; [ -n "$2" ] && [ $n -gt 0 ] && [ $n -lt 1100 ] && dump $((x1&8191)) $1 $n; lk; }
ex() { echo $(( 0x$(ra $((0x97350+4*$1)) 1) )); }
sh1 cal0; [ $n = 462 ] && [ $(ex 26) = 1 ] && [ $(ex 25) = 0 ] || { echo "CF STOP cal0"; exit 1; }; e=$(( ($(ex 35)-(($(ex 36)-$(ex 34))&0xffffff)-$(ex 28)) & 0x1ffff )); F=$(( (27000-e) & 0x1ffff )); echo "CF calib error=$e newF0=$F"; ws 97360 $(printf %x $F); gd cal
sh1 a1 1; sh1 a2 1; sh1 a3 1; sh1 a4 1
z=0; while [ $z -lt 16 ]; do z=$((z+1)); case $z in 5) ws 97390 13880;; 9) ws 97390 30d40;; 13) ws 97390 28cb7;; esac; sh1 r$z 1; done
# 对照：太近（应记 LATE）、1G 窗口（应记 1G）、次数为 0（应停）
ws 97390 fa0; ws 9738c 0; sh1 nlate; ws 9738c 1fff; ws 97390 28cb7; ws 97330 4b001300; sh1 n1g; ws 97330 4b002300; SN=0; sh1 nshot; SN=1; sh1 again 1; gd e
# 发送使能 0x3f80 bit30 关掉时，核心里的跟踪口还看不看得到突发
p 0x3f80 0x80000000; echo "CF txen off $(g 0x3f80,1)"; sh1 xoff1 1; sh1 xoff2 1; p 0x3f80 0xc0000000; echo "CF txen on $(g 0x3f80,1)"; sh1 xon 1; gd f
