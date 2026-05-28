from fastapi import FastAPI
from app.config.config import settings

app = FastAPI(title="Advanced Trading Analysis Platform API", version="1.0.0")

@app.get("/")
async def root():
    return {"message": "Welcome to the Trading Platform API"}

@app.get("/health")
async def health_check():
    return {"status": "ok"}
