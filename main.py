"""FastAPI application entry point."""
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Response
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from config import APP_TITLE, APP_VERSION, ALLOWED_ORIGINS
from database.db import init_db
from auth.routes import router as auth_router
from wound_dressing.routes import router as wound_router
from cardiac_fibrosis.routes import router as cardiac_router
from reports.pdf_generator import generate_wound_report, generate_cardiac_report


# =========================
# App lifecycle
# =========================
@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    print("[DB] Database initialized")

    # Load ML models
    from wound_dressing.model import load_model as load_wound
    from cardiac_fibrosis.model import load_model as load_cardiac
    load_wound()
    load_cardiac()

    yield


# =========================
# Create app
# =========================
app = FastAPI(
    title=APP_TITLE,
    version=APP_VERSION,
    lifespan=lifespan,
)


# =========================
# CORS
# =========================
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================
# Routers
# =========================
app.include_router(auth_router)
app.include_router(wound_router)
app.include_router(cardiac_router)


# =========================
# Health check
# =========================
@app.get("/api/health")
async def health():
    return {"status": "healthy", "version": APP_VERSION}


# =========================
# Reports
# =========================
@app.post("/api/reports/wound")
async def download_wound_report(data: dict):
    pdf_bytes = generate_wound_report(data)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=wound_report.pdf"},
    )


@app.post("/api/reports/cardiac")
async def download_cardiac_report(data: dict):
    pdf_bytes = generate_cardiac_report(data)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=cardiac_report.pdf"},
    )


# =========================
# Static files (FRONTEND)
# =========================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
static_dir = os.path.join(BASE_DIR, "static")

app.mount("/static", StaticFiles(directory=static_dir), name="static")


# =========================
# Serve index.html
# =========================
@app.get("/")
async def serve_root():
    index_path = os.path.join(static_dir, "index.html")

    if os.path.exists(index_path):
        return FileResponse(index_path)

    return JSONResponse({
        "message": "Frontend not found",
        "hint": "Put index.html inside /static folder"
    })


# =========================
# Run server
# =========================
