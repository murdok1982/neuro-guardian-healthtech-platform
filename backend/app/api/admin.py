from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.api_key_auth import verify_api_key_or_jwt
from app.core.database import get_db
from app.core.materialized_views import MATERIALIZED_VIEWS, refresh_materialized_view

router = APIRouter()


@router.post("/refresh-views", status_code=status.HTTP_200_OK,
             summary="Refrescar vistas materializadas",
             description="Refresca todas las vistas materializadas. Requiere API Key o JWT de administrador.")
def refresh_views(
    request: Request,
    db: Session = Depends(get_db),
):
    if not verify_api_key_or_jwt(request, db):
        raise HTTPException(status_code=403, detail="Acceso denegado")
    results = {}
    for view_name in MATERIALIZED_VIEWS:
        try:
            refresh_materialized_view(db, view_name)
            results[view_name] = "ok"
        except Exception as exc:
            results[view_name] = str(exc)
    return {"refreshed": results}
