from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


@dataclass
class Event:
    time: datetime
    severity: int
    name: str


class EventAligner:
    def __init__(self):
        now = datetime.now(timezone.utc)
        self.events = [
            Event(now + timedelta(minutes=30), 2, "CPI"),
            Event(now + timedelta(minutes=90), 3, "FOMC"),
        ]

    def features(self) -> dict[str, float | int | bool]:
        now = datetime.now(timezone.utc)
        future = [e for e in self.events if e.time >= now]
        if not future:
            return {"minutes_to_event": 1e6, "event_severity": 0, "news_lockout": False}
        next_event = min(future, key=lambda x: x.time)
        mins = (next_event.time - now).total_seconds() / 60
        return {
            "minutes_to_event": mins,
            "event_severity": next_event.severity,
            "news_lockout": mins < 5,
        }
