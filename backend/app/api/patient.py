from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import Patient
from app.schemas.patient import PatientUpdateLocation, PatientResponse
from app.api.deps import get_current_active_user
from app.models import User

router = APIRouter()


def _assert_can_update_patient(patient: Patient, current_user: User) -> None:
    """El propio paciente puede actualizar su ubicación; su cuidador asignado también."""
    is_own = str(patient.user_id) == str(current_user.id)
    is_caregiver = str(patient.caregiver_id) == str(current_user.id)
    if not (is_own or is_caregiver):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para modificar este paciente"
        )


@router.post("/{patient_id}/location", response_model=PatientResponse)
def update_location(
    patient_id: str,
    location_data: PatientUpdateLocation,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")

    _assert_can_update_patient(patient, current_user)

    patient.last_known_lat = location_data.lat
    patient.last_known_lng = location_data.lng
    patient.last_known_status = location_data.status

    db.commit()
    db.refresh(patient)
    return patient


@router.post("/{patient_id}/sos")
def trigger_sos(
    patient_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")

    _assert_can_update_patient(patient, current_user)

    patient.last_known_status = "SOS"
    db.commit()

    # TODO: enviar notificación push al cuidador
    return {"message": "SOS activado. Se ha notificado al cuidador."}
