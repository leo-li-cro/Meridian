import re
from difflib import SequenceMatcher

from schemas import EventSummaryList, EventSummary


def normalize_text(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def text_similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, normalize_text(a), normalize_text(b)).ratio()


def dedup_by_title_summary(
    events: EventSummaryList,
    threshold: float = 0.75,
) -> EventSummaryList:
    kept: list[EventSummary] = []

    for event in events.event_summary_list:
        title = event.event_title
        summary = event.summary

        is_dup = False
        for existing in kept:
            title_sim = text_similarity(title, existing.event_title)
            summary_sim = text_similarity(summary, existing.summary)

            if title_sim >= threshold or summary_sim >= threshold:
                is_dup = True
                break

        if not is_dup:
            kept.append(event)

    return EventSummaryList(event_summary_list=kept)
