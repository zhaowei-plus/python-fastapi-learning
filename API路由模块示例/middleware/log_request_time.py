import time
from fastapi import Request

# @app.middleware("http")
async def log_request_time(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    process_time = time.time() - start
    print(f"Path：{request.url.path}, Time:{process_time:.4f}")
    return response