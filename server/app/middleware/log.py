"""
Request logging middleware.
"""
import logging
import time
from fastapi import Request

logger = logging.getLogger(__name__)


async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    try:
        response = await call_next(request)
        elapsed = time.perf_counter() - start
        logger.info("%s %s %s %.2fms", request.method, request.url.path, response.status_code, elapsed * 1000)
        return response
    except Exception as e:
        elapsed = time.perf_counter() - start
        logger.exception("%s %s error %.2fms: %s", request.method, request.url.path, elapsed * 1000, e)
        raise
