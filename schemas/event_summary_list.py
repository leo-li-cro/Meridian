from pydantic import BaseModel, Field

from .event_summary import EventSummary


class EventSummaryList(BaseModel):
    event_summary_list: list[EventSummary] = Field(description="A list of event summaries")
