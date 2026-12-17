import os, time, asyncio
from contextlib import asynccontextmanager
import httpx
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, Response
from prometheus_client import Gauge, Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from pathlib import Path
TARGETS = {"demo": os.getenv("DEMO_URL", "http://127.0.0.1:8000/demo/health")}
UP = Gauge("cloudpulse_service_up", "Service reachable and healthy", ["service"])
LATENCY = Histogram("cloudpulse_probe_seconds", "Probe duration", ["service"])
FAIL = Counter("cloudpulse_probe_failures", "Failed probes", ["service"])
STATE = {}
async def probe(name, url, client):
    start = time.monotonic()
    try:
        response = await client.get(url, timeout=3, follow_redirects=False)
        ok = response.status_code == 200
        status = response.status_code
    except httpx.HTTPError:
        ok, status = False, None
    elapsed = time.monotonic()-start
    UP.labels(name).set(int(ok)); LATENCY.labels(name).observe(elapsed)
    if not ok: FAIL.labels(name).inc()
    STATE[name] = {"service":name,"healthy":ok,"status":status,"latency_ms":round(elapsed*1000,2)}
    return STATE[name]
async def monitor():
    async with httpx.AsyncClient() as client:
        while True:
            await asyncio.gather(*(probe(n,u,client) for n,u in TARGETS.items()))
            await asyncio.sleep(5)
@asynccontextmanager
async def lifespan(app):
    task = asyncio.create_task(monitor())
    try: yield
    finally:
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)
app = FastAPI(title="CloudPulse", lifespan=lifespan)
@app.get("/demo/health")
def health(): return {"status":"ok"}
@app.get("/api/services")
def services(): return list(STATE.values())
@app.get("/metrics")
def metrics(): return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
@app.get("/", response_class=HTMLResponse)
def dashboard(): return Path(__file__).with_name("index.html").read_text()
