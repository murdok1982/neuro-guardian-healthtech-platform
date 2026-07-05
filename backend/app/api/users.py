import logging
import re
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.database import get_db
from app.models import Patient, User as DBUser
from app.schemas.user import CaregiverInfo

logger = logging.getLogger(__name__)

router = APIRouter()

_FCM_TOKEN_RE = re.compile(r'^[A-Za-z0-9\-_:]{100,250}$')


class MeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    email: str
    full_name: str
    is_caregiver: bool
    phone_number: Optional[str] = None
    caregiver: Optional[CaregiverInfo] = None


@router.get("/me", response_model=MeResponse)
def get_me(
    db: Session = Depends(get_db),
    current_user: DBUser = Depends(get_current_active_user),
) -> MeResponse:
    caregiver_info: Optional[CaregiverInfo] = None
    if not current_user.is_caregiver:
        patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
        if patient and patient.caregiver:
            caregiver_info = CaregiverInfo(
                full_name=patient.caregiver.full_name,
                phone_number=patient.caregiver.phone_number,
            )
    return MeResponse(
        id=str(current_user.id),
        email=current_user.email,
        full_name=current_user.full_name,
        is_caregiver=current_user.is_caregiver,
        phone_number=current_user.phone_number,
        caregiver=caregiver_info,
    )


class MeUpdate(BaseModel):
    full_name: Optional[str] = None
    phone_number: Optional[str] = None

    @field_validator("full_name")
    @classmethod
    def full_name_not_empty(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            v = v.strip()
            if not v:
                raise ValueError("El nombre no puede estar vacío")
        return v


@router.patch("/me", response_model=MeResponse)
def patch_me(
    body: MeUpdate,
    db: Session = Depends(get_db),
    current_user: DBUser = Depends(get_current_active_user),
) -> MeResponse:
    if body.full_name is not None:
        current_user.full_name = body.full_name.strip()
    if body.phone_number is not None:
        current_user.phone_number = body.phone_number
    db.commit()
    db.refresh(current_user)
    return get_me(db, current_user)


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_me(
    db: Session = Depends(get_db),
    current_user: DBUser = Depends(get_current_active_user),
) -> None:
    current_user.is_active = False
    db.commit()


class DeviceTokenUpdate(BaseModel):
    device_token: str = Field(min_length=100, max_length=250)

    @field_validator('device_token')
    @classmethod
    def validate_fcm_format(cls, v: str) -> str:
        if not _FCM_TOKEN_RE.match(v):
            raise ValueError('Formato de token FCM inválido')
        return v


@router.put("/me/device-token", status_code=204)
def update_device_token(
    body: DeviceTokenUpdate,
    db: Session = Depends(get_db),
    current_user: DBUser = Depends(get_current_active_user),
) -> None:
    current_user.device_token = body.device_token
    db.commit()
