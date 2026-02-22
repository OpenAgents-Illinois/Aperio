"""Top-level API router that aggregates all sub-routers."""

from fastapi import APIRouter

from aperio.api import applications, jobs, pipeline, profiles

router = APIRouter()
router.include_router(profiles.router)
router.include_router(jobs.router)
router.include_router(applications.router)
router.include_router(pipeline.router)
