from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm

from app.database import Base, engine
from app.config import settings
from app.auth import create_access_token
from app.modules.inventory.router import router as inventory_router
from app.modules.reengagement.router import router as reengagement_router

# ensure all models are registered with Base before create_all
from app.core import models as core_models  # noqa
from app.modules.inventory import models as inventory_models  # noqa
from app.modules.reengagement import models as reengagement_models  # noqa

from app.scheduler import start_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    start_scheduler()
    yield


app = FastAPI(title="Agentic AI for MSMEs — Phase 1", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok", "demo_mode": settings.demo_mode}


@app.post("/auth/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    # Single-owner login for this MVP: credentials come from env vars (see .env.example).
    if form_data.username != settings.owner_email or form_data.password != settings.owner_password:
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    token = create_access_token(subject=form_data.username)
    return {"access_token": token, "token_type": "bearer"}


# Register module routers — adding a new module later is just one more line here.
app.include_router(inventory_router)
app.include_router(reengagement_router)
