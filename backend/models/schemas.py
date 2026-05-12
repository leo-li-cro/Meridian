from pydantic import BaseModel, Field


class AnalysisRequest(BaseModel):
    sector: str
    notes: str | None = Field(default=None)


class AnalysisResponse(BaseModel):
    job_id: str
