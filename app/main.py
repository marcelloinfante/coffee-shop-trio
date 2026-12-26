"""Main FastAPI application module for the Coffee Shop Trio API.

This module initializes the FastAPI application, configures middleware,
sets up admin interface, and mounts API routes.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import httpx
from httpx_retries import Retry, RetryTransport

from contextlib import asynccontextmanager

from sqladmin import Admin

from app.api.v1 import app as v1

from app.db import engine
from app.config import settings
from app.logger import setup_logging

from app.admin.auth import AdminAuth
from app.admin.user import UserAdmin
from app.admin.order import OrderAdmin
from app.admin.product import ProductAdmin
from app.admin.variation import VariationAdmin
from app.admin.order_item import OrderItemAdmin
from app.admin.product_variation_link import ProductVariationLinkAdmin


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan events.

    Initializes resources on startup (HTTP client) and cleans them up
    on shutdown to ensure proper resource management.

    Args:
        app: The FastAPI application instance.

    Yields:
        None: Control during application runtime.
    """
    setup_logging()

    retry = Retry(total=5, backoff_factor=0.5, status_forcelist=[500])
    transport = RetryTransport(retry=retry)
    httpx_client = httpx.AsyncClient(transport=transport)

    app.state.httpx_client = httpx_client
    v1.state.httpx_client = httpx_client
    yield
    await httpx_client.aclose()


app = FastAPI(title="Coffee Shop API", version="1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/healthcheck", status_code=200)
async def healthcheck():
    """Check if the application is running and healthy.

    Returns:
        dict: A dictionary with the application status.
    """
    return {"status": "ok"}


app.mount("/api/v1", v1)


authentication_backend = AdminAuth(
    secret_key=settings.admin_secret_key.get_secret_value()
)

admin = Admin(app, engine, authentication_backend=authentication_backend)

admin.add_view(UserAdmin)
admin.add_view(OrderAdmin)
admin.add_view(ProductAdmin)
admin.add_view(VariationAdmin)
admin.add_view(OrderItemAdmin)
admin.add_view(ProductVariationLinkAdmin)
