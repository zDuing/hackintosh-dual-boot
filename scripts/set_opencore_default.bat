@echo off
setlocal
REM Run this script manually as Administrator AFTER copying EFI\BOOT and EFI\OC
REM from the USB installer to the internal disk's EFI partition.

net session >nul 2>&1
if %errorlevel% neq 0 (
  echo [ERROR] Please run this script as Administrator.
  exit /b 1
)

if not exist "%SystemDrive%\EFI\BOOT\bootx64.efi" (
  echo [WARN] %SystemDrive%\EFI\BOOT\bootx64.efi not found.
  echo Make sure you copied the USB EFI folder to the internal EFI partition first.
)

bcdedit /set {bootmgr} path \efi\boot\bootx64.efi
if %errorlevel% neq 0 (
  echo [ERROR] bcdedit failed. Check Secure Boot and firmware settings.
  exit /b 1
)

echo [OK] OpenCore is now the default boot manager.
echo To restore Windows Boot Manager, run as Administrator:
echo   bcdedit /set {bootmgr} path \EFI\Microsoft\Boot\bootmgfw.efi
endlocal
