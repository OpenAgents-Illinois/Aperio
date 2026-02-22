import os
from contextlib import asynccontextmanager

import click
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from aperio.api.router import router
from aperio.database import init_db

STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Create database tables on startup."""
    init_db()
    yield


app = FastAPI(title="Aperio", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")

if os.path.exists(STATIC_DIR):
    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")


@click.command()
def cli():
    """Start the Aperio local server."""
    from aperio.config import settings

    uvicorn.run(
        "aperio.main:app", host=settings.host, port=settings.port, reload=False
    )


if __name__ == "__main__":
    cli()
