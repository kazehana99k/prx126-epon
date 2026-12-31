# timeout=40
# 在 /tmp/scan.bin 生成带补丁的 PON 固件（只在内存盘，不写闪存），装 fwp 工具和参数库
mkdir -p /tmp/fw; cp /lib/firmware/prx_xpon_fw_b.bin /tmp/scan.bin; [ "$(md5sum /tmp/scan.bin | cut -c1-32)" = 73f0a56589ec2101514c1c6d37071a13 ] || { echo "MK orig md5"; exit 1; }
base64 -d > /tmp/c.gz <<'B64'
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
B64
gzip -dc /tmp/c.gz > /tmp/c.bin; dd if=/tmp/c.bin of=/tmp/scan.bin bs=4 seek=10788 conv=notrunc 2>/dev/null
printf '\070\017\200\000' | dd of=/tmp/scan.bin bs=4 seek=10780 conv=notrunc 2>/dev/null
printf '\050\013\167\200' | dd of=/tmp/scan.bin bs=4 seek=5364 conv=notrunc 2>/dev/null
printf '\327\310\340\356' | dd of=/tmp/scan.bin bs=4 seek=50537 conv=notrunc 2>/dev/null
echo "MK scan md5 $(md5sum /tmp/scan.bin | cut -c1-32) want 3c69f1c4211da248435df5624817e67c"; [ "$(md5sum /tmp/scan.bin | cut -c1-32)" = 3c69f1c4211da248435df5624817e67c ] || exit 1
base64 -d > /tmp/fwp.gz <<'B64'
H4sIAAAAAAAC/51UPWwTSRT+Zna9rI0j1sGJKFLsot2ckygiARsSsIRBcMpJV3BHAQUC8mOTQLAt
2xFBQsJCKVwExOku0nUkIhSc5PJ0SNekuAIadBVCIkhGggYaGqgizJuZXccgi4KVZuf9fG/em/fe
vJsnf/6RcYbWx2HSn4FJWVL8irAYUTZ0JHwUa/0lFVpUCyHA8jWhKri/gC0g1ke7IfRFQCP6EaHU
Avb4S6dlzlTe/ILOn7FN2iJqrU3H8B2ftvrIcXVYbgiaa9DOrTMkjsYbeCcBmaqTDoEnH4SqpHej
yDwWYrJhRD8XtJVBQ+x//AqkTfCUGVp/0A3dpzcFfecj0P+s+WnwCViPjZcCf+c1TDrjg/Lzp9P/
AdH9c9BIP+77iLh8178inu4NjEqbdWJaNqsO+dBT5umN7ll0CRHx4ZR50eKzE0N0zg/bsgqELGZj
r5CZyNSULhFPmW/RXRO12+Z7a7IewX0267uRrMcx5udik3KRDnKhMMbyShi6GwGPDeIfIe//G3p/
mdazZpP8Xfbr5tCd1sSd+EXbieKYFdyV6ISK7dgRWZvGewerG06Q03QYnHkTXj2MkbqOJEPCoTjG
NNQcDQ3nG/H87vvQ22pWluH0ZaqeSS5VvqoSdxymtiHfAT0HGe+63xO5QKbyYCy7hgXS3/f151Vd
KJ6GsndNxClRPLVsLHsUDx84NdSTQVw2bO2ss3IVWMmDjz492hz+CzrpZB17/lP18Kage/ebW8F5
Xp16vmv2Fq0q68o4lNcXKq9Wy6eg71J1XcpTT1i9GeIZ8YvEcxnXErjAeOHm/8ODiJBfiSP+HvFG
LIMdkh+AyCDwk+WRDSN/TVUb5cu/2410F+11Yw/dt49Viw7TJ4zRAexiDyec3waAtSd01lOwmHrj
8MzmFtW5N3hLrCpraQa5/vr8taUvcOxrnND5NUmQvi/QC3nQb22YE4TpbcPwDphzhIm1YbQOmCJh
dgaYoO9u0zzp1Nei/4Iz2kaQSyNRzC6Zb01QlMtiIX/h6lRh0ceM+fNNYuRoDvkT2qB6vpK8moVR
yi9vzcJ0Jzt0srO+sMPI6P4DydTBQ2Pjk1PTM9lc7lrxsJ3PVubn8lf2lQvTV7IVOzc5N79Qykak
rpTNLZSzM3ahZC+UJy9lI4CUl2cLpQppi/PXSaRk+flsqWTjM2Hs7FR8BgAA
B64
gzip -dc /tmp/fwp.gz > /tmp/fwp; chmod +x /tmp/fwp; [ "$(md5sum /tmp/fwp | cut -c1-32)" = de761a9bd4a07a8f31251be9b8bc197c ] && echo "MK fwp ok" || { echo "MK fwp md5"; exit 1; }
cat > /tmp/as.lib <<'EOL'
sa() { printf '%x' $((0x96010+$1*4)); }
rw() { timeout 3 /tmp/fwm r $(sa $1) 1 | cut -d= -f2; }
sw() { timeout 3 /tmp/fwp $(sa $1) $2; }
hw() { timeout 5 /tmp/rr -a 0x52,1 2>/dev/null | cut -d= -f2; }
osg() { D=/sys/class/pon_mbox/pon_mbox0/device; timeout 6 pon osg $D/eeprom50 $D/eeprom51 </dev/null 2>&1 | tr ' ' '\n' | grep -E '^(bias|rx_los)=' | tr '\n' ' '; }
lockok() { [ "$(cat /sys/class/gpio/gpio504/value)" = 1 ] && [ "$(cat /sys/class/gpio/gpio504/direction)" = out ] && kill -0 $(cat /tmp/wd.pid) 2>/dev/null; }
sig() { timeout 3 /tmp/rr -a 0x44,1 0x45,1 | cut -d= -f2 | tr '\n' ' '; }
boots() { dmesg | grep -c "FW version"; }
st() { echo "EN=$(rw 0) N=$(rw 1) 1000d=$(rw 10) tr=$(rw 11) hash=$(rw 12) base=$(rw 8) ctrl=$(rw 13) hb=$(rw 14)"; }
# vmrun op a b c op a b c ... : 装入步骤并执行一次；vmbuf 打印结果字
vmrun() { a=$((0x96440)); while [ $# -gt 0 ]; do l=""; i=0; while [ $# -gt 0 ] && [ $i -lt 16 ]; do l="$l $1"; shift; i=$((i+1)); done; timeout 3 /tmp/fwp $(printf %x $a) $l || { echo "VM write fail"; return 1; }; a=$((a+4*i)); done
 timeout 3 /tmp/fwp 96404 96440 96800 96e00 0 0 0 ${VT:-4c000}; timeout 3 /tmp/fwp 96400 1; q=0; while [ "$(vs 0)" = 00000001 ] && [ $q -lt 50 ]; do usleep 10000; q=$((q+1)); done; }
vs() { timeout 3 /tmp/fwm r $(printf %x $((0x96400+$1*4))) 1 | cut -d= -f2; }
vmbuf() { e=$((0x$(vs 2))); n=$(((e-0x96800)/4)); echo "VMSTAT en=$(vs 0) steps=$(vs 4) refused=$(vs 5) words=$n"; b=$((0x96800)); while [ $n -gt 0 ]; do k=$n; [ $k -gt 64 ] && k=64; timeout 3 /tmp/fwm r $(printf %x $b) $(printf %x $k) | cut -d= -f2 | tr '\n' ' '; b=$((b+4*k)); n=$((n-k)); done; echo; }
# pair scanner: pinit MODE ; prun NMAX ; pst ; plog
pinit() { sw 0 0; sw 1 0; sw 13 0; sw 16 $1; sw 17 96800; sw 18 96e00; sw 19 0; case $1 in 1) sw 7 ffffffff; sw 8 80000000; sw 9 0; sw 10 0; sw 11 0; sw 12 0;; 2) sw 7 0; sw 8 1; sw 9 0; sw 10 1; sw 11 0; sw 12 0;; 3) sw 7 0; sw 8 1; sw 9 0; sw 10 2; sw 11 0; sw 12 2;; esac; }
prun() { sw 2 $1; sw 0 1; }
pst() { echo "EN=$(rw 0) N=$(rw 1) I=$(rw 7):$(rw 8) J=$(rw 9):$(rw 10) L=$(rw 11):$(rw 12) hits=$(rw 13) maxpause=$(rw 19)"; }
plog() { e0=$((0x$(rw 17))); a0=$((0x96800)); while [ $a0 -lt $e0 ]; do echo "PL $(timeout 3 /tmp/fwm r $(printf %x $a0) 8 | cut -d= -f2 | tr '\n' ' ')"; a0=$((a0+32)); done; }
EOL
cat > /tmp/as.tab <<'EOT'
/tmp/fwp 96060 10010 1f03aa ffffffff 10018 0 ffffffff 10019 0 7ffff 10040 0 1 100c0 3ff 800003ff 100c1 3ff 800003ff 100c2 80000000 || { echo "AS WRITE FAIL"; exit 1; }
/tmp/fwp 960b0 800003ff 100c3 4 35 100e2 0 1 100e4 1 1 100e5 0 8 100ed 0 1 10300 0 f55 10342 || { echo "AS WRITE FAIL"; exit 1; }
/tmp/fwp 96100 0 2 10343 0 15 10358 0 1 1035a 0 ff 10402 9d5b 3ffff 10403 640 ffff 10408 301 707 || { echo "AS WRITE FAIL"; exit 1; }
/tmp/fwp 96150 10420 0 1 10440 5 1f 10500 202c3 713ff 10502 301 707 10520 118 1ff 10600 47 ff 10622 80 || { echo "AS WRITE FAIL"; exit 1; }
/tmp/fwp 961a0 f3 10790 2 7 107a1 0 7 107a8 0 1 10020 1 1 3f81 275118 c 10623 0 11ff7 107a2 || { echo "AS WRITE FAIL"; exit 1; }
/tmp/fwp 961f0 0 ffffffff 107a3 0 ffffffff 107a4 8 ff00ff 107b0 0 f00000f7 107b1 0 3fff 107b2 0 f3ffffff 107b3 0 ffffffff || { echo "AS WRITE FAIL"; exit 1; }
/tmp/fwp 96240 107b4 0 f 107b5 0 f 107b6 0 f 107ba 0 7f 10011 4 f 10000 2 10 || { echo "AS WRITE FAIL"; exit 1; }
/tmp/fwp 96010 0 0 0 1 4c40 200 2e 0 0 0 0 0 0 0 0 a5c0de02 0 96800 96e00 0 || { echo "AS WRITE FAIL"; exit 1; }
EOT
echo "MK fwpath $(cat /sys/module/firmware_class/parameters/path) files: $(ls /tmp/fw | tr '\n' ' ')"
