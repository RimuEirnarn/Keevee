import os
import sys
import ctypes
import platform
from typing import TypedDict

class MemoryUsage(TypedDict):
    rss: float
    vms: float
    peak_rss: float
    peak_vms: float
    page_faults: int
    vmmap: int

def get_memory_usage() -> MemoryUsage:
    """Get current process memory usage in bytes."""

    if sys.platform == "win32":
        from ctypes import wintypes

        class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
            _fields_ = [
                ("cb", wintypes.DWORD),
                ("PageFaultCount", wintypes.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
            ]

        counters = PROCESS_MEMORY_COUNTERS()
        counters.cb = ctypes.sizeof(counters)

        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        psapi = ctypes.WinDLL("psapi", use_last_error=True)

        kernel32.GetCurrentProcess.argtypes = []
        kernel32.GetCurrentProcess.restype = wintypes.HANDLE
        psapi.GetProcessMemoryInfo.argtypes = [
            wintypes.HANDLE,
            ctypes.POINTER(PROCESS_MEMORY_COUNTERS), # type: ignore
            wintypes.DWORD
        ]
        psapi.GetProcessMemoryInfo.restype = wintypes.BOOL

        if not psapi.GetProcessMemoryInfo(
            kernel32.GetCurrentProcess(),
            ctypes.byref(counters),
            counters.cb
        ):
            raise ctypes.WinError(ctypes.get_last_error())

        return {
            "rss": counters.WorkingSetSize,
            "vms": counters.PagefileUsage,
            "peak_rss": counters.PeakWorkingSetSize,
            "peak_vms": counters.PeakPagefileUsage,
            "page_faults": counters.PageFaultCount,
            "vmmap": 0,
        }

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
        import subprocess
        import json

        result = subprocess.run(
            ["vmmap", "-summary", str(os.getpid())],
            capture_output=True,
            text=True,
            check=True
        )

        # macOS vmmap output is textual and requires
        # parsing its summary separately.
        return {
            "vmmap": result.stdout,
            "rss": 0,
            "vms": 0,
            "peak_rss": 0,
            "peak_vms": 0,
            "page_faults": 0
        }

    else:
        raise NotImplementedError(
            f"Unsupported platform: {sys.platform}"
        )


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
