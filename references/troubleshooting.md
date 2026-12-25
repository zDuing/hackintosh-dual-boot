# 黑苹果双系统故障排查与 FAQ

排查顺序建议：先确认「EFI 是否为 OpCore Simplify 按本机生成」→「两个 USB kext 是否都启用」→「Secure Boot 是否关闭」→「U 盘是否为 GPT+FAT32 且 EFI 在根目录」→「是否选对了目标分区」。

## 常见故障表

| 现象 | 可能原因 | 处理 |
|---|---|---|
| OpenCore 菜单不出现 | Secure Boot 未关；启动顺序不对；U 盘非 GPT+FAT32；`EFI` 不在根目录；主板 USB 初始化慢 | 关 Secure Boot；重做 GPT/FAT32 U 盘并放好 `EFI`；换后置 USB 2.0 口；设 U 盘第一启动 |
| 安装器中键盘/鼠标无反应 | USB 映射未加载 | 检查 `EFI\OC\Kexts\` 中同时有 `USBToolBox.kext` 与 `UTBMap.kext`/`USBMap.kext`，且两者在 `config.plist` → `Kernel → Add` 中已添加并 `Enabled=true` |
| 安装中途重启回 Windows | 未按 OpenCore 选择器继续；SATA 为 RAID 或 CSM 未关 | 每次重启都从 U 盘进 OpenCore，继续选「Install macOS」/目标卷；BIOS 设 AHCI、关 CSM |
| 卡苹果 Logo 或黑屏 | EFI 驱动/补丁不匹配，或核显独显组合需要特定参数 | 加 `-v` 看报错日志；确认 macOS 版本在 OpCore Simplify 兼容性列表内；按 Dortania 排错指南定位 |
| 磁盘工具看不到内置硬盘 | SATA 模式非 AHCI；NVMe 兼容性差 | BIOS 设 AHCI；核对硬盘型号兼容性 |
| Wi-Fi / 蓝牙不可用 | 网卡芯片不被原生支持 | Intel 网卡用 `itlwm`/`AirportItlwm.kext`，Broadcom 多为原生或配 `AirportBrcmFixup.kext`；在 `config.plist` 中启用对应 kext |
| 两个系统时间不一致 | Windows 与 macOS 对 RTC 处理不同 | 让 Windows 使用 UTC 时间（注册表 `RealTimeIsUniversal`），或统一由一方校时 |
| 拔 U 盘后进不了 macOS | 未把 `EFI\BOOT` 和 `EFI\OC` 复制到内置 EFI 分区 | 挂载内置 EFI 分区重新复制并合并替换 |
| OpenCore 默认启动不生效 | `bcdedit` 未成功或内置 EFI 缺文件 | 管理员重跑 `bcdedit /set {bootmgr} path \efi\boot\bootx64.efi`；检查内置 EFI 结构 |
| 安装后无法联网 | 网卡驱动未就位 | 先用网线或手机 USB 网络共享进入系统，再补 kext |

## FAQ

**Q：双启动会删掉我的 Windows 文件吗？**
不会，只要只「压缩卷」并把 macOS 装到独立 APFS 卷。但分区有风险，操作前务必备份。

**Q：为什么先建 exFAT 再抹成 APFS？**
Windows 无法创建 APFS；先建 Windows 可读的 exFAT，安装时在磁盘工具里抹成 macOS 需要的 APFS。

**Q：macOS 分区给多大？**
最低 50GB；需要 Xcode 或设计/开发软件建议 100–200GB 以上。

**Q：可以装多个 macOS 版本吗？**
可以，在同一磁盘上建多个 APFS 卷分别安装，OpenCore 会列出各启动项。

**Q：安装后如何更新？**
macOS 用系统设置 → 软件更新；OpenCore 更新需同步升级 `OpenCore.efi`、kext 与 `config.plist`（版本匹配）。更新前保留一份已知可用的 U 盘 EFI。

**Q：主板有 CFG-Lock 怎么办？**
优先在 BIOS 中关闭；若无选项，采用 OpenCore Simplify 生成的 Quirks 配置处理。

**Q：能用 iMessage / FaceTime 吗？**
需要有效且唯一的 SMBIOS 序列值（OpCore Simplify 会生成），不要克隆他人的序列号；系统稳定前不建议登录 Apple 服务。

**Q：安装完成后还需要 U 盘吗？**
把 U 盘 EFI 复制到内置 EFI 分区并执行 `bcdedit` 后即可拔掉；但建议保留一份应急 U 盘。

## 回滚方案

1. 仅撤销默认启动项：管理员 CMD 运行 `bcdedit /set {bootmgr} path \EFI\Microsoft\Boot\bootmgfw.efi`，或 BIOS 中把 Windows Boot Manager 调回第一位。
2. 移除 macOS 分区：在 Windows 磁盘管理中删除该 APFS 卷（磁盘管理可能显示为未知/RAW 分区），再扩展 C 盘；删除前确认已备份 macOS 中数据。
3. 恢复内置 EFI：用事先备份的原始 EFI 分区内容覆盖回去。注意不要误删 Windows 的 `EFI\Microsoft` 目录。
