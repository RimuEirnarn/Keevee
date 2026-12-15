from typing import TypedDict


class MemoryUsage(TypedDict):
    rss: float
    vms: float
    peak_rss: float
    peak_vms: float
    page_faults: int
    vmmap: int
