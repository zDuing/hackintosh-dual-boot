---
name: hackintosh-dual-boot
description: 在保留现有 Windows 的前提下，用 OpenCore、OpCore Simplify、USBToolBox、OCAuxiliaryTools、Rufus 与 Apple 官方恢复脚本在普通 PC 上安装 macOS 双系统（黑苹果）。当用户询问黑苹果/Win+mac 双系统安装、OpenCore EFI 生成、USB 端口映射、macOS 恢复盘制作、双系统引导设置、bcdedit 设置 OpenCore 默认启动，或提到 BV1ZftozjES3、indie数码 教程时使用本技能。
agent_created: true
---

# 黑苹果双系统安装（不重装 Windows）

## 概述

本技能沉淀了 B 站视频 [BV1ZftozjES3《不重装Win！PC安装macOS双系统详解》](https://www.bilibili.com/video/BV1ZftozjES3/)（UP：indie数码；源视频 [YouTube SSP2z_Vg_ew](https://www.youtube.com/watch?v=SSP2z_Vg_ew)）中「Windows 不重装 + OpenCore 定制 EFI + USB 映射 + 官方恢复镜像 + 双启动引导」的完整方法，并配套工具清单、逐步操作、排错表与校验脚本。

技术路线：OpCore Simplify 按硬件生成定制 EFI → USBToolBox 生成 USB 端口映射 kext → OCAuxiliaryTools 在 `config.plist` 中启用映射 kext → Rufus 制作 GPT/FAT32 U 盘 → `macrecovery.py` 拉取 Apple 官方恢复镜像 → 安装到独立 APFS 分区 → 将 EFI 回写内置磁盘并用 `bcdedit` 设为默认启动管理器。

## 安全红线（必须遵守）

- 本技能只提供指导、清单、只读检查与命令文本；**任何涉及磁盘压缩/抹除/格式化、EFI 分区写入、`bcdedit` 修改的操作，都必须先向用户说明影响范围并获得明确确认后再执行，不得擅自运行**。
- 绝不允许整体抹除 Windows 所在磁盘或其 EFI 分区。正确做法是在 Windows 中仅「压缩卷」出未分配空间并建立独立 exFAT 分区，安装 macOS 时只在磁盘工具中抹除该分区为 APFS。
- 每次分区操作前提醒用户备份 Windows 重要数据；建议保留原始内置 EFI 分区备份，以及一份已知可用的 U 盘 EFI。
- 合法性提示：在非 Apple 硬件上运行 macOS 可能与 Apple EULA 冲突，本内容仅用于技术学习；不提供、不分发盗版系统镜像或他人现成 EFI。
- 所有工具只引用官方 GitHub / Microsoft Store / Rufus / Dortania 文档链接，见 `references/toolkit.md`。

## 工作流决策树

| 用户意图 | 处理方式 |
|---|---|
| 问「怎么装黑苹果 / 不重装 Win 装 macOS」 | 按下方 13 阶段速览给出路线，展开 `references/install-steps.md` 对应阶段 |
| 问「要下载哪些工具 / 链接是什么」 | 直接给 `references/toolkit.md` 的工具表与恢复镜像命令 |
| 卡在某一步报错（卡苹果标、键鼠失效、重启回 Win 等） | 先定位所处阶段，再查 `references/troubleshooting.md` |
| 已制作好 U 盘，想检查是否合格 | 运行只读脚本 `scripts/verify_usb.py <U盘根目录>` |
| 想让 OpenCore 成为默认启动项 | 确认内置 EFI 已复制完成后，提供 `scripts/set_opencore_default.bat` 由用户以管理员身份手动执行，并说明回滚命令 |

## 13 阶段速览

| 阶段 | 操作 | 关键检查点 |
|---|---|---|
| 1 | 准备与备份：UEFI Win10/11、≥16GB U 盘、≥50GB（建议 100GB+）空闲、备份 Windows 数据 | 确认磁盘为 GPT、已备份 |
| 2 | 安装 Microsoft Store 版 Python 3.x 并启动一次 | `python --version` 可用 |
| 3 | 磁盘管理 → 压缩 C 盘 → 新建简单卷 → exFAT，卷标 `macOS` | 只压缩，不删原分区 |
| 4 | 运行 `OpCore-Simplify.bat` → 导出硬件报告 → 选兼容 macOS 版本 → Build OpenCore EFI → 复制 `EFI` 到桌面 | 不要照搬他人通用 EFI |
| 5 | USBToolBox：`D` 扫描 → 每个物理口插拔 U 盘约 5 秒 → `B` 返回 → `S` 查看 → `K` 生成映射 kext | 绿口正常、红口需排查 |
| 6 | 将 `USBToolBox.kext` 与生成的 `UTBMap.kext`/`USBMap.kext` 放入 `EFI\OC\Kexts\`；用 OCAuxiliaryTools 在 `Kernel → Add` 添加并启用 | `Enabled=true`、`BundlePath` 与文件名一致 |
| 7 | Rufus：非启动盘 / GPT / FAT32 格式化 U 盘 → 复制桌面 `EFI` 到 U 盘根目录 | U 盘数据会被清空 |
| 8 | OpenCorePkg 的 `macrecovery` 目录执行对应版本 `python3 macrecovery.py ... download` → 把 `com.apple.recovery.boot` 复制到 U 盘根目录 | 需联网，命令见 `references/toolkit.md` |
| 9 | BIOS：关 Secure Boot、关 Fast Boot、SATA 设 AHCI、关 CSM、开 VT-x、有 CFG-Lock 则禁用、U 盘设为第一启动项 | 存盘重启 |
| 10 | 从 U 盘进 OpenCore → 选 macOS 安装器 → 磁盘工具抹除 exFAT 的 `macOS` 分区为 APFS（GUID）→ 安装；每次重启都从 U 盘选安装项 | 切勿选错磁盘 |
| 11 | 进入 macOS 后用 OCAuxiliaryTools 挂载内置 EFI 分区，把 U 盘 `EFI\BOOT` 与 `EFI\OC` 复制进去（合并/替换） | 确认内置 EFI 结构完整 |
| 12 | 进 Windows 管理员执行 `bcdedit /set {bootmgr} path \efi\boot\bootx64.efi` | 应提示「操作成功完成」 |
| 13 | 拔 U 盘重启，验证 OpenCore 菜单可进入 macOS 与 Windows | 保留一份 USB 应急 EFI |

## 关键目录结构

```
U盘根目录\
├─ EFI\
│  ├─ BOOT\BOOTx64.efi
│  └─ OC\
│     ├─ OpenCore.efi
│     ├─ config.plist          # Kernel -> Add 已启用 USBToolBox.kext + UTBMap.kext
│     ├─ Kexts\
│     │  ├─ USBToolBox.kext
│     │  └─ UTBMap.kext        # 或 USBMap.kext
│     └─ ACPI\
└─ com.apple.recovery.boot\
   ├─ BaseSystem.dmg
   └─ BaseSystem.chunklist
```

## 高频坑位速查

- **macOS 12+ 必须先做 USB 映射**：11.3 起 `XhciPortLimit` 失效，强行跳过会导致启动循环。
- **安装器里键鼠无反应**：几乎都是 `USBToolBox.kext` 与映射 kext 未在 `config.plist` 中启用。
- **OpenCore 菜单不出现**：Secure Boot 未关、U 盘非 GPT+FAT32、`EFI` 不在根目录，或主板 USB 初始化慢（换后置 USB 2.0 口）。
- **安装中途重启回 Windows**：每次重启都要手动从 U 盘进入 OpenCore，选择「Install macOS」或目标卷，直到安装完成。
- **双系统时间不一致**：Windows 与 macOS 对 RTC 理解不同，让 Windows 使用 UTC 即可。

## 资源

- `references/install-steps.md` — 13 阶段逐步操作、精确按键/命令与 BIOS 选项
- `references/toolkit.md` — 官方工具清单、用途与 `macrecovery.py` 各版本命令
- `references/troubleshooting.md` — 故障排查、FAQ 与回滚方案
- `scripts/verify_usb.py` — 只读校验 U 盘 EFI/恢复镜像/config.plist 是否齐全
- `scripts/set_opencore_default.bat` — 由用户管理员手动执行的启动项设置与回滚脚本
