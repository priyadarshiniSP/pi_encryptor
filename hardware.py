import subprocess
import platform
import re


def get_motherboard_serial() -> str:
    system = platform.system()
    try:
        if system == "Windows":
            result = subprocess.check_output(
                ["wmic", "baseboard", "get", "SerialNumber"],
                stderr=subprocess.DEVNULL
            ).decode().strip()
            lines = [l.strip() for l in result.splitlines() if l.strip()]
            serial = lines[1] if len(lines) > 1 else "UNKNOWN"

        elif system == "Linux":
            result = subprocess.check_output(
                ["sudo", "dmidecode", "-s", "baseboard-serial-number"],
                stderr=subprocess.DEVNULL
            ).decode().strip()
            serial = result if result else "UNKNOWN"

        elif system == "Darwin":
            result = subprocess.check_output(
                ["system_profiler", "SPHardwareDataType"],
                stderr=subprocess.DEVNULL
            ).decode()
            match = re.search(r"Serial Number.*?:\s*(\S+)", result)
            serial = match.group(1) if match else "UNKNOWN"

        else:
            serial = "UNKNOWN"

    except Exception as e:
        print(f"[WARNING] Could not fetch serial: {e}")
        serial = "UNKNOWN"

    return serial


def get_offset(serial: str) -> int:
    digits_only = re.sub(r"\D", "", serial)
    if not digits_only:
        print("[WARNING] No digits in serial number. Using offset = 0.")
        return 0
    last_three = digits_only[-3:]
    return int(last_three)