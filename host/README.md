# 棒子侧的小工具

不依赖 libc 的大端 MIPS 静态程序。平时不用手工编译：`jobs/install_*.sh` 自带压缩好的文件，校验 md5 后装到 `/tmp`。`fwp` 由 `pair_mk.sh` 装。

数字格式：`mmr`、`mmd`、`mmw*`、`rr` 的十六进制数**必须写 `0x`**，否则当十进制；`wb`、`ww2`、`fwm`、`fwp` 一律按十六进制读。

| 工具 | 用途 |
|---|---|
| `mmr ADDR…` | 读 SoC 寄存器 |
| `mmd` | 按字转储 SoC 地址 |
| `mmw*` `ADDR MASK VAL` | 改 SoC 寄存器。每个只允许写一小组地址，名单写在对应的 install 脚本里；基本的 `mmw` 是 `0x162000c4`、`c8`、`cc`、`0x18c40000`、`0x18c40050` |
| `rr [-a] BASE,COUNT…` | 批量读 PON 核心寄存器；`-a` 连 0 也打印 |
| `wb`、`ww2` | 批量写 PON 核心寄存器，带白名单 |
| `fwm r ADDR [N]`、`fwm lt N` | 读固件内存；改 loop timing 模式 |
| `fwp ADDR VAL…` | 写固件内存，只允许 `0x96010`–`0x97400`，以及把挂钩点 `0x453c0` 恢复成原值。`jobs/onu_mk.sh` 装的是另一个版本：范围到 `0x97800`，挂钩点写的是 `onu.py` 的入口 |
| `crw` | 改 SerDes PHY 内部寄存器，带范围限制 |
| `e160` | 读写 MACsec 引擎 |
| `snd` | 发原始以太网帧 |

`src/` 是源码：`.c` 用 `build.sh` 编译（clang + lld），`mk_*.py` 用自带的小汇编器直接生成。`mk_fwp.py` 需要额外参数：`mk_fwp.py OUT 96010 97400 2814ea00`；`onu_mk.sh` 里的那个用 `96010 97800 280a9780`。`prebuilt/` 是编译好的文件。
`mmw2`–`mmw8`、`mmwg` 由 `mmw` 改写地址白名单得到；`crw` 只有二进制，生成脚本没有留下来。
