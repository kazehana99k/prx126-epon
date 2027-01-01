# Guide for AI agents (and anyone in a hurry)

Goal: make a PRX126 SFP+ stick work as a 10G-EPON ONU by patching our own code into the RAM copy of the stock XGS-PON firmware (`xpon 3.21.0.3.16`). Most prose is in Chinese; code, register names and this file are in English.

## State

Done, on a real OLT: downstream lock, MPCP time, registration through the chip's own EPON upstream engine (`firmware/onu.py`), steady REPORTs, OAM, login. See `docs/registration.md`.
Not done: hardware decryption on the PON side, upstream user data (only frames up to 60 octets go out), forwarding to the host side, throughput. Never claim that it carries user traffic.
Not in this repository: the login and operator-specific OAM code and the host daemon that contains it, and any job that unlocks the laser. Do not add them.

## Hard rules

1. Never plug in the fibre unless the laser hard lock is on: `jobs/laser_lock.sh` (GPIO504 high, plus a watchdog). `bias=0` alone does not prove it is locked.
2. Never unlock the laser on a live PON. That needs an explicit decision by the owner of the stick and of the line.
3. Never write flash. No `mtd`, `ubi`, `fw_setenv`, `uci set/commit`. Everything here lives in RAM and `/tmp`. `tools/bridge.py` always refuses obvious flash and system-setting commands and a literal `pon rs` to `0x48`, `0x1000a`, `0x3f88`–`0x3f8b`, `0x3fe0`–`0x3fe6`. It does not catch other red-line registers, addresses in variables, or other tools, so send only scripts you have read.
4. Never write the red-line registers in `docs/safety.md`. Some reboot the stick, and a reboot **drops the laser lock**.
5. Addresses passed to `pon rs` / `pon rg` need the `0x` prefix. Without it you write a different register. `mmr`, `mmd`, `mmw*` and `rr` also read a number without `0x` as decimal; `wb`, `ww2`, `fwm` and `fwp` always read hex.
6. Set UPC=1 (`0x3ff8`=3) only through the `upc1` function in the jobs. If the line clock is stopped, the whole stick reboots.
7. Treat `registers/UNPROVEN.md` as guesses. A fact moves to `MANUAL.md` only with two independent runs, a control, and no contradiction.
8. Do not commit vendor firmware, captures, MAC addresses, serial numbers or keys.

## Two address spaces

| Looks like | What | Access from the stick's shell |
|---|---|---|
| `0x3f81`, `0x10404`, `0x22410` | PON core registers (ARC "aux" space, word addresses) | `pon rg` / `pon rs`, or `rr` (bulk read), `wb` / `ww2` (whitelisted write) |
| `0x162000c4`, `0x18c40000` | SoC registers | `mmr`, `mmw*` (each has its own whitelist) |
| `0x80000`–`0x97fec` | PON firmware RAM | `fwm` (read), `fwp` (whitelisted write) |

## Where to look

| Task | File |
|---|---|
| Registration responder (current) | `firmware/onu.py`, tests in `firmware/test_onu.py`, image `firmware/build_onu.py` (needs your own copy of the stock image) |
| Older responder with software-encoded bursts | `firmware/reg.py`, tests in `firmware/test_reg.py`, image `firmware/build_image.py` |
| Disassemble your own copy of the firmware | `firmware/arctangent_a4_dis.py` |
| Encode / decode a burst | `epon/epon_tx.py`, `epon/epon_rx.py` |
| Regenerate the test jobs | `tools/mkjob.py`, `tools/mkgate.py` |
| Analyse job output | `tools/ana_tim.py`, `tools/ana_gate.py` |
| Order of jobs on the stick | `docs/howto.md` |

Before and after any change run `make test`. If you change `firmware/onu.py`, run `build_onu.py --update-job`. If you change the other `firmware/*.py`, run `build_image.py --update-job`, then regenerate the jobs.

## Pitfalls that cost us time

- An OLT may let an unknown MAC register and finish OAM, and simply never start the login. Check the MAC first.
- Unicast grants do not show up in `0x10c0b`. They go to the queue `0x10c03`, once the LLID is in `0x10a00`, and the stock main loop empties that queue.
- A PON register read right after reading core timer `0x29`, or right after switching to another register, can return the previous value. The on-chip code reads twice.
- The stick prints log lines in the middle of serial output. Accept only complete hex lines and compare the md5 computed on the stick.
- Reloading the PON firmware puts `loop_timing_mode` back to 3 and can restore XGS-PON clocks. `pair_load.sh` sets both again.
- The debug console command `debugpon` reaches an address we patched. The patched image returns at once there, but do not use it.
- Vendor debug commands such as `pon debug_rogue_start` silently change the PLL, `0x3f80` and `0x20000`.
