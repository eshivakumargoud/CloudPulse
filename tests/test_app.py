import asyncio
import httpx
from fastapi.testclient import TestClient
from app import app, probe

def test_health():
    assert TestClient(app).get('/demo/health').json() == {'status':'ok'}
def test_dashboard():
    assert 'CloudPulse' in TestClient(app).get('/').text
def test_metrics():
    assert 'cloudpulse_service_up' in TestClient(app).get('/metrics').text
def test_probe_success_and_failure():
    async def run():
        for status in (200,503):
            async with httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(status))) as client:
                result=await probe('test','http://example.test',client)
                assert result['healthy'] == (status==200)
                assert result['status']==status
    asyncio.run(run())
def test_timeout():
    def fail(request): raise httpx.ConnectError('offline')
    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(fail)) as client:
            assert not (await probe('offline','http://example.test',client))['healthy']
    asyncio.run(run())
