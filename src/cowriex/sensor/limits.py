"""Connection rate limiting for the SSH sensor."""

from __future__ import annotations

import time
from collections import OrderedDict


class ConnectionLimiter:
    """Sliding-window rate limiter: per-IP and global caps."""

    def __init__(
        self,
        max_per_ip: int = 30,
        max_total: int = 500,
        window: float = 60.0,
        max_entries: int = 10000,
    ) -> None:
        self.max_per_ip = max_per_ip
        self.max_total = max_total
        self.window = window
        self.max_entries = max(1, max_entries)
        self._ips: OrderedDict[str, list[float]] = OrderedDict()
        self._total = 0

    def acquire_nowait(self, ip: str) -> bool:
        now = time.monotonic()
        times = [t for t in self._ips.get(ip, []) if now - t < self.window]
        if len(times) >= self.max_per_ip or self._total >= self.max_total:
            if ip in self._ips:
                self._ips[ip] = times
            return False
        times.append(now)
        self._ips[ip] = times
        self._ips.move_to_end(ip)
        self._total += 1
        while len(self._ips) > self.max_entries:
            self._ips.popitem(last=False)
        return True

    def release_nowait(self, ip: str) -> None:
        self._total = max(0, self._total - 1)

    @property
    def total(self) -> int:
        return self._total
