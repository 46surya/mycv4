import pytest
from httpx import AsyncClient

from middleware.main import app

@pytest.mark.asyncio
async def test_health_check():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

@pytest.mark.asyncio
async def test_plugin_endpoint():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/plugin")
    assert response.status_code == 200
    assert response.json() == {"message": "Plugin active"}

@pytest.mark.asyncio
async def test_sse_stream():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/stream")
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/event-stream"
    # Read a few lines from the stream
    lines = response.text.splitlines()
    assert any("data:" in line for line in lines)

@pytest.mark.asyncio
async def test_middleware_logging(monkeypatch):
    # Patch logger to capture output
    logs = []

    def mock_log(message):
        logs.append(message)

    monkeypatch.setattr("utils.logger.log", mock_log)

    async with AsyncClient(app=app, base_url="http://test") as ac:
        await ac.get("/health")

    assert any("Request received" in log for log in logs)
