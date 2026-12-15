from collections.abc import AsyncIterable

import psycopg
from fastapi import APIRouter
from fastapi.sse import EventSourceResponse, ServerSentEvent
from starlette.concurrency import run_in_threadpool

from app.db import SessionLocal
from app.live import hub, seats_snapshot

router = APIRouter(prefix="/api/live", tags=["Реальное время"])

def load_snapshot() -> list[dict]:
    with SessionLocal() as session:
        return seats_snapshot(session)

@router.get("/seats", response_class=EventSourceResponse, summary="Поток свободных мест")
async def seats_stream() -> AsyncIterable[ServerSentEvent]:
    subscription = hub.subscribe()
    try:
        snapshot = await run_in_threadpool(load_snapshot)
        yield ServerSentEvent(event="snapshot", data=snapshot, retry=3000)
        while not (subscription.dropped and subscription.queue.empty()):
            payload = await subscription.queue.get()
            yield ServerSentEvent(event="seats", raw_data=payload)
    finally:
        hub.unsubscribe(subscription)