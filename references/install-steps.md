# 不重装 Windows 安装 macOS 双系统：逐步操作

来源：B 站 BV1ZftozjES3《不重装Win！PC安装macOS双系统详解》（indie数码），源视频 YouTube `SSP2z_Vg_ew`。本文把视频操作整理为可核对的中文步骤，并修正了机翻术语。

## 阶段 0：准备、备份与合法性

- 硬件要求：UEFI 固件的 Windows 10/11；Intel 8 代以上或 AMD Ryzen 5000+ 兼容性更好；AMD RX 500/6000/7000 系显卡免驱，NVIDIA 新卡不建议；16GB+ U 盘；50GB 以上空闲（建议 100–200GB）；稳定网络。
- 备份 Windows 重要文件到另一块盘；有条件用 Macrium Reflect / Veeam Free Agent 做整盘镜像。
- 确认系统盘为 GPT：管理员 CMD 执行 `diskpart` → `list disk`，看 GPT 列是否有 `*`。MBR 转 GPT 会清盘，必须先备份。
- 仅用于技术学习，非 Apple 硬件安装 macOS 可能违反 Apple EULA。

## 阶段 1：安装 Python

从 Microsoft Store 安装 Python 3.x（链接见 `toolkit.md`），安装后启动一次以注册 PATH。后续 `macrecovery.py` 与部分工具依赖 Python；若脚本不识别，通常是 PATH 问题，重新从开始菜单打开一次 Python。

## 阶段 2：Windows 中为 macOS 腾出空间

1. `Win + X` → 磁盘管理。
2. 右键 Windows 主分区（通常 C:）→「压缩卷」，输入压缩量（≥50GB，建议 100GB）。
3. 右键「未分配」→「新建简单卷」→ 文件系统选 **exFAT**，卷标填 `macOS`。
4. 为什么先 exFAT：Windows 无法直接创建 APFS，exFAT 可被 macOS 安装器读取，随后在磁盘工具里抹成 APFS。

## 阶段 3：用 OpCore Simplify 生成定制 EFI

1. 下载 ZIP 并解压到**不含空格**的路径。
2. Windows 运行 `OpCore-Simplify.bat`；若提示更新，先检查一次更新，后续可跳过。
3. 按 `E` 导出硬件报告（Export hardware report）：自动识别 CPU、GPU、芯片组、声卡、网卡与 ACPI。
4. 查看支持的 macOS 版本，按编号选择目标版本（默认已选中与硬件兼容的最新版，建议选稳定版）。
5. 工具自动匹配 ACPI 补丁、kext、SMBIOS；新手保持默认，不要手动乱改。
6. 选择 `Build OpenCore EFI`，自动下载 OpenCorePkg 与所需 kext，生成 `EFI` 文件夹（通常在输出/Build 目录）。
7. **把生成的 `EFI` 整个文件夹复制到桌面**，与工具工作目录隔离，方便后续往 U 盘复制。

> 不要用网上别人分享的通用 EFI：USB 控制器、NVRAM、核显/独显组合、ACPI 表差异极大，通用 EFI 会带来大量难以定位的问题。

## 阶段 4：USBToolBox 映射 USB 端口（macOS 12+ 必做）

macOS 限制 USB 端口数量；11.3 起 `XhciPortLimit` 失效，不做映射会导致启动循环、键鼠失效或睡眠异常。

1. 下载 `USBToolBox/tool` 可执行程序与 `USBToolBox/kext` 驱动包。
2. 运行 USBToolBox，按 `D` 扫描 USB 控制器。
3. 逐个把 U 盘插入**每一个**物理 USB 口（前置、后置、机箱顶部等），每个口停留约 5 秒后拔下再换下一个。
4. 全部插完后按 `B` 返回，按 `S` 查看检测到的端口：绿色为可用，红色表示有问题。
5. 按 `K` 生成映射 kext（一般名为 `UTBMap.kext`，部分版本为 `USBMap.kext`）。
6. 将生成的 `UTBMap.kext` 和 `USBToolBox/kext` 里的 `USBToolBox.kext` 一起复制到桌面 `EFI\OC\Kexts\`。

## 阶段 5：用 OCAuxiliaryTools 编辑 config.plist

1. 下载并启动 OCAuxiliaryTools，打开桌面 `EFI\OC\config.plist`。
2. 进入 `Kernel → Add`，点 `+` 新增两条：
   - `USBToolBox.kext`
   - `UTBMap.kext`（或 `USBMap.kext`）
3. 确认两条的 `Enabled` 为 true，`BundlePath` 与 Kexts 目录里的文件名完全一致。
4. 保存 `config.plist`。**只把 kext 放进目录而不在 config.plist 中启用，macOS 会完全忽略它们。**

## 阶段 6：Rufus 制作安装 U 盘

1. 下载并运行 Rufus，选择目标 U 盘（会清空 U 盘数据）。
2. 启动选择：**非启动盘 / 不引导（Non-bootable）**（此处只需干净的 FAT32 卷）。
3. 分区方案：**GPT**；文件系统：**FAT32**。
4. 点开始，等待完成。
5. 把桌面整个 `EFI` 文件夹复制到 **U 盘根目录**。

## 阶段 7：获取 Apple 官方 macOS 恢复镜像

1. 下载并解压 `acidanthera/OpenCorePkg`，进入其中的 `macrecovery` 文件夹。
2. 在该文件夹空白处 `Shift + 右键` →「在终端中打开 / 在此处打开命令窗口」。
3. 按目标 macOS 版本执行 `macrecovery.py` 命令（完整命令表见 `toolkit.md`），例如：

   ```sh
   # macOS 15 Sequoia
   python3 macrecovery.py -b Mac-7BA5B2D9E42DDD94 -m 00000000000000000 download
   # macOS 14 Sonoma
   python3 macrecovery.py -b Mac-827FAC58A8FDFA22 -m 00000000000000000 download
   # 最新版本（Tahoe 26）
   python3 macrecovery.py -b Mac-CFF7D910A743CAAF -m 00000000000000000 -os latest download
   ```

4. 完成后生成 `com.apple.recovery.boot` 文件夹（含 `BaseSystem.dmg`、`BaseSystem.chunklist` 等）。
5. 把 `com.apple.recovery.boot` 复制到 **U 盘根目录**，与 `EFI` 并列。

此时 U 盘根目录应只有两项：`EFI\` 与 `com.apple.recovery.boot\`。可用 `scripts/verify_usb.py <U盘根目录>` 做只读校验。

## 阶段 8：BIOS / UEFI 设置

重启进 BIOS（Del / F2 / F10 / F12，视主板而定）：

- **关闭 Secure Boot**（OpenCore 无法在安全启动下引导）
- **关闭 Fast Boot / 快速启动**
- SATA 模式设为 **AHCI**（不要 RAID，否则磁盘工具可能看不到内置硬盘）
- 纯 UEFI 主板**禁用 CSM**
- 保持 **VT-x / SVM 开启**
- 有 **CFG-Lock** 则尽量禁用；若 BIOS 无此项，按 OpenCore Simplify 的 Quirks 处理
- 把 U 盘设为第一启动项，保存退出

## 阶段 9：安装 macOS

1. 从 U 盘启动，进入 OpenCore 菜单，选择 **Install macOS [版本名]**，回车。
2. 进入恢复环境后打开「磁盘工具」。
3. 选中阶段 2 创建的 exFAT `macOS` 分区（务必核对容量与名称，别选 Windows 盘）→「抹除」：
   - 名称：`macOS`（可自定义）
   - 格式：**APFS**
   - 方案：**GUID 分区图**（如有该选项）
4. 退出磁盘工具，点「安装 macOS」，选择刚抹除的 APFS 卷。
5. 安装过程会重启多次：**每次重启后都要从 U 盘进入 OpenCore，选择「Install macOS」或目标 macOS 卷**，直到安装完成。
6. 完成设置助手（地区、语言、账户）。若 Wi-Fi 不可用，先用网线或 USB 网络共享联网，待补齐网卡 kext 后再修。

## 阶段 10：把 EFI 写入内置磁盘（摆脱 U 盘）

1. 在 macOS 中下载并打开 OCAuxiliaryTools（或 MountEFI 等），点击挂载内置磁盘的 EFI 分区。
2. Finder 中通常显示为 `EFI` 或 `Untitled`。
3. 打开 U 盘的 `EFI` 文件夹，把 `EFI\BOOT` 和 `EFI\OC` 复制到**内置 EFI 分区**，出现提示时选择合并/替换。
4. 复制完成后即可弹出并拔掉 U 盘。

> 操作前建议先把内置 EFI 分区原有内容备份到桌面或 U 盘，以便回滚。

## 阶段 11：设置 OpenCore 为默认启动管理器

1. 重启进入 Windows，以**管理员身份**打开命令提示符或 PowerShell。
2. 执行：

   ```cmd
   bcdedit /set {bootmgr} path \efi\boot\bootx64.efi
   ```

3. 看到「操作成功完成」即生效。
4. 重启，应首先进入 OpenCore 菜单，可自由选择 macOS 或 Windows。
5. 回滚命令：`bcdedit /set {bootmgr} path \EFI\Microsoft\Boot\bootmgfw.efi`；也可在 BIOS 中调整启动顺序，或删掉内置 EFI 分区中复制过去的 OpenCore 文件。

也可由用户手动运行 `scripts/set_opencore_default.bat`（含管理员权限检查与回滚提示）。
