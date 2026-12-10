from threading import Lock


MAX_EXTERNAL_REQUESTS = 40
MAX_EXTERNAL_BYTES = 20 * 1024 * 1024
MAX_CONCURRENT_FETCHES = 2


class NetworkBudgetExceeded(ValueError):
    pass


class ExternalNetworkBudget:

    def __init__(self):
        self.requests = 0
        self.bytes_received = 0
        self.active = 0
        self._lock = Lock()

    def acquire(self):
        with self._lock:
            if self.requests >= MAX_EXTERNAL_REQUESTS:
                raise NetworkBudgetExceeded(
                    "External request limit reached"
                )

            if self.bytes_received >= MAX_EXTERNAL_BYTES:
                raise NetworkBudgetExceeded(
                    "External response budget exhausted"
                )

            if self.active >= MAX_CONCURRENT_FETCHES:
                raise NetworkBudgetExceeded(
                    "External concurrency limit reached"
                )

            self.requests += 1
            self.active += 1

    def consume(self, size: int):
        with self._lock:
            self.bytes_received += size

            if self.bytes_received > MAX_EXTERNAL_BYTES:
                raise NetworkBudgetExceeded(
                    "External response budget exceeded"
                )

    def release(self):
        with self._lock:
            self.active -= 1
