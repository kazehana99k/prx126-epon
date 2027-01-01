# PRX126 EPON

让 PRX126（MaxLinear / 原 Intel PRX300 rev B）SFP+ 猫棒工作在 **10G-EPON**（10GBASE-PR，对称 10G）上。

原厂只给这类棒子配了 GPON / XGS-PON 固件，公开渠道找不到 EPON 固件。这里的做法是：在原厂 XGS-PON 固件的**内存副本**里加上自己写的代码，直接驱动芯片里已有的 EPON 硬件。不写闪存，断电就恢复原样。

> English: experimental work to run 10G-EPON on PRX126 SFP+ sticks by patching our own ARC code into the RAM copy of the stock XGS-PON firmware. Registration, OAM and login on a real OLT work; user traffic is not connected yet. Start with [AGENTS.md](AGENTS.md) (English).

## 现在到哪一步

| 功能 | 状态 | 怎么验证的 |
|---|---|---|
| 10G-EPON 下行锁定 | ✅ | 真实光纤；锁定标志稳定，能读出 OLT 的 GATE 帧 |
| MPCP 时间同步 | ✅ | 真实光纤；`0x107a0` 跟随 GATE 时间戳 |
| 上行突发（芯片自己的 EPON 引擎） | ✅ | 真实光纤；OLT 收下并应答 |
| 注册：REGISTER、LLID、REGISTER_ACK、REPORT | ✅ | 真实 OLT；3 分钟不掉线，约 15.7 万次 REPORT，0 错误 |
| OAM 保持在线 | ✅ | 真实 OLT；下行走正规通路到 `gem-omci` |
| 登录认证 | ✅ | 真实 OLT；注册后约半秒完成。代码不在本仓库 |
| 硬件 MACsec（GCM-AES-128）解密 | ✅ | 只在 MAC 内部环回里测过，没测过线速 |
| 收到真实的下行业务报文 | ✅ 少量 | 登录后收到一帧加密的 IPv6 路由通告，软件解密、校验通过 |
| 硬件解密接到 PON 一侧 | ❌ 没做 | 现在靠软件解，只够验证 |
| 上行普通数据 | ❌ 没通 | 现在只能发 60 字节以内的帧 |
| 和主机 / 路由器一侧接通、测速 | ❌ | |

**现在还不能拿来上网。**

## ⚠️ 先看这个

PON 是多人共用一根光纤。棒子在错误的时间发光，会让同一分光器下的所有人断网。动手前必须读 [docs/safety.md](docs/safety.md)。加载固件、改时钟和做实验的脚本都会先检查**激光硬件锁死**，没锁就停；安装工具和生成镜像的脚本不检查。本仓库里**没有**会解锁激光的脚本。作者自己的真光测试，是在作者自己的线路上、有时限和自动锁回的条件下做的。

## 目录

| 想了解 | 看这里 |
|---|---|
| 整体原理、数据怎么走 | [docs/overview.md](docs/overview.md) |
| 一步步复现 | [docs/howto.md](docs/howto.md) |
| 下行怎么锁定 | [docs/rx-lock.md](docs/rx-lock.md) |
| 上行突发怎么发 | [docs/tx-burst.md](docs/tx-burst.md) |
| 片上定时程序（旧办法） | [docs/onchip-timing.md](docs/onchip-timing.md) |
| **怎么注册上的** | [docs/registration.md](docs/registration.md) |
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
