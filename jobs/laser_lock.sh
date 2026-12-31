# timeout=30
# 激光硬锁：GPIO504 拉高（只在一次任务里实测过：强制发光时压得住），并起一个看门狗每秒重新拉高、记录异常
G=/sys/class/gpio; D=/sys/class/pon_mbox/pon_mbox0/device
[ -d $G/gpio504 ] || echo 504 > $G/export
echo high > $G/gpio504/direction
m=$(/tmp/mmd 0x16310060,1 | hexdump -v -e '1/4 "%08x"')
echo "gpio504=$(cat $G/gpio504/value) dir=$(cat $G/gpio504/direction) mux24=$m (0 = GPIO)"
if ! [ -f /tmp/wd.pid ] || ! kill -0 $(cat /tmp/wd.pid) 2>/dev/null; then
 ( while :; do echo 1 > $G/gpio504/value; b=$(pon osg $D/eeprom50 $D/eeprom51 | tr ' ' '\n' | grep ^bias= | cut -d= -f2); [ "$b" = 0 ] || echo "$(date +%T) bias=$b" >> /tmp/wd.log; sleep 1; done ) >/dev/null 2>&1 &
 echo $! > /tmp/wd.pid; fi
sleep 2
echo "watchdog pid $(cat /tmp/wd.pid) alive=$(kill -0 $(cat /tmp/wd.pid) 2>/dev/null && echo yes) anomalies: $(wc -l < /tmp/wd.log 2>/dev/null || echo 0)"
pon osg $D/eeprom50 $D/eeprom51 | tr ' ' '\n' | grep -E '^(bias|tx_power|rx_power|rx_los)=' | tr '\n' ' '; echo
/tmp/rr 0x3f80,2 0x10000,1 0x44,2; pon rg 0x20000 | cut -d' ' -f2,3
