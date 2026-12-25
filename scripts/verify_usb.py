#!/usr/bin/env python3
"""Read-only checker for a Hackintosh OpenCore USB installer.

Usage:
    python verify_usb.py <USB_ROOT>      # e.g. E:/ or /Volumes/InstallmacOS

Checks EFI structure, recovery assets, and whether USB kexts are enabled in
EFI/OC/config.plist. Never writes, formats, or modifies anything.
"""

import os
import plistlib
import sys


def rel(path):
    return os.path.relpath(path, ROOT).replace("\\", "/")


def report(status, message):
    marks = {"OK": "[OK]  ", "MISS": "[MISS]", "WARN": "[WARN]"}
    print(f"{marks[status]} {message}")
    return status == "MISS"


def main():
    global ROOT
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    ROOT = os.path.abspath(sys.argv[1])
    if not os.path.isdir(ROOT):
        print(f"ERROR: not a directory: {ROOT}")
        return 2

    print(f"Checking USB root: {ROOT}\n")
    missing = False

    required_files = [
        "EFI/BOOT/BOOTx64.efi",
        "EFI/OC/OpenCore.efi",
        "EFI/OC/config.plist",
        "com.apple.recovery.boot/BaseSystem.dmg",
    ]
    for item in required_files:
        if not os.path.isfile(os.path.join(ROOT, *item.split("/"))):
            missing |= report("MISS", f"Missing required file: {item}")
        else:
            report("OK", f"Found: {item}")

    kexts_dir = os.path.join(ROOT, "EFI", "OC", "Kexts")
    kexts = []
    if os.path.isdir(kexts_dir):
        kexts = [n for n in os.listdir(kexts_dir) if n.endswith(".kext")]
        report("OK", f"EFI/OC/Kexts contains {len(kexts)} kext(s)")
    else:
        missing |= report("MISS", "Missing directory: EFI/OC/Kexts")

    for needed in ("USBToolBox.kext", "UTBMap.kext", "USBMap.kext"):
        if needed == "USBMap.kext" and "UTBMap.kext" in kexts:
            continue
        if needed not in kexts:
            report("WARN", f"{needed} not in Kexts (required for USB port mapping)")

    plist_path = os.path.join(ROOT, "EFI", "OC", "config.plist")
    if os.path.isfile(plist_path):
        try:
            with open(plist_path, "rb") as f:
                cfg = plistlib.load(f)
            entries = cfg.get("Kernel", {}).get("Add", [])
            bundle_paths = {}
            for e in entries:
                if isinstance(e, dict) and "BundlePath" in e:
                    bundle_paths[e["BundlePath"]] = bool(e.get("Enabled", False))
            for needed in ("USBToolBox.kext", "UTBMap.kext", "USBMap.kext"):
                if needed == "USBMap.kext" and "UTBMap.kext" in bundle_paths:
                    continue
                if needed in bundle_paths:
                    if bundle_paths[needed]:
                        report("OK", f"config.plist Kernel.Add enables {needed}")
                    else:
                        report("WARN", f"config.plist lists {needed} but Enabled=False")
                else:
                    report("WARN", f"config.plist Kernel.Add does not list {needed}")
        except Exception as exc:  # noqa: BLE001
            report("WARN", f"Could not parse config.plist as binary plist: {exc}")

    print("\nResult: " + ("INCOMPLETE - fix [MISS] items before installing" if missing
                          else "All critical files present (review any [WARN] items)"))
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
