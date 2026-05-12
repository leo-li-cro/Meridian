from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from backend.jobs.job_store import add_subscriber, get_job, remove_subscriber

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/{job_id}")
async def job_updates(websocket: WebSocket, job_id: str) -> None:
    await websocket.accept()
    if await get_job(job_id) is None:
        await websocket.close(code=1008)
        return

    await add_subscriber(job_id, websocket)

    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        await remove_subscriber(job_id, websocket)
