from fastapi import APIRouter
from app.api.auth import router as auth_router
from app.api.patient import router as patient_router
from app.api.caregiver import router as caregiver_router
from app.api.medication import router as medication_router

router = APIRouter()
router.include_router(auth_router, prefix="/auth", tags=["auth"])
router.include_router(patient_router, prefix="/patients", tags=["patients"])
router.include_router(caregiver_router, prefix="/caregiver", tags=["caregiver"])
router.include_router(medication_router, prefix="/medications", tags=["medications"])
