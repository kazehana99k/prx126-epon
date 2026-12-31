# timeout=20
# 固件搜索路径指向内存盘（运行时参数，不写闪存）
P=/sys/module/firmware_class/parameters/path; echo "PT before=[$(cat $P)]"; echo -n /tmp/fw > $P; echo "PT after=[$(cat $P)] scan=$(md5sum /tmp/scan.bin | cut -c1-32) fw=$(ls /tmp/fw | tr '\n' ' ') lock=$(cat /sys/class/gpio/gpio504/value)"
