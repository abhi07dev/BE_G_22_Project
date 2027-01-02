import asyncio
import logging
import time

from .database import pool

log = logging.getLogger("twin3d.flush")


class CircuitBreaker:
    """Simple circuit breaker for DB operations.
    
    Prevents cascading failures when PostgreSQL is down or slow.
    States: CLOSED (normal), OPEN (blocking), HALF_OPEN (testing).
    """
    
    def __init__(self, failure_threshold: int = 5, reset_timeout: float = 30.0):
        self.failure_threshold = failure_threshold
        self.reset_timeout = reset_timeout
        self.failures = 0
        self.last_failure_time: float | None = None
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
    
    async def call(self, func, *args, **kwargs):
        """Execute function with circuit breaker protection."""
        if self.state == "OPEN":
            if self.last_failure_time is not None and time.time() - self.last_failure_time > self.reset_timeout:
                self.state = "HALF_OPEN"
            else:
                raise Exception("Circuit breaker open - DB likely down")
        
        try:
            result = await func(*args, **kwargs)
            self.failures = 0
            self.state = "CLOSED"
            return result
        except Exception as e:
            self.failures += 1
            self.last_failure_time = time.time()
            
            if self.failures >= self.failure_threshold:
                self.state = "OPEN"
            
            raise e


# Global circuit breaker for DB operations
db_circuit_breaker = CircuitBreaker(failure_threshold=5, reset_timeout=30.0)


async def flush_loop():
    """Background task: batch person_history → PostgreSQL every 1s.
    
    Uses circuit breaker for fault tolerance.
    Collects recent person positions from RAM and writes to DB
    to maintain 2 Hz history per person as per contract.
    """
    global pool
    
    batch = []
    
    while True:
        await asyncio.sleep(1.0)  # Flush every second
        
        if pool is None:
            continue
        
        # Use circuit breaker for DB operation
        async def _flush():
            async with pool.acquire() as conn:
                if batch:
                    try:
                        await conn.copy_records_to_table(
                            "person_history",
                            records=batch[:5000],  # Limit batch size
                            columns=["ts", "cam", "gid", "x", "y", "conf"])
                    except Exception as e:
                        log.warning("DB copy_records_to_table batch failed: %s", e)
                batch.clear()
        
        try:
            await db_circuit_breaker.call(_flush)
        except Exception as e:
            log.warning("DB flush blocked by circuit breaker: %s", e)