# timeout=30
# 关掉 PON 固件的 loop timing 状态机（把固件里的模式字节改成 2）。只改固件内存，不写闪存，重启后失效。
[ -x /tmp/fwm ] || { echo "STOP: 先跑 jobs/install_fwm.sh"; exit 1; }
[ "$(md5sum /lib/firmware/prx_xpon_fw_b.bin | cut -d' ' -f1)" = "73f0a56589ec2101514c1c6d37071a13" ] || { echo "STOP: 固件版本不对"; exit 1; }
/tmp/fwm lt 2
[ "$(/tmp/fwm r 829bc 1 | cut -c16-17)" = 02 ] && echo "LT OFF ok" || { echo "LT OFF FAILED"; exit 1; }
timeout 8 pon ocg </dev/null | tr ' ' '\n' | grep loop_timing | tr '\n' ' '; echo
