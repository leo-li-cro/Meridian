import asyncio
import uuid

from fastapi import APIRouter

from backend.jobs.job_store import create_job, send_job_update
from backend.models.schemas import AnalysisRequest, AnalysisResponse
from backend.services.pipeline import run_pipeline

router = APIRouter(tags=["analysis"])


@router.post("/run-analysis", response_model=AnalysisResponse)
async def run_analysis(body: AnalysisRequest) -> AnalysisResponse:
    job_id = str(uuid.uuid4())
    await create_job(job_id)

    pipeline_input: dict = {"sector": body.sector, "notes": body.notes}
    asyncio.create_task(run_pipeline(job_id, pipeline_input, send_job_update))

    return AnalysisResponse(job_id=job_id)
