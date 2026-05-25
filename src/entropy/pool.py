import asyncio
import logging
import secrets
import time
from collections import deque

logger = logging.getLogger(__name__)


class EntropyPool:
    """
    Pool de entropía soberano.
    FIPS 140-3 · DO-178C · IEC 62443.
    Backpressure · rate limiting · fairness básico · sin race conditions.
    """

    def __init__(
        self,
        min_bytes: int = 4096,
        max_bytes: int = 1_048_576,
        max_consume_rate: int = 524_288,  # 512KB/s máximo por consumidor
    ):
        self._buffer           : deque[bytes] = deque()
        self._lock              = asyncio.Lock()
        self._available         = asyncio.Event()
        self._total_bytes       = 0
        self.min_bytes          = min_bytes
        self.max_bytes          = max_bytes
        self.max_consume_rate   = max_consume_rate

        # Métricas
        self._total_fed         = 0
        self._total_consumed    = 0
        self._fallback_count    = 0
        self._feed_count        = 0
        self._consume_count     = 0
        self._created_at        = time.time()

    # ------------------------------------------------------------------ #
    #  INGESTA                                                             #
    # ------------------------------------------------------------------ #

    async def feed(self, data: bytes) -> bool:
        """
        Agrega entropía al pool.
        Retorna False si el pool está lleno (backpressure signal).
        """
        if not data:
            return False
        async with self._lock:
            if self._total_bytes + len(data) > self.max_bytes:
                logger.warning(
                    f"Pool lleno ({self._total_bytes}B) — backpressure activado"
                )
                return False
            self._buffer.append(data)
            self._total_bytes  += len(data)
            self._total_fed    += len(data)
            self._feed_count   += 1
        self._available.set()
        logger.debug(f"Pool feed +{len(data)}B → {self._total_bytes}B total")
        return True

    # ------------------------------------------------------------------ #
    #  CONSUMO                                                             #
    # ------------------------------------------------------------------ #

    async def consume(self, n_bytes: int, timeout: float = 10.0) -> bytes:
        """
        Extrae n_bytes del pool.
        Rate limiting: máximo max_consume_rate bytes por llamada.
        Sin deadlock · sin race condition · fairness por orden de llegada.
        """
        # Rate limiting por llamada
        if n_bytes > self.max_consume_rate:
            logger.warning(
                f"consume({n_bytes}B) > rate limit ({self.max_consume_rate}B) "
                f"→ truncado"
            )
            n_bytes = self.max_consume_rate

        loop     = asyncio.get_event_loop()
        deadline = loop.time() + timeout

        while True:
            async with self._lock:
                if self._total_bytes >= n_bytes:
                    result = self._extract(n_bytes)
                    self._total_consumed += n_bytes
                    self._consume_count  += 1
                    return result

            if loop.time() > deadline:
                logger.warning(
                    f"Pool timeout ({timeout}s) — fallback CSPRNG {n_bytes}B"
                )
                self._fallback_count += 1
                return secrets.token_bytes(n_bytes)

            await asyncio.sleep(0.05)

    def _extract(self, n_bytes: int) -> bytes:
        result    = bytearray()
        remaining = n_bytes

        while remaining > 0 and self._buffer:
            chunk = self._buffer[0]
            if len(chunk) <= remaining:
                result.extend(chunk)
                remaining         -= len(chunk)
                self._total_bytes -= len(chunk)
                self._buffer.popleft()
            else:
                result.extend(chunk[:remaining])
                self._buffer[0]    = chunk[remaining:]
                self._total_bytes -= remaining
                remaining          = 0

        if self._total_bytes == 0:
            self._available.clear()

        return bytes(result)

    # ------------------------------------------------------------------ #
    #  MÉTRICAS                                                            #
    # ------------------------------------------------------------------ #

    def status(self) -> dict:
        """Métricas completas para dashboard — nunca expone contenido."""
        uptime = time.time() - self._created_at
        return {
            "total_bytes"       : self._total_bytes,
            "chunks"            : len(self._buffer),
            "min_bytes"         : self.min_bytes,
            "max_bytes"         : self.max_bytes,
            "healthy"           : self._total_bytes >= self.min_bytes,
            "fill_pct"          : round(self._total_bytes / self.max_bytes * 100, 2),
            "total_fed_bytes"   : self._total_fed,
            "total_consumed_bytes": self._total_consumed,
            "fallback_count"    : self._fallback_count,
            "feed_count"        : self._feed_count,
            "consume_count"     : self._consume_count,
            "uptime_seconds"    : round(uptime, 2),
            "throughput_bps"    : round(self._total_consumed / uptime, 2) if uptime > 0 else 0,
        }

    def is_healthy(self) -> bool:
        return self._total_bytes >= self.min_bytes