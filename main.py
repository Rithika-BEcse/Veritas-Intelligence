from __future__ import annotations

from fastapi import FastAPI
from starlette.middleware import Middleware

import env
import routes
from rate_limiter import RedisTokenBucketMiddleware

app = FastAPI(
    title='Veritas Intelligence Core Engine',
    version='1.0.0',
)

app.add_middleware(RedisTokenBucketMiddleware)
app.include_router(routes.api_router, prefix='/api')


@app.on_event('startup')
async def startup_event() -> None:
    pass


@app.on_event('shutdown')
async def shutdown_event() -> None:
    pass
