import os
from contextlib import asynccontextmanager

import click
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from aperio.api.router import router
from aperio.api.ws import router as ws_router
from aperio.database import init_db

STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
INDEX_HTML = os.path.join(STATIC_DIR, "index.html")


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Create database tables on startup."""
    from aperio.config import settings

    init_db()
    os.makedirs(settings.resumes_dir, exist_ok=True)
    yield


app = FastAPI(title="Aperio", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")
app.include_router(ws_router)

if os.path.exists(STATIC_DIR):
    app.mount("/assets", StaticFiles(directory=os.path.join(STATIC_DIR, "assets")), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        """Serve index.html for all non-API routes (SPA catch-all)."""
        file_path = os.path.join(STATIC_DIR, full_path)
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(INDEX_HTML)


@click.command()
def cli():
    """Start the Aperio local server."""
    from aperio.config import settings

    uvicorn.run(
        "aperio.main:app", host=settings.host, port=settings.port, reload=False
    )


if __name__ == "__main__":
    cli()
