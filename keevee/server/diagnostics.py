import os
import platform
import sys

from keevee.server._diag import MemoryUsage


def get_memory_usage() -> MemoryUsage:
    """Get current process memory usage in bytes."""

    if sys.platform == "win32":
        from keevee.server._windows_memory import get_process_memory as wgm

        return wgm()

    elif sys.platform == "linux":
        with open("/proc/self/status") as f:
            data = {}

            for line in f:
                key, _, value = line.partition(":")
                if key in ("VmRSS", "VmSize", "VmHWM", "VmPeak"):
                    data[key] = int(value.split()[0]) * 1024

        return {
            "rss": data.get("VmRSS", 0),
            "vms": data.get("VmSize", 0),
            "peak_rss": data.get("VmHWM", 0),
            "peak_vms": data.get("VmPeak", 0),
            "page_faults": 0,
            "vmmap": 0,
        }

    elif sys.platform == "darwin":
        import json
        import subprocess

        result = subprocess.run(
            ["vmmap", "-summary", str(os.getpid())],
            capture_output=True,
            text=True,
            check=True,
        )

        # macOS vmmap output is textual and requires
        # parsing its summary separately.
        return {
            "vmmap": result.stdout,
            "rss": 0,
            "vms": 0,
            "peak_rss": 0,
            "peak_vms": 0,
            "page_faults": 0,
        }

    else:
        raise NotImplementedError(f"Unsupported platform: {sys.platform}")


def format_bytes(size):
    units = ("B", "KB", "MB", "GB", "TB")

    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.2f} {unit}"
        size /= 1024


def memory_diagnostic():
    stats = get_memory_usage()

    print(f"Process ID: {os.getpid()}")
    print(f"Platform:   {platform.system()}")

    for key, value in stats.items():
        if isinstance(value, int):
            if key == "page_faults":
                print(f"{key:12}: {value:,}")
            else:
                print(f"{key:12}: {format_bytes(value)}")
        else:
            print(f"{key:12}: {value}")


if __name__ == "__main__":
    memory_diagnostic()
