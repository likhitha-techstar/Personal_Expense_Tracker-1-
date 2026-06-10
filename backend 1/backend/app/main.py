import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse

from app.config   import settings
from app.database import engine, test_connection, DB_TYPE
import app.models

from app.routers.auth       import router as auth_router
from app.routers.categories import router as category_router
from app.routers.expense    import router as expense_router
from app.routers.budget     import router as budget_router
from app.routers.report     import router as report_router

app = FastAPI(title=settings.APP_NAME, version="1.0.0", docs_url="/docs", redoc_url="/redoc")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(category_router)
app.include_router(expense_router)
app.include_router(budget_router)
app.include_router(report_router)

# ── Static / Frontend ─────────────────────────────────────────
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "frontend")

@app.get("/", include_in_schema=False)
def serve_frontend():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))

if os.path.isdir(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

@app.get("/health", tags=["Health"])
def health():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "db_host": settings.DB_HOST,
        "db_type": DB_TYPE,
    }

# ── Startup ───────────────────────────────────────────────────
@app.on_event("startup")
def startup():
    from app.database import Base
    Base.metadata.create_all(bind=engine)
    print(f"✅ Tables created/verified (DB type: {DB_TYPE})")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)