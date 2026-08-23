import logging, uuid, time
from contextlib import contextmanager

def configure_logging(level="INFO"):
    logging.basicConfig(level=getattr(logging, level.upper(), logging.INFO),
                        format="%(asctime)s %(levelname)s %(name)s %(message)s")

def new_request_id():
    return str(uuid.uuid4())

@contextmanager
def timed_operation(logger, name, **extra):
    start=time.perf_counter()
    try:
        yield
    finally:
        logger.info("%s completed latency_ms=%.1f %s", name, (time.perf_counter()-start)*1000,
                    " ".join(f"{k}={v}" for k,v in extra.items()))
