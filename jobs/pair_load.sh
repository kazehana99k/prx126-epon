# timeout=118
# 加载带扫描代码的 PON 固件（/tmp/scan.bin，仅内存），恢复 EPON 设置，自检；失败自动换回原版。光纤可以插着，激光硬锁必须在。
. /tmp/as.lib
lockok || { echo "AS STOP lock"; exit 1; }
cat > /tmp/rec.sh <<'EOR'
# 重载 PON 固件，不重启棒子。激光硬锁必须一直在。
D=/sys/class/pon_mbox/pon_mbox0/device; G=/sys/class/gpio
o() { timeout 6 pon osg $D/eeprom50 $D/eeprom51 </dev/null 2>&1 | tr ' ' '\n' | grep -E '^(bias|tx_power|rx_los)=' | tr '\n' ' '; }
lk() { echo "lock=$(cat $G/gpio504/value)/$(cat $G/gpio504/direction) wd=$(kill -0 $(cat /tmp/wd.pid) 2>/dev/null && echo alive) mux=$(/tmp/mmr 0x16310060 | cut -d= -f2)"; }
[ "$(cat $G/gpio504/value)" = 1 ] && [ "$(cat $G/gpio504/direction)" = out ] && kill -0 $(cat /tmp/wd.pid) || { echo "FR STOP lock"; exit 1; }
case "$(o)" in *bias=0\ *) ;; *) echo "FR STOP bias $(o)"; exit 1;; esac
echo "FR before $(o) $(lk)"
timeout 40 pon reset 3 </dev/null > /tmp/rst.out 2>&1; echo "FR reset rc=$? $(head -2 /tmp/rst.out | tr '\n' ' ')"
i=0; while [ $i -lt 10 ]; do b="$(o)"; echo "FR t$i $b"; case "$b" in *bias=0\ *) ;; *) echo 1 > $G/gpio504/value; echo "FR !!!! BIAS $b $(lk)";; esac; h=$(timeout 3 /tmp/rr -a 0x52,1 2>/dev/null | cut -d= -f2); [ "$h" = 8787070f ] && break; sleep 1; i=$((i+1)); done
echo "FR hw=$h $(lk)"; [ "$h" = 8787070f ] || exit 2
timeout 5 /tmp/fwm lt 2 | tail -1 | sed 's/^/FR lt /'
echo "FR clk $(/tmp/mmr 0x162000c4 0x162000c8 0x162000cc 0x16200140 | cut -d= -f2 | tr '\n' ' ')"
for c in "0x3f80 0" "0x44 0x6d7fc" "0x45 0x12000" "0x41 0x120" "0x10000 0" "0x10010 0x001f03aa" "0x3f81 0x00275110" "0x10020 1" "0x20000 0" "0x10440 5" "0x10420 0"; do pon rs $c | grep -v errorcode=0; done
cat > /tmp/rst3.sh <<'EOS'
# timeout=100
# v2：按原厂驱动 prx300_ref_clk_sel 的 EPON 分支（模式 7/8）在 PHY 保持复位时置 0x16200140 bit3（P2_SEL），bit4（SW_REFCLK_EN）必须保持 1，清掉后 SerDes 没有参考时钟、复位起不来（v04var 实测）。
# 手工做一次完整的 SerDes PHY 复位，让 EPON 速率设置（0x18c40020/30/50）生效。仿照驱动 prx300_serdes_init 的顺序。
# 要求：激光硬锁、loop timing 已关。单独运行时还要求无光；LIGHTOK=1 跳过无光检查。不写闪存。
D=/sys/class/pon_mbox/pon_mbox0/device; G=/sys/class/gpio; W=/tmp/mmw; X=/tmp/mmw5; V=/tmp/mmw2; C=/tmp/mmw8
q() { pon rs $1 $2 | grep -v "errorcode=0"; }
o() { pon osg $D/eeprom50 $D/eeprom51 2>&1 | tr ' ' '\n' | grep -E '^(bias|rx_los)=' | tr '\n' ' '; }
s() { echo "$1: rcu $(/tmp/mmr 0x16100010 0x16100014 | cut -d= -f2 | tr '\n' ' ') app $(/tmp/mmr 0x18c40000 0x18c40008 0x18c40010 0x18c40020 0x18c40030 0x18c40050 0x18c0405c 0x18c0c020 | tr '\n' ' ') pll $(/tmp/mmr 0x162000cc 0x162000c4 | cut -d= -f2 | tr '\n' ' ')"; }
for x in $W $X $V $C /tmp/mmr /tmp/fwm; do [ -x $x ] || { echo "STOP: missing $x"; exit 1; }; done
[ "$(cat $G/gpio504/value)" = 1 ] && kill -0 $(cat /tmp/wd.pid) 2>/dev/null || { echo "STOP lock"; exit 1; }
[ "${LIGHTOK:-0}" = 1 ] || case "$(o)" in *rx_los=1*) ;; *) echo "STOP: light present"; exit 1;; esac
[ "$(/tmp/fwm r 829bc 1 | cut -c16-17)" = 02 ] || { echo "STOP: loop timing not off"; exit 1; }
s before; echo "if_clk before: $(/tmp/mmr 0x16200140)"
/tmp/rr -a 0x10400,1024 > /tmp/e_before
cr() { a=$(/tmp/rr -a 0x10404,1 0x10404,1 0x10404,1 0x10404,1 0x1040f,1 0x1040f,1 0x1040f,1 | cut -d= -f2 | tr "\n" " "); echo "counters: $a"; }; cr
q 0x3f80 0x0; q 0x10000 0
$W 0x18c40000 0x04000000 0 >/dev/null            # rx off
$W 0x18c40000 0x3 0x3 >/dev/null                 # hold both halves
$X 0x16100010 0x400 0x400 >/dev/null; usleep 200000; s "phy reset asserted"
echo "if_clk: $($C 0x16200140 0x38 ${IFCLK:-0x18})"
[ "$(timeout 5 /tmp/rr -a 0x52,1 2>/dev/null | cut -d= -f2)" = 8787070f ] && echo "mailbox ok after P2_SEL" || echo "!!!! mailbox dead after P2_SEL"
$X 0x18c40008 0x2 0x0 >/dev/null                 # ext_ld_done off
$V 0x18c40020 0x3d 0x31 >/dev/null; $V 0x18c40030 0xff7f077f 0x2100067b >/dev/null; $W 0x18c40000 0xf80500 0x400 >/dev/null
/tmp/mmw 0x18c40050 0x3f1fff 0x290549 >/dev/null
$W 0x162000cc 0xfff 0x7d >/dev/null; $W 0x162000c4 0x03fffffc 0 >/dev/null
$W 0x162000c4 0x80000000 0 >/dev/null; $W 0x162000c4 0x80000000 0x80000000 >/dev/null; usleep 300000
$W 0x18c40000 0x10000 0x10000 >/dev/null
echo "refclk ok bit30: $(/tmp/mmr 0x18c40000 | cut -d= -f2)"
$X 0x16100010 0x400 0x0 >/dev/null; usleep 100000
$X 0x18c40008 0x1 0x0 >/dev/null
i=0; while [ $i -lt 20 ]; do v=$(/tmp/mmr 0x18c40008 | cut -d= -f2); case $v in *[4567cdef]) break;; esac; i=$((i+1)); usleep 50000; done; echo "sram init: reg8=$v after $i polls"
$X 0x18c40008 0x2 0x2 >/dev/null
$X 0x18c0c020 0x8000 0x8000 >/dev/null
$W 0x18c40000 0x3 0x0 >/dev/null
i=0; while [ $i -lt 20 ]; do v=$(/tmp/mmr 0x18c40000 | cut -d= -f2); case $v in [0-3c-f]*|4*|8*) c=${v%???????}; case $c in 0|4|8|c) break;; esac;; esac; i=$((i+1)); usleep 50000; done; echo "release: reg0=$v after $i polls"
sleep 1; s "after reset"
q 0x10020 1; q 0x10000 2; q 0x3f80 0x80000000; sleep 1
echo "pon: $(/tmp/rr -a 0x10000,1 0x10020,1 0x3f80,1 0x1040f,1 | tr '\n' ' ') fw: $(timeout 8 pon version_get </dev/null 2>&1 | cut -c1-40) mode=$(/tmp/fwm r 829bc 1)"
echo "end: lock=$(cat $G/gpio504/value) $(o) wdlog=$(cat /tmp/wd.log 2>/dev/null | wc -l)"
dmesg | tail -5 | grep -v "8311\]" | cut -c1-160
echo "if_clk after: $(/tmp/mmr 0x16200140) pll5cfg1=$(/tmp/mmr 0x162000c8)"; cr
/tmp/rr -a 0x10400,1024 > /tmp/e_after; echo "epon diff: $(awk -F= 'NR==FNR{a[$1]=$2;next} a[$1]!=$2{printf "%s:%s>%s ", $1,a[$1],$2}' /tmp/e_before /tmp/e_after | cut -c1-600)"
echo "hw=$(/tmp/rr -a 0x52,1 | cut -d= -f2)"
EOS
LIGHTOK=1 sh /tmp/rst3.sh > /tmp/r.txt 2>&1; grep -E "^(sram|release|STOP|!!!!|pon:|if_clk after|end)" /tmp/r.txt | sed 's/^/FR /' | cut -c1-260
echo "FR end $(o) $(lk) 44/45=$(/tmp/rr -a 0x44,2 | cut -d= -f2 | tr '\n' ' ') 3f80=$(/tmp/rr -a 0x3f80,2 | cut -d= -f2 | tr '\n' ' ') lt=$(/tmp/fwm r 829bc 1 | cut -d= -f2) clk=$(/tmp/mmr 0x162000c4 0x162000c8 0x162000cc 0x16200140 | cut -d= -f2 | tr '\n' ' ')"
EOR
fallback() { rm -f /tmp/fw/prx_xpon_fw_b.bin; sh /tmp/rec.sh > /tmp/fb.txt 2>&1; echo "AS FALLBACK to stock fw: $(grep '^FR end' /tmp/fb.txt | cut -c1-200) boots=$(boots)"; exit 1; }
b0=$(boots); cp /tmp/scan.bin /tmp/fw/prx_xpon_fw_b.bin; sh /tmp/rec.sh > /tmp/rec.txt 2>&1; grep -E '^FR (hw|end|!!!!|STOP|t[0-9])' /tmp/rec.txt | cut -c1-230
[ "$(hw)" = 8787070f ] || fallback
a=$(rw 14); sleep 1; b=$(rw 14); echo "AS hook counter $a -> $b boots $b0 -> $(boots) sig=$(sig)"; [ -n "$b" ] && [ "$a" != "$b" ] || fallback
d=0; x=$((0x96400)); while [ $x -lt $((0x97f00)) ]; do v=$(timeout 3 /tmp/fwm r $(printf '%x' $x) 1 | cut -d= -f2); [ "$v" = 17625496 ] || break; x=$((x+64)); done; echo "AS stack untouched up to $(printf '%x' $x)"; [ $x -gt $((0x97400)) ] || fallback
sh /tmp/as.tab || fallback
t0=$((0x$(/tmp/rr -a 0x29,1 | cut -d= -f2))); u0=$(cut -d' ' -f1 /proc/uptime); sleep 1; t1=$((0x$(/tmp/rr -a 0x29,1 | cut -d= -f2))); echo "AS timer $t0 $t1 $u0 $(cut -d' ' -f1 /proc/uptime)"
pinit 0; prun 3e8; i=0; while [ "$(rw 0)" = 00000001 ] && [ $i -lt 60 ]; do usleep 50000; i=$((i+1)); done; echo "AS defaults 1000 (want EN=3 N=3e8 hits=0): $(pst) hw=$(hw)"
sw 5 14; pinit 1; prun 40; usleep 500000; echo "AS control, threshold 20 ticks (want many hits): $(pst)"; plog | head -2; sw 5 200; pinit 0
vmrun 1 10440 1f 0  2 10440 0 0  1 10440 5 0  2 10440 0 0  1 48 0 0  1 1000a 0 0  0 0 0 0; echo "AS vm selftest (want refused=2, 1f 5): $(vmbuf | tr '\n' ' ')"
echo "AS clk $(/tmp/mmr 0x162000c4 0x162000c8 0x162000cc 0x16200140 | cut -d= -f2 | tr '\n' ' ')"
sw 0 0; echo "AS end boots=$(boots) $(osg) sig=$(sig) hw=$(hw) lt=$(timeout 3 /tmp/fwm r 829bc 1)"
