# timeout=100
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
trap fin EXIT; gd start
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
ldw() {
/tmp/wb 23800 bf408629 23801 e8e4b766 23802 afd0218a 23803 7a392dd9 23804 abf40862 23805 9e8e4b76 23806 6afd0218 23807 a7a392dd 23808 9abf4086 23809 29e8e4b7 2380a 66afd021 2380b 8a7a392d 2380c d9abf408 2380d 629e8e4b 2380e 766afd02 2380f 18a7a392 23810 dd9abf40 23811 8629e8e4 23812 b766afd0 23813 218a7a39
/tmp/wb 23814 2dd9abf4 23815 08629e8e 23816 4b766afd 23817 0218a7a3 23818 92dd9abf 23819 408629e8 2381a e4b766af 2381b d0218a7a 2381c 392dd9ab 2381d f408629e 2381e 8e4b766a 2381f fd0218a7 23820 a392dd9a 23821 bf408629 23822 e8e4b766 23823 afd0218a 23824 7a392dd9 23825 abf40862 23826 9e8e4b76 23827 6afd0218
/tmp/wb 23828 a7a392dd 23829 9abf4086 2382a 29e8e4b7 2382b 66afd021 2382c 8a7a392d 2382d d9abf408 2382e 629e8e4b 2382f 766afd02 23830 18a7a392 23831 dd9abf40 23832 8629e8e4 23833 b766afd0 23834 218a7a39 23835 2dd9abf4 23836 08629e8e 23837 4b766afd 23838 0218a7a3 23839 92dd9abf 2383a 408629e8 2383b e4b766af
/tmp/wb 2383c d0218a7a 2383d 392dd9ab 2383e f408629e 2383f 8e4b766a 23840 fd0218a7 23841 a392dd9a 23842 bf408629 23843 e8e4b766 23844 afd0218a 23845 7a392dd9 23846 abf40862 23847 9e8e4b76 23848 6afd0218 23849 a7a392dd 2384a 9abf4086 2384b 29e8e4b7 2384c 66afd021 2384d 8a7a392d 2384e d9abf408 2384f 629e8e4b
/tmp/wb 23850 766afd02 23851 18a7a392 23852 dd9abf40 23853 8629e8e4 23854 b766afd0 23855 218a7a39 23856 2dd9abf4 23857 08629e8e 23858 4b766afd 23859 0218a7a3 2385a 92dd9abf 2385b 408629e8 2385c e4b766af 2385d d0218a7a 2385e 392dd9ab 2385f f408629e 23860 8e4b766a 23861 fd0218a7 23862 a392dd9a 23863 bf408629
/tmp/wb 23864 e8e4b766 23865 afd0218a 23866 7a392dd9 23867 abf40862 23868 9e8e4b76 23869 6afd0218 2386a a7a392dd 2386b 9abf4086 2386c 29e8e4b7 2386d 66afd021 2386e 8a7a392d 2386f d9abf408 23870 629e8e4b 23871 766afd02 23872 18a7a392 23873 dd9abf40 23874 8629e8e4 23875 b766afd0 23876 218a7a39 23877 2dd9abf4
/tmp/wb 23878 08629e8e 23879 4b766afd 2387a 0218a7a3 2387b 92dd9abf 2387c 408629e8 2387d e4b766af 2387e d0218a7a 2387f 392dd9ab 23880 f408629e 23881 8e4b766a 23882 fd0218a7 23883 a392dd9a 23884 bf408629 23885 e8e4b766 23886 afd0218a 23887 7a392dd9 23888 abf40862 23889 9e8e4b76 2388a 6afd0218 2388b a7a392dd
/tmp/wb 2388c 9abf4086 2388d 29e8e4b7 2388e 66afd021 2388f 8a7a392d 23890 d9abf408 23891 629e8e4b 23892 766afd02 23893 18a7a392 23894 dd9abf40 23895 8629e8e4 23896 b766afd0 23897 218a7a39 23898 2dd9abf4 23899 08629e8e 2389a 4b766afd 2389b 0218a7a3 2389c 92dd9abf 2389d 408629e8 2389e e4b766af 2389f d0218a7a
/tmp/wb 238a0 392dd9ab 238a1 f408629e 238a2 8e4b766a 238a3 fd0218a7 238a4 a392dd9a 238a5 bf408629 238a6 e8e4b766 238a7 afd0218a 238a8 7a392dd9 238a9 abf40862 238aa 9e8e4b76 238ab 6afd0218 238ac a7a392dd 238ad 9abf4086 238ae 29e8e4b7 238af 66afd021 238b0 8a7a392d 238b1 d9abf408 238b2 629e8e4b 238b3 766afd02
/tmp/wb 238b4 18a7a392 238b5 dd9abf40 238b6 8629e8e4 238b7 b766afd0 238b8 218a7a39 238b9 2dd9abf4 238ba 08629e8e 238bb 4b766afd 238bc 0218a7a3 238bd 92dd9abf 238be 408629e8 238bf e4b766af 238c0 d0218a7a 238c1 392dd9ab 238c2 f408629e 238c3 8e4b766a 238c4 fd0218a7 238c5 a392dd9a 238c6 bf408629 238c7 e8e4b766
/tmp/wb 238c8 afd0218a 238c9 7a392dd9 238ca abf40862 238cb 9e8e4b76 238cc 6afd0218 238cd a7a392dd 238ce 9abf4086 238cf 29e8e4b7 238d0 66afd021 238d1 8a7a392d 238d2 d9abf408 238d3 629e8e4b 238d4 766afd02 238d5 18a7a392 238d6 dd9abf40 238d7 8629e8e4 238d8 b766afd0 238d9 218a7a39 238da 2dd9abf4 238db 08629e8e
/tmp/wb 238dc 4b766afd 238dd 0218a7a3 238de 92dd9abf 238df 408629e8 238e0 e4b766af 238e1 d0218a7a 238e2 392dd9ab 238e3 f408629e 238e4 8e4b766a 238e5 fd0218a7 238e6 a392dd9a 238e7 bf408629 238e8 e8e4b766 238e9 afd0218a 238ea 7a392dd9 238eb abf40862 238ec 9e8e4b76 238ed 6afd0218 238ee a7a392dd 238ef 9abf4086
/tmp/wb 238f0 29e8e4b7 238f1 66afd021 238f2 8a7a392d 238f3 d9abf408 238f4 629e8e4b 238f5 766afd02 238f6 18a7a392 238f7 dd9abf40 238f8 8629e8e4 238f9 b766afd0 238fa 218a7a39 238fb 2dd9abf4 238fc 08629e8e 238fd 4b766afd 238fe 0218a7a3 238ff 92dd9abf 23900 408629e8 23901 e4b766af 23902 d0218a7a 23903 392dd9ab
/tmp/wb 23904 f408629e 23905 8e4b766a 23906 fd0218a7 23907 a392dd9a 23908 bf408629 23909 e8e4b766 2390a afd0218a 2390b 7a392dd9 2390c abf40862 2390d 9e8e4b76 2390e 6afd0218 2390f a7a392dd 23910 9abf4086 23911 29e8e4b7 23912 66afd021 23913 8a7a392d 23914 d9abf408 23915 629e8e4b 23916 766afd02 23917 18a7a392
/tmp/wb 23918 dd9abf40 23919 8629e8e4 2391a b766afd0 2391b 218a7a39 2391c 2dd9abf4 2391d 08629e8e 2391e 4b766afd 2391f 0218a7a3 23920 92dd9abf 23921 408629e8 23922 e4b766af 23923 d0218a7a 23924 392dd9ab 23925 f408629e 23926 8e4b766a 23927 fd0218a7 23928 a392dd9a 23929 bf408629 2392a e8e4b766 2392b afd0218a
/tmp/wb 2392c 7a392dd9 2392d abf40862 2392e 9e8e4b76 2392f 6afd0218 23930 a7a392dd 23931 9abf4086 23932 29e8e4b7 23933 66afd021 23934 8a7a392d 23935 d9abf408 23936 629e8e4b 23937 766afd02 23938 18a7a392 23939 dd9abf40 2393a 8629e8e4 2393b b766afd0 2393c 218a7a39 2393d 2dd9abf4 2393e 08629e8e 2393f 4b766afd
/tmp/wb 23940 0218a7a3 23941 92dd9abf 23942 408629e8 23943 e4b766af 23944 d0218a7a 23945 392dd9ab 23946 f408629e 23947 8e4b766a 23948 fd0218a7 23949 a392dd9a 2394a bf408629 2394b e8e4b766 2394c afd0218a 2394d 7a392dd9 2394e abf40862 2394f 9e8e4b76 23950 6afd0218 23951 a7a392dd 23952 9abf4086 23953 29e8e4b7
/tmp/wb 23954 66afd021 23955 8a7a392d 23956 d9abf408 23957 629e8e4b 23958 766afd02 23959 18a7a392 2395a dd9abf40 2395b 8629e8e4 2395c b766afd0 2395d 218a7a39 2395e 2dd9abf4 2395f 08629e8e 23960 4b766afd 23961 0218a7a3 23962 92dd9abf 23963 408629e8 23964 e4b766af 23965 d0218a7a 23966 392dd9ab 23967 f408629e
/tmp/wb 23968 8e4b766a 23969 fd0218a7 2396a a392dd9a 2396b bf408629 2396c e8e4b766 2396d afd0218a 2396e 7a392dd9 2396f abf40862 23970 9e8e4b76 23971 6afd0218 23972 a7a392dd 23973 9abf4086 23974 29e8e4b7 23975 66afd021 23976 8a7a392d 23977 d9abf408 23978 629e8e4b 23979 766afd02 2397a 18a7a392 2397b dd9abf40
/tmp/wb 2397c 8629e8e4 2397d b766afd0 2397e 218a7a39 2397f 2dd9abf4 23980 08629e8e 23981 4b766afd 23982 0218a7a3 23983 92dd9a75 23984 87c6d206 23985 c689f562 23986 15c22d66 23987 54ded0da 23988 0f08b90d 23989 21f31cf2 2398a 68b1c2f6 2398b cd1ed3c7 2398c 507af0c5 2398d 326dd995 2398e 95363ab7 2398f ed06f52e
/tmp/wb 23990 25b599ac 23991 3d7e39d0 23992 254321df 23993 3ff11b41 23994 ee6de57e 23995 5fe6efd4 23996 17d1a492 23997 14651e08 23998 58447bae 23999 427dc072 2399a d8998404 2399b 1eb029cc 2399c 0445a015 2399d 0d00be00 2399e 6e42268f 2399f d03cc10b 239a0 fb81db7d 239a1 8631d051 239a2 4311be48 239a3 4bbc8dca
/tmp/wb 239a4 a18cab9c 239a5 5e981aff 239a6 a077872f 239a7 16519439 239a8 9954d0ea 239a9 99d5e9f1 239aa e07ea576 239ab 1daea04c 239ac bdd10a07 239ad a2b4ec4e 239ae ded5c9a0 239af 2ba1ae09 239b0 3d4bd95e 239b1 fb64457f 239b2 7bc35d65 239b3 2681b659 239b4 0ea6d53e 239b5 d28236fa 239b6 75045780 239b7 d46e6d8c
/tmp/wb 239b8 902f44d6 239b9 5ebb2f6b 239ba 69db133b 239bb 3d1a633f 239bc 002fbf75 239bd af982c83 239be df155a32 239bf 995efb77 239c0 9c8799e7 239c1 51575da2 239c2 37fce300 239c3 9aa36012 239c4 32fb1ab4 239c5 602683aa 239c6 aaaaaaaa 239c7 aaaaaaaa 239c8 aaaaaaaa 239c9 aaaaaaaa 239ca aaaaaaaa 239cb aaaaaaa8
}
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
txd txq1; txd txq2
ckw() { for zw in "$@"; do [ "$zw" -gt 0 ] 2>/dev/null && [ "$zw" -le 393216 ] || { echo "CF STOP wait value $zw"; exit 1; }; done; }
# 1) 量突发起点在核心计时器 2^17 圈里的相位 ph（UPC=0 时恒定）
GR="1 22410 $HD 0  1 22410 $H 0  1 22410 0 0"; PH=""
for v in 1 2 3; do frz 0 0; vmrun 6 9641c 60000 0  $GR  8 3fc8 2 60000  0 0 0 0; usleep 3000; zz=$(vmbuf | tail -1); echo "PH $zz"; set -- $zz; [ -n "$4" ] && { ph=$(( (0x$3 - (0x$4-0x$2)) & 0x1ffff )); echo "PH phase=$ph"; PH=$ph; }; done
[ -n "$PH" ] || { echo "CF STOP no phase"; exit 1; }
# 2) 发送口跟踪关掉（0x20002=0xf），只记接收口；按计时器相位写授权和冻结
ck() { printf %x $(( ($PH + $1) & 0x1ff00 )); }
sh3() { frz 1 0xf; G2="$GR"; [ -n "$NG" ] && G2="2 29 0 0"
 vmrun 6 9641c 60000 0  2 29 0 0  7 29 1ff00 $(ck 24576)  $G2  7 29 1ff00 $(ck $2)  1 10001 0 0  1 3fc0 0 0  0 0 0 0; usleep 4000
 /tmp/rr -a $SP | cut -d= -f2 > /tmp/s.o; nz=$(grep -vc '^00000000$' /tmp/s.o); ff=$(grep -vn '^00000000$' /tmp/s.o | head -1 | cut -d: -f1)
 echo "SH $1 off=$2 en=$(vs 0) ref=$(vs 5) nz=$nz first=$ff free=$(fr) err=$(g 0x20025,1)ng=$NG"; lk; }
NG=1; for v in 1 2 3 4; do sh3 ng$v 4000; done; NG=""
n=0; r=0; while [ $n -lt 9 ] && [ $r -lt 24 ] && [ $(el) -lt 62 ]; do r=$((r+1)); p 0x20024 0x1ff; sh3 r$r 4000; nz=${nz:-0}; ff=${ff:-0}
 if [ $nz -ge 2 ] && [ $nz -le 8 ] && [ $ff -gt 1 ]; then n=$((n+1)); dump $(( (ff-2)*128 )) rx$n 760; fi; done; gd b
