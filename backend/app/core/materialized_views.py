import logging
from sqlalchemy import text
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

MATERIALIZED_VIEWS = [
    "caregiver_dashboard_summary",
    "medication_adherence",
]


def refresh_all_materialized_views(db: Session) -> None:
    for view_name in MATERIALIZED_VIEWS:
        try:
            db.execute(text(f"REFRESH MATERIALIZED VIEW CONCURRENTLY {view_name}"))
            logger.info("MV refrescada exitosamente: %s", view_name)
        except Exception as exc:
            logger.warning(
                "Error refrescando MV %s: %s", view_name, exc,
            )


def refresh_materialized_view(db: Session, view_name: str) -> None:
    if view_name not in MATERIALIZED_VIEWS:
        raise ValueError(f"Vista materializada no reconocida: {view_name}")
    db.execute(text(f"REFRESH MATERIALIZED VIEW CONCURRENTLY {view_name}"))
    db.commit()
