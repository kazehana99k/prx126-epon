# PRX126 EPON

让 PRX126（MaxLinear / 原 Intel PRX300 rev B）SFP+ 猫棒工作在 **10G-EPON**（10GBASE-PR，对称 10G）上。

原厂只给这类棒子配了 GPON / XGS-PON 固件，公开渠道找不到 EPON 固件。这里的做法是：在原厂 XGS-PON 固件的**内存副本**里加上自己写的代码，直接驱动芯片里已有的 EPON 硬件。不写闪存，断电就恢复原样。

> English: experimental work to run 10G-EPON on PRX126 SFP+ sticks by patching our own ARC code into the RAM copy of the stock XGS-PON firmware. Downstream lock and on-chip burst timing work; registration is not done yet. Start with [AGENTS.md](AGENTS.md) (English).

## 现在到哪一步

| 功能 | 状态 | 怎么验证的 |
|---|---|---|
| 10G-EPON 下行锁定 | ✅ | 真实光纤；锁定标志稳定，能读出 OLT 的 GATE 帧 |
| MPCP 时间同步 | ✅ | 真实光纤；`0x107a0` 跟随 GATE 时间戳 |
| 生成完整的上行突发（REGISTER_REQ） | ✅ | 内部环回分段收回来拼齐，逐位相同并能解码（用本地时钟，比线路慢 3%） |
| 收到发现 GATE 后按时触发突发 | ✅ | 真实光纤 + 激光锁死 + 发送使能关闭，在核心输出的跟踪口量；一次任务 37/37 次，误差 −28…+18 ns |
| 硬件 MACsec（GCM-AES-128）解密 | ✅ | 只在 MAC 内部环回里测过，没测过线速 |
| 把 EPON 突发真的用光发出去 | ❌ 没做过 | 激光提前量、极性、功率都没验证 |
| REGISTER 应答、LLID、REPORT | ❌ 没写 | |
| 注册上线、跑数据 | ❌ | |

**现在还不能拿来上网。**

## ⚠️ 先看这个

PON 是多人共用一根光纤。棒子在错误的时间发光，会让同一分光器下的所有人断网。动手前必须读 [docs/safety.md](docs/safety.md)。加载固件、改时钟和做实验的脚本都会先检查**激光硬件锁死**，没锁就停；安装工具和生成镜像的脚本不检查。唯一一次让激光亮起来，是戴着防尘帽、没接光纤时解锁验证这把锁本身。

## 目录

| 想了解 | 看这里 |
|---|---|
| 整体原理、数据怎么走 | [docs/overview.md](docs/overview.md) |
| 一步步复现 | [docs/howto.md](docs/howto.md) |
| 下行怎么锁定 | [docs/rx-lock.md](docs/rx-lock.md) |
| 上行突发怎么发 | [docs/tx-burst.md](docs/tx-burst.md) |
| 片上定时程序 | [docs/onchip-timing.md](docs/onchip-timing.md) |
| 哪些会让棒子重启或发光 | [docs/safety.md](docs/safety.md) |
| 还差什么 | [docs/roadmap.md](docs/roadmap.md) |
| 寄存器：已证实 | [registers/MANUAL.md](registers/MANUAL.md) |
| 寄存器：没证实，别当事实用 | [registers/UNPROVEN.md](registers/UNPROVEN.md) |

| 代码 | 内容 |
|---|---|
| `firmware/` | 加进 PON 固件的 ARC 代码、小汇编器、模拟器、测试、镜像生成脚本 |
| `epon/` | 10G-EPON 上行突发的编码器和解码器，时间戳差值表 |
| `host/` | 在棒子 Linux 侧运行的小工具（读写寄存器和固件内存），源码和编译好的文件 |
| `jobs/` | 在棒子上跑的 shell 脚本 |
| `tools/` | 电脑侧：串口中转、任务生成器、结果分析 |

## 不接硬件就能跑的测试

只要 Python 3，没有别的依赖：

```bash
make test
```

## 没有放进来的东西

- **原厂固件和它的反汇编**：版权不属于本项目。镜像生成脚本需要你从自己的棒子上复制一份，见 [howto](docs/howto.md)。
- **厂商源码**：SerDes 复位的步骤顺序参考了厂商驱动的行为，这里只有寄存器写入顺序，没有驱动代码。
- **原始抓包和日志**：含线路和设备标识。代码里的 MAC 都是测试用的假地址。
