from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any

from starlette.websockets import WebSocket

_lock = asyncio.Lock()
_jobs: dict[str, JobRecord] = {}


@dataclass
class JobRecord:
    status: str
    result: Any | None = None
    subscribers: list[WebSocket] = field(default_factory=list)


async def create_job(job_id: str, *, status: str = "pending") -> JobRecord:
    async with _lock:
        record = JobRecord(status=status)
        _jobs[job_id] = record
        return record


async def update_job(
    job_id: str,
    *,
    status: str | None = None,
    result: Any | None = None,
    subscribers: list[WebSocket] | None = None,
) -> JobRecord | None:
    async with _lock:
        record = _jobs.get(job_id)
        if record is None:
            return None
        if status is not None:
            record.status = status
        if result is not None:
            record.result = result
        if subscribers is not None:
            record.subscribers = subscribers
        return record


async def get_job(job_id: str) -> JobRecord | None:
    async with _lock:
        return _jobs.get(job_id)


async def add_subscriber(job_id: str, ws: WebSocket) -> None:
    async with _lock:
        record = _jobs.get(job_id)
        if record is None:
            return
        if ws not in record.subscribers:
            record.subscribers.append(ws)


async def remove_subscriber(job_id: str, ws: WebSocket) -> None:
    async with _lock:
        record = _jobs.get(job_id)
        if record is None:
            return
        if ws in record.subscribers:
            record.subscribers.remove(ws)


async def send_job_update(job_id: str, payload: dict[str, Any]) -> None:
    """Update job state and push payload to all WebSocket subscribers."""
    async with _lock:
        record = _jobs.get(job_id)
        if record is None:
            return
        if "status" in payload:
            record.status = payload["status"]
        if "result" in payload:
            record.result = payload["result"]
        elif payload.get("status") == "error" and "message" in payload:
            record.result = {"error": payload["message"]}
        conns = list(record.subscribers)

    for ws in conns:
        try:
            await ws.send_json(payload)
        except Exception:
            await remove_subscriber(job_id, ws)
