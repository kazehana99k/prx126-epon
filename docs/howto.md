# 一步步复现

先读 [safety.md](safety.md)。

## 需要什么

- PRX126 猫棒，PON 固件 `xpon 3.21.0.3.16`（md5 `73f0a56589ec2101514c1c6d37071a13`）。版本不同时，固件内地址全部作废，脚本会拒绝运行。
- 棒子上是 8311 社区系统，能用 root 登录串口（提示符形如 `root@…#`）。实测的板子是 SAM-S10000E。
- 能接棒子串口的 SFP 板，115200。
- 一台有 Python 3 的 macOS 或 Linux 电脑。

## 1. 先在电脑上跑测试

```bash
make test
```

## 2.（可选）自己生成镜像

`jobs/pair_mk.sh` 已经带好了补丁，会直接在棒子上改它自己的原厂镜像，所以这一步不是必须的。改了 `firmware/` 里的代码才需要：把棒子上的 `/lib/firmware/prx_xpon_fw_b.bin` 复制到电脑，然后

```bash
python3 firmware/build_image.py prx_xpon_fw_b.bin --update-job
```

再重新生成依赖它的任务（`tim_tab.sh`、`tim2.sh`、`gate_dry.sh`、`gate_real.sh`）：

```bash
make jobs
```

没有改动时，得到的镜像 md5 应为 `3c69f1c4211da248435df5624817e67c`。

## 3. 连上棒子

```bash
python3 tools/bridge.py --allow-write
```

在这个窗口里自己登录棒子，然后别关。它监视 `work/cmd/`：放进去的 `NAME.sh` 会发到棒子上执行，结果写到 `work/out/NAME.txt`。写闪存、改系统设置的命令始终会被拒绝。不加 `--allow-write` 时还会多拒绝一些写操作，本仓库的部分任务也跑不了。**这只是粗略的防呆，不是安全保证**：[safety.md](safety.md) 里的危险寄存器只拦得住一部分直接写法，所以只放自己看过的脚本。

放任务时先用别的名字，再改名，避免读到半个文件：

```bash
cp jobs/laser_lock.sh work/cmd/a1.tmp && mv work/cmd/a1.tmp work/cmd/a1.sh
```

脚本第一行的 `# timeout=N` 是秒数，从开始发送算起；串口发送约每 KB 1.8 秒。

## 4. 每次开机后的顺序

光纤**拔着**，一个一个跑，每个都看输出再继续：

1. `install_tools.sh`：装基本工具
2. `laser_lock.sh`：锁激光。输出应为 `gpio504=1 dir=out mux24=00000000`，看门狗 `alive=yes`
3. `install_mmw2`、`3`、`4`、`5`、`6`、`8`、`install_mmwg`、`install_fwm`、`install_ww2`、`install_crw`、`install_wb`
4. `lt_off.sh`：关掉固件的 loop timing，否则一来光就把时钟改回 XGS-PON
5. `pair_mk.sh`：生成带补丁的镜像
6. `fw_path.sh`：让驱动从 `/tmp/fw` 找固件
7. `pair_load.sh`：加载并自检

   想用能注册的新程序，第 5–7 步换成：`onu_mk.sh` → `fw_path.sh` → `onu_load.sh`。加载后它不动作，要由主机侧填好状态区才会工作，见 [registration.md](registration.md)。第 5 节的实验脚本用的是旧程序，不能和它混用。
8. 只有时钟不对时才跑 `clk_fix.sh`。正确值：`0x162000c4`=50000003、`0x162000cc`=1004007d、`0x16200140`=12009099

## 5. 实验

| 脚本 | 光纤 | 做什么 |
|---|---|---|
| `raw11.sh` | 拔 | 环回里发一个完整 EPON 突发，再收回来 |
| `tim_tab.sh` | 拔 | 装突发内容和时间戳表；`tim2.sh`、`gate_dry.sh`、`gate_real.sh` 需要它 |
| `tim2.sh` | 拔 | 用模拟的 GATE 测定时程序 |
| `gate_dry.sh` | 拔 | 真实 GATE 流程的空跑，用环回时钟 |
| `lock_fifo.sh` | 插（激光锁死） | 锁定下行，读出 GATE 帧 |
| `gate_real.sh` | 插（激光锁死） | 收真实 GATE，按时触发突发；不发光 |

`gate_dry.sh` 会在环回里把 UPC 切到 1，请先读 safety.md 里关于 `0x3ff8` 的部分。

分析。`tim2.sh` 的输出用第一条，`gate_dry.sh` 和 `gate_real.sh` 的用第二条；合格标准写在两个脚本开头。

```bash
python3 tools/ana_tim.py work/out/NAME.txt
```

```bash
python3 tools/ana_gate.py work/out/NAME.txt
```

实验输出可能带有你线路的标识，`work/` 不进 git，也不要公开。
