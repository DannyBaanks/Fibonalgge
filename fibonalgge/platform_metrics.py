"""Metricas de proceso con adaptadores por plataforma.

Contrato: ``max_rss_kib()`` devuelve el pico de memoria residente del proceso
en KiB, con la misma unidad en Linux, macOS y Windows. El metodo de
CrossPlatform-Parity se aplica aqui: un contrato pequeno y un adaptador nativo
por sistema, sin duplicar el resto del producto.
"""
from __future__ import annotations

import sys


def _linux_or_posix_max_rss_kib() -> int:
    import resource

    usage = resource.getrusage(resource.RUSAGE_SELF)
    # Linux informa KiB; macOS informa bytes.
    if sys.platform == "darwin":
        return int(usage.ru_maxrss // 1024)
    return int(usage.ru_maxrss)


def _windows_max_rss_kib() -> int:
    import ctypes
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
    counters.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS)
    get_current_process = ctypes.windll.kernel32.GetCurrentProcess
    get_current_process.argtypes = []
    get_current_process.restype = wintypes.HANDLE
    get_process_memory_info = ctypes.windll.psapi.GetProcessMemoryInfo
    get_process_memory_info.argtypes = [
        wintypes.HANDLE, ctypes.POINTER(PROCESS_MEMORY_COUNTERS), wintypes.DWORD
    ]
    get_process_memory_info.restype = wintypes.BOOL
    process = get_current_process()
    ok = get_process_memory_info(
        process, ctypes.byref(counters), counters.cb
    )
    if not ok:
        return 0
    return int(counters.PeakWorkingSetSize // 1024)


def max_rss_kib() -> int:
    """Pico de RSS del proceso en KiB en la plataforma actual."""
    if sys.platform == "win32":
        return _windows_max_rss_kib()
    return _linux_or_posix_max_rss_kib()
