# timeout=60
# 修时钟：PON 固件重载后 PLL5 / CGU 会被写坏。UPC 必须先为 0。
. /tmp/as.lib
lockok || { echo "CF STOP lock"; exit 1; }
c() { /tmp/mmr 0x162000c4 0x162000c8 0x162000cc 0x16200140 | cut -d= -f2 | tr '\n' ' '; }
pon rs 0x3ff8 1 >/dev/null
/tmp/mmw8 0x16200140 0xffffffff 0x12009099 >/dev/null; /tmp/mmw 0x162000c8 0xffffffff 0x01000047 >/dev/null; /tmp/mmw 0x162000cc 0xffffffff 0x1004007d >/dev/null; /tmp/mmw 0x162000c4 0xffffffff 0x50000003 >/dev/null; sleep 1
LIGHTOK=1 sh /tmp/rst3.sh > /tmp/r.txt 2>&1; grep -E "^(refclk|sram|release|STOP|end)" /tmp/r.txt | cut -c1-140 | sed 's/^/CF /'
echo "CF end clk $(c) $(osg) sig=$(sig) hw=$(hw) boots=$(boots) 68=$(/tmp/mmr 0x18c40068 | cut -d= -f2) serdes=$(/tmp/mmr 0x18c40020 0x18c40030 0x18c40050 0x18c40000 | cut -d= -f2 | tr '\n' ' ') 3ff8=$(/tmp/rr -a 0x3ff8,1 | cut -d= -f2) lock=$(cat /sys/class/gpio/gpio504/value) wd=$(wc -l < /tmp/wd.log 2>/dev/null)"
