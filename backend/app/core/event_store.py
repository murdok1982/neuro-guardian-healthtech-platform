import json
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.models import DomainEventModel


class EventStore:

    def __init__(self, db: Session) -> None:
        self._db = db

    def append(
        self,
        aggregate_type: str,
        aggregate_id: str,
        event_type: str,
        data: Dict[str, Any],
    ) -> None:
        event = DomainEventModel(
            id=str(uuid.uuid4()),
            aggregate_type=aggregate_type,
            aggregate_id=aggregate_id,
            event_type=event_type,
            data=json.loads(json.dumps(data, default=str)),
            version=self._next_version(aggregate_type, aggregate_id),
            created_at=datetime.now(timezone.utc),
        )
        self._db.add(event)
        self._db.commit()

    def get_events(
        self,
        aggregate_type: str,
        aggregate_id: str,
    ) -> List[DomainEventModel]:
        return (
            self._db.query(DomainEventModel)
            .filter(
                DomainEventModel.aggregate_type == aggregate_type,
                DomainEventModel.aggregate_id == aggregate_id,
            )
            .order_by(DomainEventModel.version.asc())
            .all()
        )

    def get_events_by_type(
        self,
        event_type: str,
        limit: int = 100,
    ) -> List[DomainEventModel]:
        return (
            self._db.query(DomainEventModel)
            .filter(DomainEventModel.event_type == event_type)
            .order_by(DomainEventModel.created_at.desc())
            .limit(limit)
            .all()
        )

    def _next_version(self, aggregate_type: str, aggregate_id: str) -> int:
        last = (
            self._db.query(DomainEventModel)
            .filter(
                DomainEventModel.aggregate_type == aggregate_type,
                DomainEventModel.aggregate_id == aggregate_id,
            )
            .order_by(DomainEventModel.version.desc())
            .first()
        )
        return (last.version + 1) if last else 1
