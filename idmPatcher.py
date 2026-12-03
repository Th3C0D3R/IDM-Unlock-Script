import argparse
import os
import subprocess
import sys
from itertools import count
from pathlib import Path

# 001202E4
# "2YOPB3AQCVUXMNRS97WE0IZD4KLFGHJ8165T0"
PATCHES = [
    (
        "50 8b 0d ?? ?? ?? ?? 51 ff 15 ?? ?? ?? ?? 85 c0 ?? ?? ?? ?? ?? ?? c6 85 4f f5 ff ff 01",
        "50 8b 0d ?? ?? ?? ?? 51 ff 15 ?? ?? ?? ?? 33 c0 ?? ?? ?? ?? ?? ?? c6 85 4f f5 ff ff 01",
    ),#Patch 01
    (
        "89 5D D4 89 5D FC A1 ?? ?? ?? ?? F7 D8 1B C0 83 E0 0F 83 C0 0F",
        "89 5D D4 89 5D FC A1 ?? ?? ?? ?? F7 D8 1B C0 b8 ff ff ff f7 90",
    ),#Patch 02
    (
        "C6 45 FC 03 39 1D ?? ?? ?? ?? 74 ?? 8B 0D ?? ?? ?? ?? 51",
        "C6 45 FC 03 39 1D ?? ?? ?? ?? EB ?? 8B 0D ?? ?? ?? ?? 51",
    ),#Patch 03
    (
        "8D ?? ?? ?? E8 ?? ?? ?? ?? 84 C0 74 ?? 80 7C 24 07 00 75 ?? C7 44 24 14 FF FF FF FF 8D",
        "8D ?? ?? ?? E8 ?? ?? ?? ?? 84 C0 EB ?? 80 7C 24 07 00 75 ?? C7 44 24 14 FF FF FF FF 8D",
    ),#Patch 04
    (
        "?? FF 68 ?? ?? ?? ?? 64 A1 00 00 00 00 50 81 EC 64 01 00 00 A1 ?? ?? ?? ?? 33 C4 89 84 24 60 01 00 00 53 56",
        "C3 FF 68 ?? ?? ?? ?? 64 A1 00 00 00 00 50 81 EC 64 01 00 00 A1 ?? ?? ?? ?? 33 C4 89 84 24 60 01 00 00 53 56",
    ),#Patch 05
    (
        "?? FF 68 ?? ?? ?? ?? 64 A1 00 00 00 00 50 81 EC C4 01 00 00 A1 ?? ?? ?? ?? 33 C4 89 84 24 ?? 01 00 00 53 55 56",
        "C3 90 68 ?? ?? ?? ?? 64 A1 00 00 00 00 50 81 EC C4 01 00 00 A1 ?? ?? ?? ?? 33 C4 89 84 24 ?? 01 00 00 53 55 56",
    ),#Patch 06
    (
        "55 8B EC 83 E4 F8 6A FF 68 ?? ?? ?? ?? 64 A1 00 00 00 00 50 81 EC CC 01 00 00",
        "C3 8B EC 83 E4 F8 6A FF 68 ?? ?? ?? ?? 64 A1 00 00 00 00 50 81 EC CC 01 00 00",
    ),#Patch 07
    (
        "40 84 C9 75 ?? 2B C2 83 F8 02 0F 85 ?? ?? ?? ?? ?? ?? ?? ?? ?? 85 C0",
        "40 84 C9 75 ?? 2B C2 83 F8 02 90 E9 ?? ?? ?? ?? ?? ?? ?? ?? ?? 85 C0",
    ),#Patch 08
    (
        "C6 44 24 0F 00 E8 ?? ?? ?? ?? 84 C0 74 ?? 80 7C ?? ?? ??",
        "C6 44 24 0F 00 E8 ?? ?? ?? ?? 84 C0 EB ?? 80 7C ?? ?? ??",
    ),#Patch 09
    (
        "CC CC 6A FF 68 ?? ?? ?? ?? ?? A1 00 00 00 00 50 83 EC ?? A1 ?? ?? ?? ?? 33 C4 89 44 ?? ?? 53 56 57 A1 ?? ?? ?? ?? 33 C4 50 8D 44 ?? ?? ?? A3 00 00 00 00 8B ?? E8 ?? ?? ?? ?? 8B",
        "CC CC 90 C3 68 ?? ?? ?? ?? ?? A1 00 00 00 00 50 83 EC ?? A1 ?? ?? ?? ?? 33 C4 89 44 ?? ?? 53 56 57 A1 ?? ?? ?? ?? 33 C4 50 8D 44 ?? ?? ?? A3 00 00 00 00 8B ?? E8 ?? ?? ?? ?? 8B",
    ),#Patch 10
    (
        "01 00 00 00 01 00 00 00 1E 00 00 00",
        "01 00 00 00 00 00 00 00 FF FF FF 7F",
    ),#Patch 11
    (
        "?? ?? ?? ?? 75 54 C7 05 ?? ?? ?? 00 ?? 00 00 00 8D 95 EC 03 00 00",
        "?? ?? ?? ?? 90 90 C7 05 ?? ?? ?? 00 01 00 00 00 8D 95 EC 03 00 00",
    ),#Patch 12
    (
        "53 8D 8D ?? FC FF FF E8 ?? ?? 0C 00 C6 45 FC ??",
        "53 8D 8D ?? FC FF FF 90 90 90 90 90 C6 45 FC ??",
    ),#Patch 13
    (
        "8D 4C 24 18 E8 ?? ?? ?? ?? 3B EB 74 09 8B 4C 24 34 E8 ?? F1 FF FF 8B 8C 24 DC 00 00 00 64 89 0D 00 00 00 00 59 5F 5E 5D 5B 8B 8C 24 C4 00 00 00 33 CC E8 ?? ?? ?? ?? 81 C4 D4 00 00 00 C3",
        "8D 4C 24 18 E8 ?? ?? ?? ?? 3B EB 74 09 90 90 90 90 90 90 90 90 90 8B 8C 24 DC 00 00 00 64 89 0D 00 00 00 00 59 5F 5E 5D 5B 8B 8C 24 C4 00 00 00 33 CC E8 ?? ?? ?? ?? 81 C4 D4 00 00 00 C3",
    ),#Patch 14
    (
		"?? ?? ?? 00 85 C0 74 0C 8B CE E8 ?? ?? FF FF E9 ??",
		"?? ?? ?? 00 85 C0 EB 0C 90 90 90 90 90 90 90 E9 ??",
    ),#Patch 15
    (
        "EB 1E 83 7C 24 24 06 75 21 83 3D ?? ?? ?? 00 00 75 18",
        "EB 1E 83 7C 24 24 06 EB 21 83 3D ?? ?? ?? 00 00 75 18"
    ),#Patch 16
    (
        "E8 ?? ?? ?? ?? F6 86 84 00 00 00 08 75 ?? 83 3D ?? ?? ?? ?? 00 74 ?? E8 ?? ?? ?? ?? 85 C0 0F 84 ?? ?? ?? ??",
        "E8 ?? ?? ?? ?? F6 86 84 00 00 00 08 EB ?? 83 3D ?? ?? ?? ?? 00 74 ?? E8 ?? ?? ?? ?? 85 C0 0F 84 ?? ?? ?? ??"
    )#Patch 17
]


def parse_pattern(pattern_str):
    bytes_out = []
    mask = []

    for b in pattern_str.split():
        if b == "??":
            bytes_out.append(0x00)
            mask.append(False)
        else:
            bytes_out.append(int(b, 16))
            mask.append(True)

    return bytes(bytes_out), mask


def scan_pattern(data, search_bytes, search_mask):
    """Count how many times a pattern occurs without modifying data"""
    pat_len = len(search_bytes)
    count = 0

    for i in range(len(data) - pat_len + 1):
        for j in range(pat_len):
            if search_mask[j] and data[i + j] != search_bytes[j]:
                break
        else:
            count += 1

    return count


def apply_patch(data, search_bytes, search_mask, replace_bytes, replace_mask):
    data = bytearray(data)
    pat_len = len(search_bytes)
    count = 0

    for i in range(len(data) - pat_len + 1):
        for j in range(pat_len):
            if search_mask[j] and data[i + j] != search_bytes[j]:
                break
        else:
            for j in range(pat_len):
                if replace_mask[j]:
                    data[i + j] = replace_bytes[j]
            count += 1

    return bytes(data), count


def back_up_executable(exe_path, data):
    backup_path = exe_path.with_name(f"{exe_path.name}.bak")
    for index in count(1):
        try:
            backup = backup_path.open("xb")
        except FileExistsError:
            backup_path = exe_path.with_name(f"{exe_path.name}.bak.{index}")
            continue

        try:
            with backup:
                backup.write(data)
        except OSError:
            backup_path.unlink(missing_ok=True)
            raise
        print(f"Backup: {backup_path}")
        return


def import_registry_if_needed():
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"SOFTWARE\DownloadManager") as key:
            value, _ = winreg.QueryValueEx(key, "nLst")
    except FileNotFoundError:
        value = None

    if value == 1:
        return

    registry_path = Path(__file__).resolve().with_name("registry.reg")
    reg_exe = Path(os.environ["SystemRoot"]) / "System32" / "reg.exe"
    subprocess.run([str(reg_exe), "import", str(registry_path)], check=True)


def clean_license_data():
    script_path = Path(__file__).resolve().with_name("delMData.ps1")
    powershell = (
        Path(os.environ["SystemRoot"]) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    )
    return subprocess.run(
        [str(powershell), "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "RemoteSigned",
         "-File", str(script_path)],
    ).returncode


def main():
    parser = argparse.ArgumentParser(description="Patch IDMan.exe or clean IDM license data.")
    parser.add_argument("--dry-run", action="store_true", help="Preview without making any changes.")
    parser.add_argument("--overwrite", "-o", action="store_true", help="Overwrite without creating a backup.")
    parser.add_argument("--clean-license-data", action="store_true", help="Run the license data cleanup and exit.")
    args = parser.parse_args()

    if args.clean_license_data:
        if args.dry_run or args.overwrite:
            parser.error("--clean-license-data cannot be combined with --dry-run or --overwrite")
        return clean_license_data()

    exe_path = Path.cwd() / "IDMan.exe"
    if not exe_path.is_file():
        parser.exit(1, f"File not found: {exe_path}\n")

    print(f"Source EXE: {exe_path}")
    data = exe_path.read_bytes()
    if args.dry_run:
        print("Dry-run mode ON\n")
    elif not args.overwrite:
        back_up_executable(exe_path, data)

    total_matches = 0

    for idx, (search, replace) in enumerate(PATCHES, 1):
        search_bytes, search_mask = parse_pattern(search)
        replace_bytes, replace_mask = parse_pattern(replace)

        if len(search_bytes) != len(replace_bytes):
            print(f"[!] Patch {idx}: search/replace length mismatch")
            continue

        if args.dry_run:
            count = scan_pattern(data, search_bytes, search_mask)
            print(f"[=] Patch {idx}: would apply {count} time(s)")
        else:
            data, count = apply_patch(
                data,
                search_bytes,
                search_mask,
                replace_bytes,
                replace_mask,
            )
            print(f"[+] Patch {idx}: applied {count} time(s)")

        total_matches += count

    if args.dry_run:
        print(f"Destination EXE: {exe_path}")
        print(f"Dry-run complete. Total matches found: {total_matches}")
        print("No files or registry values were modified.")
        return

    if total_matches > 0:
        exe_path.write_bytes(data)
        print(f"\nDone. Total patches applied: {total_matches}")
        print(f"Patched EXE: {exe_path}")
    else:
        print("\nNo patterns matched. The executable was not modified.")

    import_registry_if_needed()


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Error: {error}")
