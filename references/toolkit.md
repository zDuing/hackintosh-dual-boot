# 官方工具清单与恢复镜像命令

与 B 站 BV1ZftozjES3 视频及用户笔记 `黑苹果.txt` 一一对应，仅列官方来源。

| 工具 | 官方链接 | 用途 |
|---|---|---|
| Python (Microsoft Store) | https://apps.microsoft.com/detail/9pnrbtzxmb4z?hl=en-US&gl=US | 运行 `macrecovery.py` 等脚本 |
| OpCore Simplify | https://github.com/lzhoang2801/OpCore-Simplify | 扫描硬件，自动生成定制 OpenCore EFI（ACPI 补丁、kext、SMBIOS） |
| USBToolBox (tool) | https://github.com/USBToolBox/tool | 扫描并逐个映射 USB 端口，生成 `UTBMap.kext` |
| USBToolBox (kext) | https://github.com/USBToolBox/kext | 提供 `USBToolBox.kext` 依赖 |
| OCAuxiliaryTools | https://github.com/ic005k/OCAuxiliaryTools | 图形化编辑 `config.plist`、挂载 EFI 分区 |
| Rufus | https://rufus.ie/en/ | 将 U 盘格式化为 GPT + FAT32 |
| OpenCorePkg | https://github.com/acidanthera/OpenCorePkg | 内含 `macrecovery` 恢复镜像下载脚本 |
| Dortania 恢复镜像指南 | https://dortania.github.io/OpenCore-Install-Guide/installer-guide/mac-install-recovery.html | 各版本 `macrecovery.py` 命令与注意事项 |
| Dortania 安装总指南 | https://dortania.github.io/OpenCore-Install-Guide/ | 原理、排错与进阶参考 |
| Dortania 排错指南 | https://dortania.github.io/OpenCore-Install-Guide/troubleshooting/troubleshooting.html | 启动失败、内核崩溃排查 |

## macrecovery.py 各版本命令

在解压后的 `OpenCorePkg/Utilities/macrecovery`（或 `macrecovery`）目录中打开终端运行；下载产物为 `com.apple.recovery.boot` 文件夹，需复制到 U 盘根目录。

```sh
# macOS 13 Ventura
python3 macrecovery.py -b Mac-B4831CEBD52A0C4C -m 00000000000000000 download

# macOS 14 Sonoma
python3 macrecovery.py -b Mac-827FAC58A8FDFA22 -m 00000000000000000 download

# macOS 15 Sequoia
python3 macrecovery.py -b Mac-7BA5B2D9E42DDD94 -m 00000000000000000 download

# 最新版本（Tahoe 26）
python3 macrecovery.py -b Mac-CFF7D910A743CAAF -m 00000000000000000 -os latest download

# 旧版本示例：Catalina 10.15
python3 macrecovery.py -b Mac-CFF7D910A743CAAF -m 00000000000PHCD00 download
python3 macrecovery.py -b Mac-00BE6ED71E35EB86 -m 00000000000000000 download

# Mojave 10.14
python3 macrecovery.py -b Mac-7BA5B2DFE22DDD8C -m 00000000000KXPG00 download

# High Sierra 10.13
python3 macrecovery.py -b Mac-7BA5B2D9E42DDD94 -m 00000000000J80300 download
```

更多版本（10.7–12）见 Dortania 官方页面：https://dortania.github.io/OpenCore-Install-Guide/installer-guide/mac-install-recovery.html

> 说明：这种方式获取的是**恢复镜像（Recovery）**，安装器内部需联网下载完整系统组件，因此安装过程必须保持网络畅通。若下载报错，先确认 Python 已安装并PATH 正常，且是在 `macrecovery.py` 所在目录执行命令。

## 最终双启动引导命令

Windows 管理员身份执行：

```cmd
bcdedit /set {bootmgr} path \efi\boot\bootx64.efi
```

恢复 Windows 启动管理器：

```cmd
bcdedit /set {bootmgr} path \EFI\Microsoft\Boot\bootmgfw.efi
```
