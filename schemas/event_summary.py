from pydantic import BaseModel
from typing import Literal


class EventSummary(BaseModel):
    event_title: str
    date: str
    source: str
    url: str
    #direction: Literal["up", "down", "neutral"]
    #average_return_pct: float
    summary: str
    reasoning: str
    confidence: Literal["low", "medium", "high"]
