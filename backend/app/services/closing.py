import logging
from datetime import datetime
from threading import Event, Thread
from uuid import uuid4
from zoneinfo import ZoneInfo

from backend.app.db.store import now, transaction
from backend.app.services import publish, til
from backend.app.services.base import day


def tick(instant=None, catch_up=False):
    with transaction() as db:
        cfg = db.settings()
        tz = cfg["timezone"]
        local = datetime.fromisoformat(instant or now()).astimezone(ZoneInfo(tz))
        today = local.date().isoformat()
        closed = {
            r["local_date"] for r in db.rows("select local_date from daily_closes")
        }
        dates: set[str] = set()
        if catch_up:
            for kind in ("message", "attempt", "practice"):
                sql = til.EVENTS[kind]
                if kind == "message":
                    sql += " and e.role='user' and length(trim(e.body))>=20"
                dates.update(
                    day(r["created_at"], tz)
                    for r in db.rows("select created_at from (" + sql + ")")
                )
    due = [(d, "catch_up") for d in sorted(dates - closed) if d < today]
    if local.strftime("%H:%M") >= cfg["daily_close_time"] and today not in closed:
        due.append((today, "scheduled"))
    for d, trigger in due:
        result = til.close(dict(request_id=str(uuid4()), local_date=d), trigger)
        publish.automatic(result, close=True)


def schedule(stop):
    previous = None
    while not stop.is_set():
        try:
            with transaction() as db:
                tz = db.settings()["timezone"]
            current = day(now(), tz)
            tick(catch_up=current != previous)
            previous = current
        except Exception:
            logging.getLogger(__name__).error(
                "하루 마감 확인 실패. 다음 확인 시 재시도합니다."
            )
        stop.wait(15)


def start():
    stop = Event()
    worker = Thread(target=schedule, args=(stop,), name="daily-close", daemon=True)
    worker.start()
    return stop, worker
