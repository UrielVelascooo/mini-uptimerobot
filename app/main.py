from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.db.database import Base, engine
from app.models import user, monitor  # noqa: F401 - registra los modelos antes de create_all
from app.api.routes import auth, monitors
from app.models.ping_log import PingLog  # noqa: F401
from fastapi.responses import RedirectResponse

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(monitors.router)


@app.get("/health", tags=["Sistema"])
def health_check():
    return {"status": "ok", "service": settings.PROJECT_NAME}

@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")