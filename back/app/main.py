from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import Base, engine
from app.routers import items

Base.metadata.create_all(bind=engine)  # crée les tables au démarrage

app = FastAPI(title="Mon API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500", "http://127.0.0.1:5500"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(items.router)

@app.get("/health")
def health():
    return {"status": "ok"}