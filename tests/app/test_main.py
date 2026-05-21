import pytest

from app.api.v1 import app as v1
from app.main import app


@pytest.mark.asyncio
async def test_main_lifespan_sets_httpx_client_on_mounted_v1_app():
    assert not hasattr(v1.state, "httpx_client")

    async with app.router.lifespan_context(app):
        assert app.state.httpx_client is v1.state.httpx_client
