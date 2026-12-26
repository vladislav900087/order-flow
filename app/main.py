from fastapi import FastAPI
from app.api.router import router as api_router


app = FastAPI()

app.include_router(api_router)


@app.get('/health')
def get_health():
    return {
        'status': 'ok'
    }