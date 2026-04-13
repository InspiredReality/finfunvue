from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .routers import months, transactions, bank_connections

app = FastAPI(
    title="FinFun API",
    version="0.1.0",
    description="Personal cashflow tracker — backend for FinFunVue",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(months.router)
app.include_router(transactions.router)
app.include_router(bank_connections.router)


@app.get("/", tags=["health"])
def root():
    return {"status": "ok", "service": "FinFun API", "version": "0.1.0"}


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}
