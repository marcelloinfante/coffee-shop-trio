"""API v1 route initialization.

Configures and combines all v1 API routes into a single FastAPI application.
"""

from fastapi import FastAPI

from app.api.v1 import auth
from app.api.v1 import user
from app.api.v1 import menu
from app.api.v1 import order

app = FastAPI(title="Coffee Shop API", version="1.0")

app.include_router(auth.router)
app.include_router(user.router)
app.include_router(menu.router)
app.include_router(order.router)
