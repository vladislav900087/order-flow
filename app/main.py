from fastapi import FastAPI
from app.api.router import router as api_router
from contextlib import asynccontextmanager
import httpx


timeout = httpx.Timeout(connect=2.0, read=5.0, write=5.0, pool=2.0)

@asynccontextmanager
async def lifespan(api: FastAPI):
    async with httpx.AsyncClient(timeout=timeout) as http:
        api.state.http = http
        yield



app = FastAPI(
    title="OrderFlow API",
    version="1.0.0",
    description="A backend service for processing orders in an online store",
    lifespan=lifespan

)

app.include_router(api_router)


@app.get('/health')
def get_health():
    return {
        'status': 'ok'
    }