from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from config.database import Database
from config.rabbit import RabbitMQ
from routes.orders import router as orders_router
from middlewares.logging_middleware import log_requests_middleware

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestión del ciclo de vida de la aplicación"""
    await Database.connect_db()
    await RabbitMQ.connect()
    yield
    await RabbitMQ.close()
    await Database.close_db()

app = FastAPI(
    title="Orders Service API",
    description="API REST para gestión de pedidos con RabbitMQ",
    version="1.0.0",
    lifespan=lifespan
)

app.middleware("http")(log_requests_middleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(orders_router)

@app.get("/", tags=["Health"])
async def root():
    """Endpoint de verificación de salud"""
    return {
        "status": "ok",
        "message": "Orders Service API is running",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    import uvicorn
    import os
    port = int(os.getenv("PORT", 8001))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)