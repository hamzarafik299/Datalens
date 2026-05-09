from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse
from fastapi_cache import FastAPICache
from fastapi_cache.backends.inmemory import InMemoryBackend
from fastapi_cache.backends.redis import RedisBackend
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.api.router import api_router
from app.core.cache import get_redis_client
from app.core.config import settings
from app.core.database import SessionLocal
from app.core.limiter import limiter
from app.core.logging import configure_logging
from app.scheduler.service import SchedulerService
from app.services.auth_service import AuthService

configure_logging()
scheduler = SchedulerService()


def rate_limit_handler(_, exc: RateLimitExceeded):
    return ORJSONResponse({"detail": str(exc.detail)}, status_code=429)


@asynccontextmanager
async def lifespan(app: FastAPI):
    redis = None
    try:
        redis = get_redis_client()
        FastAPICache.init(RedisBackend(redis), prefix="datalens")
    except Exception:
        FastAPICache.init(InMemoryBackend(), prefix="datalens")
        redis = None

    try:
        async with SessionLocal() as session:
            await AuthService(session).bootstrap_admin(settings.admin_email, settings.admin_password)
    except Exception:
        pass

    if settings.environment != "test":
        try:
            scheduler.start()
        except Exception:
            pass
    yield
    if settings.environment != "test":
        scheduler.shutdown()
    if redis is not None:
        await redis.aclose()


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    default_response_class=ORJSONResponse,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.state.limiter = limiter
app.add_middleware(
    SlowAPIMiddleware,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_exception_handler(RateLimitExceeded, rate_limit_handler)
app.include_router(api_router, prefix=settings.api_v1_prefix)
