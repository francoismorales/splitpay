from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.controllers import (
    auth_controller,
    account_controller,
    transaction_controller,
    split_controller,
    notification_controller,
)

app = FastAPI(title="SplitPay API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_controller.router)
app.include_router(account_controller.router)
app.include_router(transaction_controller.router)
app.include_router(split_controller.router)
app.include_router(notification_controller.router)


@app.get("/health")
def health():
    return {"status": "ok"}